"""
SAFE Intelligence Engine - TTP Worker

Worker that processes TTP mapping jobs:
1. Fetches signals and their behaviour units from database
2. For each behaviour, calls MCP to map to TTPs
3. Updates behaviour_units with ttp_id
4. Updates custody chain
5. Marks processing complete

Run with: python -m backend.workers.ttp_worker
"""
import os
import sys
import logging
import signal
import time
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.queue import get_job_queue, Job, QUEUE_TTPS
from backend.database import get_cursor
from backend.database.connection import get_default_tenant_id
from backend.mcp import get_mcp_server
from backend.utils.hashing import compute_ttp_mapping_hash, compute_ttp_provenance_hash
from backend.utils.failure_logger import log_exception

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

_shutdown = False

def signal_handler(signum, frame):
    global _shutdown
    logger.info("Shutdown signal received...")
    _shutdown = True

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

def get_behaviour_units_for_doc(doc_id: int) -> List[Dict[str, Any]]:
    """Get all behaviour units for signals in a document."""
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT bu.id, bu.signal_id, bu.silo_code, bu.behaviour_text, 
                   bu.ttp_id, bu.confidence, s.doc_id
            FROM behaviour_units bu
            JOIN signals s ON bu.signal_id = s.id
            WHERE s.doc_id = %s AND bu.ttp_id IS NULL
            ORDER BY bu.extracted_at
            """,
            (doc_id,)
        )
        return [dict(row) for row in cursor.fetchall()]

def get_or_create_ttp(ttp_code: str, name: str, description: str, harm_category: str, mechanism: str) -> str:
    """Get existing TTP or create new one. Returns TTP id."""
    with get_cursor() as cursor:
        cursor.execute("SELECT id FROM ttps WHERE ttp_code = %s", (ttp_code,))
        row = cursor.fetchone()
        if row:
            return row["id"]
        ttp_id = str(uuid.uuid4())
        external_id = f"ttp_{ttp_code.lower().replace('.','_')}"
        cursor.execute(
            """
            INSERT INTO ttps (id, external_id, ttp_code, name, description, harm_category, mechanism, approval_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'auto_approved')
            """,
            (ttp_id, external_id, ttp_code, name, description, harm_category, mechanism)
        )
        return ttp_id

def map_behaviour_to_ttp(behaviour: Dict[str, Any], mcp: Any) -> Optional[Dict[str, Any]]:
    """Map a behaviour unit to a TTP using MCP."""
    text = behaviour.get("behaviour_text", "")
    if not text or len(text.strip()) < 10:
        return None
    result = mcp.map_to_ttp(text)
    if not result.get("success"):
        logger.warning(f"MCP TTP mapping failed: {result.get('error')}")
        return None
    return result.get("result", {})

def update_behaviour_with_ttp(behaviour_id: str, ttp_id: str, confidence: float):
    """Update behaviour unit with TTP mapping."""
    with get_cursor() as cursor:
        cursor.execute(
            "UPDATE behaviour_units SET ttp_id = %s, confidence = %s, extraction_method = 'mcp_mapping' WHERE id = %s",
            (ttp_id, confidence, behaviour_id)
        )


def create_signal_ttp_mapping(signal_id: str, ttp_id: str, doc_id: int,
                               event_unit_id: int, run_id: int,
                               confidence: float, rationale: str,
                               context_snippet: str = "") -> int:
    """
    Create a signal_ttp_map entry with computed hash.

    Returns the mapping ID.
    """
    # Compute forensic hash
    mapping_hash = compute_ttp_mapping_hash(
        signal_id=signal_id,
        doc_id=doc_id,
        event_unit_id=event_unit_id or 0,
        ttp_id=ttp_id,
        confidence=confidence,
        context_snippet=context_snippet or ""
    )

    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO signal_ttp_map (
                signal_id, ttp_id, doc_id, event_unit_id, run_id,
                confidence, rationale, context_snippet, model_version, hash
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (signal_id, ttp_id, doc_id, event_unit_id, run_id,
             confidence, rationale, context_snippet, "mcp_mapping_v1", mapping_hash)
        )
        return cursor.fetchone()["id"]


def create_ttp_provenance(signal_id: str, ttp_id: str, doc_id: int,
                          event_unit_id: int, proof_text: str,
                          rationale: str, model_version: str = "mcp_mapping_v1") -> int:
    """
    Create a TTP provenance record with computed hash.

    Args:
        signal_id: The signal being documented
        ttp_id: The TTP that was mapped
        doc_id: Source document
        event_unit_id: Source event unit (if known)
        proof_text: Evidence text (first 500 chars of behaviour)
        rationale: MCP's reasoning for the mapping
        model_version: Version of the mapping model

    Returns the provenance ID.
    """
    # Compute forensic hash
    provenance_hash = compute_ttp_provenance_hash(
        signal_id=signal_id,
        ttp_id=ttp_id,
        proof_text=proof_text,
        rationale=rationale or ""
    )

    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO ttp_provenance (
                signal_id, ttp_id, doc_id, event_unit_id,
                proof_text, rationale, model_version, hash
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (signal_id, ttp_id, doc_id, event_unit_id,
             proof_text[:500], rationale, model_version, provenance_hash)
        )
        return cursor.fetchone()["id"]


def process_ttp_job(job: Job) -> bool:
    """Process a single TTP mapping job."""
    doc_id = job.payload["doc_id"]
    run_id = job.payload["run_id"]
    logger.info(f"Processing TTP mapping for doc_id={doc_id}, run_id={run_id}")
    mcp = get_mcp_server()
    try:
        with get_cursor() as cursor:
            cursor.execute("UPDATE processing_runs SET tool_name='ttp_worker_v1', started_at=NOW() WHERE run_id=%s", (run_id,))
        behaviours = get_behaviour_units_for_doc(doc_id)
        logger.info(f"Found {len(behaviours)} unmapped behaviours for doc_id={doc_id}")
        if not behaviours:
            with get_cursor() as cursor:
                cursor.execute("UPDATE processing_runs SET finished_at=NOW(), success=TRUE, error_message='No unmapped behaviours' WHERE run_id=%s", (run_id,))
                cursor.execute("INSERT INTO custody_chain(doc_id,event_type,event_details,related_run_id) VALUES(%s,%s,%s,%s)",
                              (doc_id, "TTP_MAPPED", "0 behaviours to map", run_id))
            return True
        mapped_count = 0
        ttp_counts = {}
        for beh in behaviours:
            mapping = map_behaviour_to_ttp(beh, mcp)
            if mapping and mapping.get("ttp_code"):
                ttp_code = mapping["ttp_code"]
                confidence = mapping.get("confidence", 0.7)
                ttp_id = get_or_create_ttp(
                    ttp_code=ttp_code,
                    name=mapping.get("name", ttp_code),
                    description=mapping.get("description", ""),
                    harm_category=mapping.get("harm_category", "general"),
                    mechanism=mapping.get("mechanism", "unknown")
                )
                update_behaviour_with_ttp(beh["id"], ttp_id, confidence)

                # Create signal_ttp_map entry with forensic hash
                create_signal_ttp_mapping(
                    signal_id=str(beh["signal_id"]),
                    ttp_id=ttp_id,
                    doc_id=doc_id,
                    event_unit_id=None,  # Behaviour units don't have event_unit_id
                    run_id=run_id,
                    confidence=confidence,
                    rationale=mapping.get("rationale", ""),
                    context_snippet=beh.get("behaviour_text", "")[:500]
                )

                # Create TTP provenance record for evidence chain
                create_ttp_provenance(
                    signal_id=str(beh["signal_id"]),
                    ttp_id=ttp_id,
                    doc_id=doc_id,
                    event_unit_id=None,  # Behaviour units don't have event_unit_id
                    proof_text=beh.get("behaviour_text", "")[:500],
                    rationale=mapping.get("rationale", f"MCP mapped behaviour to {ttp_code}")
                )

                mapped_count += 1
                ttp_counts[ttp_code] = ttp_counts.get(ttp_code, 0) + 1
        with get_cursor() as cursor:
            cursor.execute("UPDATE processing_runs SET finished_at=NOW(), success=TRUE WHERE run_id=%s", (run_id,))
            cursor.execute("INSERT INTO custody_chain(doc_id,event_type,event_details,related_run_id) VALUES(%s,%s,%s,%s)",
                          (doc_id, "TTP_MAPPED", f"Mapped {mapped_count} behaviours to TTPs: {ttp_counts}", run_id))

            # Create processing run for pattern detection
            cursor.execute(
                """
                INSERT INTO processing_runs (doc_id, phase, tool_name)
                VALUES (%s, 'PATTERNS', 'pending')
                RETURNING run_id
                """,
                (doc_id,)
            )
            new_run_id = cursor.fetchone()['run_id']

        # Enqueue pattern detection job
        job_queue = get_job_queue()
        job_queue.enqueue_patterns(doc_id=doc_id, run_id=new_run_id)

        logger.info(f"TTP mapping complete for doc_id={doc_id}. Mapped {mapped_count} behaviours.")
        return True
    except Exception as e:
        logger.error(f"TTP mapping failed for doc_id={doc_id}: {e}")
        # Log to pipeline_failures table
        log_exception(doc_id=doc_id, phase='ttps', exception=e, run_id=run_id)
        with get_cursor() as cursor:
            cursor.execute("UPDATE processing_runs SET finished_at=NOW(), success=FALSE, error_message=%s WHERE run_id=%s", (str(e)[:1000], run_id))
            cursor.execute("INSERT INTO custody_chain(doc_id,event_type,event_details,related_run_id) VALUES(%s,%s,%s,%s)",
                          (doc_id, "TTP_MAPPING_FAILED", f"Error: {str(e)[:500]}", run_id))
        return False

def run_worker(poll_interval=5):
    """Run the TTP mapping worker loop."""
    logger.info("TTP worker starting...")
    mcp = get_mcp_server()
    job_queue = get_job_queue()
    while not _shutdown:
        try:
            job = job_queue.dequeue_ttps(timeout=poll_interval)
            if job:
                success = process_ttp_job(job)
                if success:
                    job_queue.complete(QUEUE_TTPS, job.job_id)
                else:
                    job_queue.fail(QUEUE_TTPS, job, "TTP mapping failed")
        except Exception as e:
            logger.error(f"Worker error: {e}")
            time.sleep(poll_interval)
    logger.info("TTP worker stopped")

if __name__ == "__main__":
    run_worker()
