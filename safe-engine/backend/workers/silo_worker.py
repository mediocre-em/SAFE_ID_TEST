"""
SAFE Intelligence Engine - Silo Worker

Worker that processes silo classification jobs:
1. Fetches signals from database
2. For each signal, calls MCP to classify into Q1-Q6 silos
3. Stores classifications with proper metadata
4. Updates custody chain
5. Enqueues TTP mapping job

Run with: python -m backend.workers.silo_worker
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

from backend.queue import get_job_queue, Job, QUEUE_SILOS
from backend.database import get_cursor
from backend.database.connection import get_default_tenant_id
from backend.mcp import get_mcp_server
from backend.utils.hashing import compute_silo_hash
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

SILO_DEFINITIONS = {
    "Q1": {"name": "Research Evidence", "audience": "Researchers"},
    "Q2": {"name": "Policy Briefings", "audience": "Government"},
    "Q3": {"name": "Survivor Stories", "audience": "Public"},
    "Q4": {"name": "Practitioner Guidance", "audience": "Social workers"},
    "Q5": {"name": "Legal Case Support", "audience": "Lawyers"},
    "Q6": {"name": "Perpetrator Programs", "audience": "Facilitators"},
}

def get_signals_for_doc(doc_id: int) -> List[Dict[str, Any]]:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT id, external_id, original_content, doc_id FROM signals WHERE doc_id = %s",
            (doc_id,)
        )
        return [dict(row) for row in cursor.fetchall()]

def classify_signal(signal_data: Dict[str, Any], mcp: Any) -> List[Dict[str, Any]]:
    content = signal_data.get("original_content", "")
    if not content or len(content.strip()) < 20:
        return []
    result = mcp.classify_silos(content)
    if not result.get("success"):
        return []
    classifications = result.get("result", {}).get("classifications", [])
    for cls in classifications:
        cls["signal_id"] = signal_data.get("id")
    return classifications

def store_classifications(doc_id, run_id, classifications, tenant_id):
    stored = 0
    with get_cursor() as cursor:
        for cls in classifications:
            signal_id = cls.get("signal_id")
            silo_code = cls.get("silo_code")
            if not signal_id or not silo_code:
                continue

            # Build view payload for hashing
            view_payload = {
                "domain_classification": cls.get("domain_classification", "general"),
                "confidence_band": cls.get("confidence_band", "MEDIUM"),
                "bias_notes": cls.get("bias_notes"),
                "adversarial_notes": cls.get("adversarial_notes"),
                "metadata": cls.get("metadata", {}),
            }

            # Get current version number
            cursor.execute(
                "SELECT COUNT(*) as version_count FROM silo_classifications WHERE signal_id=%s AND silo_code=%s AND tenant_id=%s",
                (signal_id, silo_code, tenant_id)
            )
            version_count = cursor.fetchone()["version_count"]
            view_version = version_count + 1

            # Compute silo hash
            silo_hash = compute_silo_hash(
                signal_id=str(signal_id),
                silo=silo_code,
                view_version=view_version,
                view_payload=view_payload
            )

            cursor.execute(
                "SELECT id FROM silo_classifications WHERE signal_id=%s AND silo_code=%s AND tenant_id=%s",
                (signal_id, silo_code, tenant_id)
            )
            if cursor.fetchone():
                # Update existing - compute new hash for updated version
                cursor.execute(
                    """UPDATE silo_classifications
                       SET domain_classification=%s, confidence_band=%s, hash=%s
                       WHERE signal_id=%s AND silo_code=%s AND tenant_id=%s""",
                    (cls.get("domain_classification","general"), cls.get("confidence_band","MEDIUM"),
                     silo_hash, signal_id, silo_code, tenant_id)
                )
            else:
                # Insert new
                cursor.execute(
                    """INSERT INTO silo_classifications(signal_id,silo_code,tenant_id,domain_classification,confidence_band,classifier_version,hash)
                       VALUES(%s,%s,%s,%s,%s,%s,%s)""",
                    (signal_id, silo_code, tenant_id, cls.get("domain_classification","general"),
                     cls.get("confidence_band","MEDIUM"), "silo_worker_v1", silo_hash)
                )
            stored += 1
    return stored

def process_silo_job(job):
    doc_id = job.payload["doc_id"]
    run_id = job.payload["run_id"]
    logger.info(f"Processing silo classification for doc_id={doc_id}")
    mcp = get_mcp_server()
    job_queue = get_job_queue()
    try:
        tenant_id = get_default_tenant_id()
        with get_cursor() as cursor:
            cursor.execute("UPDATE processing_runs SET tool_name='silo_worker_v1', started_at=NOW() WHERE run_id=%s", (run_id,))
        signals = get_signals_for_doc(doc_id)
        if not signals:
            raise ValueError(f"No signals for doc {doc_id}")
        all_cls = []
        for sig in signals:
            all_cls.extend(classify_signal(sig, mcp))
        stored = store_classifications(doc_id, run_id, all_cls, tenant_id)
        with get_cursor() as cursor:
            cursor.execute("UPDATE processing_runs SET finished_at=NOW(), success=TRUE WHERE run_id=%s", (run_id,))
            cursor.execute("INSERT INTO custody_chain(doc_id,event_type,event_details,related_run_id) VALUES(%s,%s,%s,%s)",
                          (doc_id, "SILO_CLASSIFIED", f"Created {stored} classifications", run_id))
            cursor.execute("INSERT INTO processing_runs(doc_id,phase,tool_name) VALUES(%s,'TTP','pending') RETURNING run_id", (doc_id,))
            new_run_id = cursor.fetchone()["run_id"]
        job_queue.enqueue_ttps(doc_id=doc_id, run_id=new_run_id)
        return True
    except Exception as e:
        logger.error(f"Failed: {e}")
        # Log to pipeline_failures table
        log_exception(doc_id=doc_id, phase='silos', exception=e, run_id=run_id)
        with get_cursor() as cursor:
            cursor.execute("UPDATE processing_runs SET finished_at=NOW(), success=FALSE, error_message=%s WHERE run_id=%s", (str(e)[:1000], run_id))
        return False

def run_worker(poll_interval=5):
    logger.info("Silo worker starting...")
    mcp = get_mcp_server()
    job_queue = get_job_queue()
    while not _shutdown:
        try:
            job = job_queue.dequeue_silos(timeout=poll_interval)
            if job:
                success = process_silo_job(job)
                if success:
                    job_queue.complete(QUEUE_SILOS, job.job_id)
                else:
                    job_queue.fail(QUEUE_SILOS, job, "Silo classification failed")
        except Exception as e:
            logger.error(f"Worker error: {e}")
            time.sleep(poll_interval)
    logger.info("Silo worker stopped")

if __name__ == "__main__":
    run_worker()
