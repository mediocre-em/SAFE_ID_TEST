"""
SAFE Intelligence Engine - Unitise Worker

Worker that processes unitisation jobs:
1. Fetches chunks from database
2. For each chunk, calls MCP to unitise into event units
3. Stores event units with proper metadata and hashes
4. Updates custody chain
5. Enqueues signal extraction job

Run with: python -m backend.workers.unitise_worker
"""
import os
import sys
import json
import logging
import signal
import time
from datetime import datetime
from typing import Optional, List, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.storage import get_storage_client
from backend.queue import get_job_queue, Job, QUEUE_UNITISE
from backend.utils import hash_text
from backend.utils.hashing import compute_unit_hash
from backend.database import get_cursor
from backend.mcp import get_mcp_server
from backend.utils.failure_logger import log_exception, log_pipeline_failure, ERROR_NO_CONTENT
from backend.utils.guardrails import (
    check_chunk_size,
    truncate_oversized,
    check_unit_count,
    MAX_UNITS_PER_CHUNK,
)

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Graceful shutdown flag
_shutdown = False


def signal_handler(signum, frame):
    """Handle shutdown signals."""
    global _shutdown
    logger.info("Shutdown signal received, finishing current job...")
    _shutdown = True


# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def get_chunks_for_doc(doc_id: int) -> List[Dict[str, Any]]:
    """
    Get all chunks for a document.

    Returns list of chunk dicts with text content.
    """
    storage_client = get_storage_client()
    chunks = []

    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT chunk_id, doc_id, extraction_id, section_title,
                   page_start, page_end, start_offset, end_offset, text_pointer
            FROM chunks
            WHERE doc_id = %s
            ORDER BY start_offset
            """,
            (doc_id,)
        )
        rows = cursor.fetchall()

        for row in rows:
            # Fetch chunk text from MinIO
            try:
                text = storage_client.get_chunk(row['text_pointer'])
            except Exception as e:
                logger.warning(f"Could not fetch chunk {row['chunk_id']}: {e}")
                text = ""

            chunks.append({
                "chunk_id": row['chunk_id'],
                "doc_id": row['doc_id'],
                "extraction_id": row['extraction_id'],
                "section_title": row['section_title'],
                "page_start": row['page_start'],
                "page_end": row['page_end'],
                "start_offset": row['start_offset'],
                "end_offset": row['end_offset'],
                "text": text,
            })

    return chunks


def unitise_chunk(chunk: Dict[str, Any], mcp: Any) -> List[Dict[str, Any]]:
    """
    Unitise a single chunk into event units using MCP.

    Args:
        chunk: Chunk dict with text content
        mcp: MCP server instance

    Returns:
        List of event unit dicts
    """
    text = chunk.get("text", "")
    if not text or len(text.strip()) < 20:
        logger.debug(f"Skipping chunk {chunk['chunk_id']} - too short")
        return []

    # Check chunk size and truncate if necessary
    is_ok, warning = check_chunk_size(
        text,
        doc_id=chunk.get('doc_id'),
        chunk_id=chunk.get('chunk_id')
    )
    if not is_ok:
        # Truncate oversized content
        text, was_truncated = truncate_oversized(
            text,
            doc_id=chunk.get('doc_id')
        )
        if was_truncated:
            logger.warning(f"Chunk {chunk['chunk_id']} was truncated due to size limits")
    elif warning:
        logger.info(warning)

    # Call MCP to unitise
    result = mcp.unitise_text(
        text=text,
        doc_id=chunk['doc_id'],
        chunk_id=chunk['chunk_id']
    )

    if not result.get("success"):
        logger.warning(f"MCP unitisation failed for chunk {chunk['chunk_id']}: {result.get('error')}")
        return []

    units = result.get("result", {}).get("event_units", [])

    # Check for excessive unit count
    is_ok, warning = check_unit_count(
        len(units),
        doc_id=chunk.get('doc_id'),
        chunk_id=chunk.get('chunk_id')
    )
    if not is_ok:
        # Truncate to max allowed units
        logger.warning(f"Truncating units from {len(units)} to {MAX_UNITS_PER_CHUNK}")
        units = units[:MAX_UNITS_PER_CHUNK]

    # Calculate offsets within the chunk
    chunk_start = chunk.get("start_offset", 0)

    for unit in units:
        # Try to find the unit text within the chunk to get precise offsets
        raw_text = unit.get("raw_text", "")
        try:
            local_start = text.find(raw_text[:50]) if raw_text else 0
            if local_start == -1:
                local_start = 0
        except:
            local_start = 0

        unit["start_offset"] = chunk_start + local_start
        unit["end_offset"] = chunk_start + local_start + len(raw_text)
        unit["chunk_id"] = chunk["chunk_id"]
        unit["doc_id"] = chunk["doc_id"]

    return units


def store_event_units(doc_id: int, run_id: int, units: List[Dict[str, Any]]) -> int:
    """
    Store event units in the database.

    Returns count of stored units.
    """
    stored_count = 0

    with get_cursor() as cursor:
        for unit in units:
            # Compute unit hash
            unit_hash = compute_unit_hash(
                doc_id=unit.get("doc_id", doc_id),
                chunk_id=unit.get("chunk_id", 0),
                start_offset=unit.get("start_offset", 0),
                end_offset=unit.get("end_offset", 0),
                raw_text=unit.get("raw_text", "")
            )

            # Determine sensitivity based on content
            raw_text = unit.get("raw_text", "").lower()
            if any(word in raw_text for word in ["death", "kill", "strangle", "suicide", "murder"]):
                sensitivity = "high"
            elif any(word in raw_text for word in ["assault", "violence", "abuse", "threat"]):
                sensitivity = "medium"
            else:
                sensitivity = "low"

            # Get candidate_silos as a list (for PostgreSQL text[] type)
            candidate_silos = unit.get("candidate_silos", [])
            if isinstance(candidate_silos, str):
                # Handle case where it's a JSON string like '["Q5"]'
                try:
                    parsed = json.loads(candidate_silos)
                    if isinstance(parsed, list):
                        candidate_silos = parsed
                    else:
                        candidate_silos = [str(parsed)]
                except json.JSONDecodeError:
                    # It's just a plain string like "Q5"
                    candidate_silos = [candidate_silos]

            # Insert event unit
            cursor.execute(
                """
                INSERT INTO event_units (
                    doc_id, chunk_id, run_id,
                    start_offset, end_offset, raw_text,
                    time_reference, location_reference, actor_refs,
                    unit_sensitivity, evidence_flavour, candidate_silos,
                    unit_hash
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING event_unit_id
                """,
                (
                    doc_id,
                    unit.get("chunk_id"),
                    run_id,
                    unit.get("start_offset", 0),
                    unit.get("end_offset", 0),
                    unit.get("raw_text", "")[:10000],  # Limit text length
                    unit.get("time_reference"),
                    unit.get("location_reference"),
                    json.dumps(unit.get("actor_refs", [])),
                    sensitivity,
                    unit.get("evidence_flavour"),
                    candidate_silos,  # Pass as list, psycopg2 converts to text[]
                    unit_hash,
                )
            )
            stored_count += 1

    return stored_count


def process_unitisation_job(job: Job) -> bool:
    """
    Process a single unitisation job.

    Returns True on success, False on failure.
    """
    doc_id = job.payload["doc_id"]
    run_id = job.payload["run_id"]

    logger.info(f"Processing unitisation for doc_id={doc_id}, run_id={run_id}")

    mcp = get_mcp_server()
    job_queue = get_job_queue()

    try:
        # Update processing run to started
        with get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE processing_runs
                SET tool_name = 'unitise_worker_v1', started_at = NOW()
                WHERE run_id = %s
                """,
                (run_id,)
            )

        # Get chunks for this document
        chunks = get_chunks_for_doc(doc_id)
        logger.info(f"Found {len(chunks)} chunks for doc_id={doc_id}")

        if not chunks:
            raise ValueError(f"No chunks found for document {doc_id}")

        # Unitise each chunk
        all_units = []
        for chunk in chunks:
            units = unitise_chunk(chunk, mcp)
            all_units.extend(units)
            logger.debug(f"Chunk {chunk['chunk_id']} produced {len(units)} event units")

        logger.info(f"Total event units created: {len(all_units)}")

        if not all_units:
            # No units extracted - might be empty or unparseable content
            logger.warning(f"No event units extracted from doc_id={doc_id}")
            # Still mark as success but with warning
            with get_cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE processing_runs
                    SET finished_at = NOW(), success = TRUE,
                        error_message = 'No event units extracted - content may be empty or unparseable'
                    WHERE run_id = %s
                    """,
                    (run_id,)
                )

                cursor.execute(
                    """
                    INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                    VALUES (%s, 'UNITISED', %s, %s)
                    """,
                    (doc_id, "0 event units extracted (empty or unparseable)", run_id)
                )

            return True

        # Store event units
        stored_count = store_event_units(doc_id, run_id, all_units)

        # Update processing run to success
        with get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE processing_runs
                SET finished_at = NOW(), success = TRUE
                WHERE run_id = %s
                """,
                (run_id,)
            )

            # Add custody chain event
            cursor.execute(
                """
                INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                VALUES (%s, 'UNITISED', %s, %s)
                """,
                (
                    doc_id,
                    f"Created {stored_count} event units from {len(chunks)} chunks",
                    run_id
                )
            )

            # Create processing run for signal extraction
            cursor.execute(
                """
                INSERT INTO processing_runs (doc_id, phase, tool_name)
                VALUES (%s, 'SIGNALS', 'pending')
                RETURNING run_id
                """,
                (doc_id,)
            )
            new_run_id = cursor.fetchone()['run_id']

        # Enqueue signal extraction job
        job_queue.enqueue_signals(doc_id=doc_id, run_id=new_run_id)

        # Log MCP usage
        usage = mcp.get_usage_stats()
        logger.info(f"Unitisation complete for doc_id={doc_id}. MCP tokens used: {usage['total_tokens']}")

        return True

    except Exception as e:
        logger.error(f"Unitisation failed for doc_id={doc_id}: {e}")

        # Log to pipeline_failures table
        log_exception(
            doc_id=doc_id,
            phase='unitise',
            exception=e,
            run_id=run_id
        )

        # Update processing run to failed
        with get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE processing_runs
                SET finished_at = NOW(), success = FALSE, error_message = %s
                WHERE run_id = %s
                """,
                (str(e)[:1000], run_id)
            )

            # Add custody event for failure
            cursor.execute(
                """
                INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                VALUES (%s, 'UNITISATION_FAILED', %s, %s)
                """,
                (doc_id, f"Error: {str(e)[:500]}", run_id)
            )

        return False


def run_worker(poll_interval: int = 5):
    """
    Run the unitisation worker loop.

    Args:
        poll_interval: Seconds to wait between queue polls
    """
    logger.info("Unitise worker starting...")

    # Check MCP health
    mcp = get_mcp_server()
    health = mcp.health_check()
    if health["status"] != "healthy":
        logger.warning(f"MCP server not fully healthy: {health}")

    job_queue = get_job_queue()

    while not _shutdown:
        try:
            # Blocking dequeue with timeout
            job = job_queue.dequeue_unitise(timeout=poll_interval)

            if job:
                success = process_unitisation_job(job)

                if success:
                    job_queue.complete(QUEUE_UNITISE, job.job_id)
                else:
                    job_queue.fail(QUEUE_UNITISE, job, "Unitisation processing failed")

        except Exception as e:
            logger.error(f"Worker error: {e}")
            time.sleep(poll_interval)

    logger.info("Unitise worker shutdown complete")


if __name__ == "__main__":
    run_worker()
