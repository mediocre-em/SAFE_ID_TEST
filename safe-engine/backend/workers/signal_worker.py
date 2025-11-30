"""
SAFE Intelligence Engine - Signal Worker

Worker that processes signal extraction jobs:
1. Fetches event units from database
2. For each event unit, calls MCP to extract signals
3. Stores signals with proper metadata and hashes
4. Links signals to documents and event units
5. Updates custody chain
6. Enqueues silo classification job

Run with: python -m backend.workers.signal_worker
"""
import os
import sys
import json
import logging
import signal
import time
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any

from psycopg2.extras import Json

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.queue import get_job_queue, Job, QUEUE_SIGNALS
from backend.utils.hashing import compute_signal_hash, hash_text
from backend.database import get_cursor
from backend.database.connection import get_default_tenant_id
from backend.mcp import get_mcp_server
from backend.utils.failure_logger import log_exception, log_pipeline_failure, ERROR_NO_SIGNALS
from backend.enrichment import auto_tag_signal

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


def get_event_units_for_doc(doc_id: int) -> List[Dict[str, Any]]:
    """
    Get all event units for a document.

    Returns list of event unit dicts.
    """
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT event_unit_id, doc_id, chunk_id, run_id,
                   start_offset, end_offset, raw_text,
                   time_reference, location_reference, actor_refs,
                   unit_sensitivity, evidence_flavour, candidate_silos
            FROM event_units
            WHERE doc_id = %s
            ORDER BY start_offset
            """,
            (doc_id,)
        )
        return [dict(row) for row in cursor.fetchall()]


def extract_signals_from_unit(event_unit: Dict[str, Any], mcp: Any) -> List[Dict[str, Any]]:
    """
    Extract signals from an event unit using MCP.

    Args:
        event_unit: Event unit dict
        mcp: MCP server instance

    Returns:
        List of signal dicts
    """
    raw_text = event_unit.get("raw_text", "")
    if not raw_text or len(raw_text.strip()) < 20:
        logger.debug(f"Skipping event unit {event_unit.get('event_unit_id')} - too short")
        return []

    # Prepare event unit for MCP
    unit_for_mcp = {
        "raw_text": raw_text,
        "time_reference": event_unit.get("time_reference"),
        "location_reference": event_unit.get("location_reference"),
        "actor_refs": event_unit.get("actor_refs"),
        "evidence_flavour": event_unit.get("evidence_flavour"),
    }

    # Call MCP to extract signals
    result = mcp.extract_signals(unit_for_mcp)

    if not result.get("success"):
        logger.warning(f"MCP signal extraction failed: {result.get('error')}")
        return []

    signals = result.get("result", {}).get("signals", [])

    # Add metadata from event unit to each signal
    for sig in signals:
        sig["event_unit_id"] = event_unit.get("event_unit_id")
        sig["doc_id"] = event_unit.get("doc_id")
        sig["evidence_flavour"] = event_unit.get("evidence_flavour")

    return signals


def generate_external_id(prefix: str = "sig") -> str:
    """Generate a safe external ID."""
    short_uuid = str(uuid.uuid4())[:12].replace('-', '')
    return f"{prefix}_{short_uuid}"


def store_signals(doc_id: int, run_id: int, signals: List[Dict[str, Any]], tenant_id: str) -> Dict[str, Any]:
    """
    Store signals in the database using the existing signals table schema.
    After storing, auto-tags each signal with topics and systems.

    Returns dict with stored_count and enrichment_summary.
    """
    stored_count = 0
    stored_signals = []  # Track for auto-tagging

    with get_cursor() as cursor:
        for sig in signals:
            # Generate IDs
            signal_id = str(uuid.uuid4())
            external_id = generate_external_id()

            # Compute content hash (existing schema field)
            content = sig.get("behaviour_text", "") + sig.get("context_text", "")
            content_hash = hash_text(content)

            # Compute signal hash (new field)
            signal_hash = compute_signal_hash(
                doc_id=sig.get("doc_id", doc_id),
                event_unit_id=sig.get("event_unit_id", 0),
                behaviour_text=sig.get("behaviour_text", ""),
                context_text=sig.get("context_text", "")
            )

            # Build original_content from behaviour + context
            original_content = f"{sig.get('behaviour_text', '')}\n\nContext: {sig.get('context_text', '')}"

            # Insert into signals table (matching schema_v2_fixed.sql)
            cursor.execute(
                """
                INSERT INTO signals (
                    id, external_id, tenant_id,
                    original_content, content_hash,
                    status, doc_id, event_unit_id, signal_hash
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    signal_id,
                    external_id,
                    tenant_id,
                    original_content[:10000],  # Limit length
                    content_hash,
                    'operational',
                    doc_id,
                    sig.get("event_unit_id"),
                    signal_hash,
                )
            )

            # Insert provenance
            cursor.execute(
                """
                INSERT INTO signal_provenance (
                    signal_id, source_channel, source_metadata, trust_chain
                ) VALUES (%s, %s, %s, %s)
                """,
                (
                    signal_id,
                    'document_ingestion',
                    Json({
                        "doc_id": doc_id,
                        "event_unit_id": sig.get("event_unit_id"),
                        "run_id": run_id,
                        "actor_role": sig.get("actor_role"),
                        "signal_kind": sig.get("signal_kind"),
                        "harm_domains": sig.get("harm_domains", []),
                    }),
                    'extract_worker -> unitise_worker -> signal_worker'
                )
            )

            # Insert behaviour unit linking signal to potential TTPs
            if sig.get("harm_domains"):
                for domain in sig.get("harm_domains", []):
                    cursor.execute(
                        """
                        INSERT INTO behaviour_units (
                            signal_id, silo_code, tenant_id,
                            behaviour_text, confidence
                        ) VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            signal_id,
                            'Q4',  # Harm domains relate to Q4 (perpetrator tactics)
                            tenant_id,
                            f"{sig.get('actor_role', 'unknown')}: {sig.get('behaviour_text', '')} [{domain}]",
                            0.7,  # Default confidence
                        )
                    )

            stored_count += 1
            stored_signals.append({
                'signal_id': signal_id,
                'external_id': external_id,
                'content': original_content
            })
            logger.debug(f"Stored signal {external_id} ({sig.get('signal_kind')})")

    # Phase 11: Auto-tag signals with topics and systems
    enrichment_summary = {
        'signals_tagged': 0,
        'topics_applied': 0,
        'systems_applied': 0
    }

    for stored in stored_signals:
        try:
            result = auto_tag_signal(stored['signal_id'], stored['content'])
            if result['applied_topics'] or result['applied_systems']:
                enrichment_summary['signals_tagged'] += 1
                enrichment_summary['topics_applied'] += len(result['applied_topics'])
                enrichment_summary['systems_applied'] += len(result['applied_systems'])
        except Exception as e:
            logger.warning(f"Auto-tag failed for {stored['external_id']}: {e}")

    if enrichment_summary['signals_tagged'] > 0:
        logger.info(
            f"Auto-enrichment: {enrichment_summary['signals_tagged']} signals tagged, "
            f"{enrichment_summary['topics_applied']} topics, {enrichment_summary['systems_applied']} systems"
        )

    return {
        'stored_count': stored_count,
        'enrichment': enrichment_summary
    }


def process_signal_job(job: Job) -> bool:
    """
    Process a single signal extraction job.

    Returns True on success, False on failure.
    """
    doc_id = job.payload["doc_id"]
    run_id = job.payload["run_id"]

    logger.info(f"Processing signal extraction for doc_id={doc_id}, run_id={run_id}")

    mcp = get_mcp_server()
    job_queue = get_job_queue()

    try:
        # Get tenant ID
        tenant_id = get_default_tenant_id()

        # Update processing run to started
        with get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE processing_runs
                SET tool_name = 'signal_worker_v1', started_at = NOW(),
                    model_version = %s
                WHERE run_id = %s
                """,
                (mcp.model, run_id)
            )

        # Get event units for this document
        event_units = get_event_units_for_doc(doc_id)
        logger.info(f"Found {len(event_units)} event units for doc_id={doc_id}")

        if not event_units:
            raise ValueError(f"No event units found for document {doc_id}")

        # Extract signals from each event unit
        all_signals = []
        for unit in event_units:
            signals = extract_signals_from_unit(unit, mcp)
            all_signals.extend(signals)
            logger.debug(f"Event unit {unit['event_unit_id']} produced {len(signals)} signals")

        logger.info(f"Total signals extracted: {len(all_signals)}")

        if not all_signals:
            logger.warning(f"No signals extracted from doc_id={doc_id}")
            with get_cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE processing_runs
                    SET finished_at = NOW(), success = TRUE,
                        error_message = 'No signals extracted'
                    WHERE run_id = %s
                    """,
                    (run_id,)
                )

                cursor.execute(
                    """
                    INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                    VALUES (%s, 'SIGNALS_CREATED', %s, %s)
                    """,
                    (doc_id, "0 signals extracted", run_id)
                )

            return True

        # Store signals and auto-tag
        store_result = store_signals(doc_id, run_id, all_signals, tenant_id)
        stored_count = store_result['stored_count']
        enrichment = store_result['enrichment']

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

            # Add custody chain event with enrichment info
            enrichment_info = ""
            if enrichment['signals_tagged'] > 0:
                enrichment_info = f", auto-tagged {enrichment['signals_tagged']} ({enrichment['topics_applied']} topics, {enrichment['systems_applied']} systems)"

            cursor.execute(
                """
                INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                VALUES (%s, 'SIGNALS_CREATED', %s, %s)
                """,
                (
                    doc_id,
                    f"Created {stored_count} signals from {len(event_units)} event units{enrichment_info}",
                    run_id
                )
            )

            # Create processing run for silo classification
            cursor.execute(
                """
                INSERT INTO processing_runs (doc_id, phase, tool_name)
                VALUES (%s, 'SILOS', 'pending')
                RETURNING run_id
                """,
                (doc_id,)
            )
            new_run_id = cursor.fetchone()['run_id']

        # Enqueue silo classification job
        job_queue.enqueue_silos(doc_id=doc_id, run_id=new_run_id)

        # Log MCP usage
        usage = mcp.get_usage_stats()
        logger.info(f"Signal extraction complete for doc_id={doc_id}. MCP tokens: {usage['total_tokens']}")

        return True

    except Exception as e:
        logger.error(f"Signal extraction failed for doc_id={doc_id}: {e}")

        # Log to pipeline_failures table
        log_exception(
            doc_id=doc_id,
            phase='signals',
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
                VALUES (%s, 'SIGNAL_EXTRACTION_FAILED', %s, %s)
                """,
                (doc_id, f"Error: {str(e)[:500]}", run_id)
            )

        return False


def run_worker(poll_interval: int = 5):
    """
    Run the signal extraction worker loop.

    Args:
        poll_interval: Seconds to wait between queue polls
    """
    logger.info("Signal worker starting...")

    # Check MCP health
    mcp = get_mcp_server()
    health = mcp.health_check()
    if health["status"] != "healthy":
        logger.warning(f"MCP server not fully healthy: {health}")

    job_queue = get_job_queue()

    while not _shutdown:
        try:
            # Blocking dequeue with timeout
            job = job_queue.dequeue_signals(timeout=poll_interval)

            if job:
                success = process_signal_job(job)

                if success:
                    job_queue.complete(QUEUE_SIGNALS, job.job_id)
                else:
                    job_queue.fail(QUEUE_SIGNALS, job, "Signal extraction failed")

        except Exception as e:
            logger.error(f"Worker error: {e}")
            time.sleep(poll_interval)

    logger.info("Signal worker shutdown complete")


if __name__ == "__main__":
    run_worker()
