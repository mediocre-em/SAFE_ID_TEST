#!/usr/bin/env python3
"""
SAFE Intelligence Engine - Corpus Stress Test

Concurrency and stress testing for the pipeline:
- Tests parallel document ingestion
- Measures throughput and latency
- Identifies bottlenecks and resource limits
- Validates queue behavior under load

Tickets 10.12-10.13: Concurrency stress testing

Usage:
    python corpus_stress.py --workers=N --docs=M
    python corpus_stress.py --mode=burst --count=20
    python corpus_stress.py --mode=sustained --duration=300
"""
import os
import sys
import json
import time
import argparse
import logging
import threading
import concurrent.futures
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database import get_cursor
from backend.queue import get_job_queue
from backend.storage import get_storage_client

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Default corpus directory
CORPUS_DIR = Path(__file__).parent / "corpus"


@dataclass
class StressTestResult:
    """Results from a stress test run."""
    mode: str
    start_time: datetime
    end_time: datetime
    docs_submitted: int
    docs_completed: int
    docs_failed: int
    total_duration_seconds: float
    avg_latency_seconds: float
    max_latency_seconds: float
    min_latency_seconds: float
    throughput_docs_per_minute: float
    queue_depth_max: int
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "mode": self.mode,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "docs_submitted": self.docs_submitted,
            "docs_completed": self.docs_completed,
            "docs_failed": self.docs_failed,
            "total_duration_seconds": round(self.total_duration_seconds, 2),
            "avg_latency_seconds": round(self.avg_latency_seconds, 2),
            "max_latency_seconds": round(self.max_latency_seconds, 2),
            "min_latency_seconds": round(self.min_latency_seconds, 2),
            "throughput_docs_per_minute": round(self.throughput_docs_per_minute, 2),
            "queue_depth_max": self.queue_depth_max,
            "error_count": len(self.errors),
            "errors": self.errors[:10],  # First 10 errors
        }


@dataclass
class DocTracker:
    """Track individual document progress."""
    doc_id: int
    submit_time: datetime
    complete_time: Optional[datetime] = None
    status: str = "pending"
    error: Optional[str] = None

    @property
    def latency_seconds(self) -> float:
        if self.complete_time:
            return (self.complete_time - self.submit_time).total_seconds()
        return 0.0


def get_corpus_files() -> List[Dict[str, Any]]:
    """Load corpus manifest and return file list."""
    manifest_path = CORPUS_DIR / "manifest.json"

    if not manifest_path.exists():
        logger.error(f"Manifest not found: {manifest_path}")
        return []

    with open(manifest_path) as f:
        manifest = json.load(f)

    files = []
    for entry in manifest:
        file_path = CORPUS_DIR / entry["path"]
        if file_path.exists():
            with open(file_path) as f:
                content = f.read()
            files.append({
                "path": str(file_path),
                "content": content,
                "metadata": entry,
            })
        else:
            logger.warning(f"File not found: {file_path}")

    return files


def submit_document(content: str, filename: str, metadata: dict) -> Optional[int]:
    """
    Submit a single document to the pipeline.

    Returns doc_id on success, None on failure.
    """
    storage = get_storage_client()
    queue = get_job_queue()

    try:
        with get_cursor() as cursor:
            # Create document record (matching schema_v2_fixed.sql)
            import hashlib
            content_hash = hashlib.sha256(content.encode()).hexdigest()

            cursor.execute(
                """
                INSERT INTO documents (
                    external_ref, storage_path, hash,
                    doc_type, jurisdiction, intel_type
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING doc_id
                """,
                (
                    f"stress-{filename}",
                    f"stress://{filename}",
                    content_hash,
                    metadata.get("doc_type", "unknown"),
                    metadata.get("jurisdiction", "AU"),
                    metadata.get("intel_type", "research"),
                )
            )
            doc_id = cursor.fetchone()['doc_id']

            # Store document content in MinIO
            pointer = storage.store_document(
                doc_id=doc_id,
                file_data=content.encode(),
                filename=filename,
                content_type="text/plain"
            )

            cursor.execute(
                "UPDATE documents SET storage_path = %s WHERE doc_id = %s",
                (pointer, doc_id)
            )

            # Create processing run
            cursor.execute(
                """
                INSERT INTO processing_runs (doc_id, phase, tool_name)
                VALUES (%s, 'EXTRACT', 'pending')
                RETURNING run_id
                """,
                (doc_id,)
            )
            run_id = cursor.fetchone()['run_id']

        # Enqueue extraction job
        queue.enqueue_extract(doc_id=doc_id, run_id=run_id)

        return doc_id

    except Exception as e:
        logger.error(f"Failed to submit document: {e}")
        return None


def check_document_status(doc_id: int) -> str:
    """Check the processing status of a document."""
    with get_cursor() as cursor:
        # Check for completed pattern processing (final stage)
        cursor.execute(
            """
            SELECT success FROM processing_runs
            WHERE doc_id = %s AND phase = 'PATTERNS'
            ORDER BY run_id DESC LIMIT 1
            """,
            (doc_id,)
        )
        row = cursor.fetchone()

        if row:
            return "completed" if row['success'] else "failed"

        # Check for any failures
        cursor.execute(
            """
            SELECT COUNT(*) as failed FROM processing_runs
            WHERE doc_id = %s AND success = FALSE
            """,
            (doc_id,)
        )
        if cursor.fetchone()['failed'] > 0:
            return "failed"

        return "processing"


def get_queue_depths() -> Dict[str, int]:
    """Get current queue depths for all queues."""
    queue = get_job_queue()
    return {
        "extract": queue.queue_length("extract"),
        "unitise": queue.queue_length("unitise"),
        "signals": queue.queue_length("signals"),
        "silos": queue.queue_length("silos"),
        "ttps": queue.queue_length("ttps"),
        "patterns": queue.queue_length("patterns"),
    }


def run_burst_test(
    num_docs: int,
    timeout_seconds: int = 600,
    poll_interval: int = 5
) -> StressTestResult:
    """
    Run a burst test - submit all documents at once.

    Args:
        num_docs: Number of documents to submit
        timeout_seconds: Maximum time to wait for completion
        poll_interval: Seconds between status checks
    """
    logger.info(f"Starting burst test with {num_docs} documents")

    start_time = datetime.utcnow()
    corpus_files = get_corpus_files()

    if not corpus_files:
        raise ValueError("No corpus files found")

    # Track documents
    trackers: List[DocTracker] = []
    errors = []
    max_queue_depth = 0

    # Submit all documents at once
    for i in range(num_docs):
        file_info = corpus_files[i % len(corpus_files)]
        filename = f"stress_test_{i}_{Path(file_info['path']).name}"

        doc_id = submit_document(
            content=file_info["content"],
            filename=filename,
            metadata=file_info["metadata"]
        )

        if doc_id:
            trackers.append(DocTracker(
                doc_id=doc_id,
                submit_time=datetime.utcnow(),
                status="processing"
            ))
        else:
            errors.append(f"Failed to submit document {i}")

    logger.info(f"Submitted {len(trackers)} documents, waiting for completion...")

    # Wait for completion
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        # Check queue depths
        depths = get_queue_depths()
        total_depth = sum(depths.values())
        max_queue_depth = max(max_queue_depth, total_depth)

        # Check document statuses
        pending = 0
        for tracker in trackers:
            if tracker.status == "processing":
                status = check_document_status(tracker.doc_id)
                if status != "processing":
                    tracker.status = status
                    tracker.complete_time = datetime.utcnow()
                    if status == "failed":
                        tracker.error = f"Document {tracker.doc_id} failed"
                else:
                    pending += 1

        if pending == 0:
            logger.info("All documents completed")
            break

        logger.info(f"Pending: {pending}, Queue depth: {total_depth}")
        time.sleep(poll_interval)

    end_time = datetime.utcnow()

    # Calculate metrics
    completed = [t for t in trackers if t.status == "completed"]
    failed = [t for t in trackers if t.status == "failed"]

    latencies = [t.latency_seconds for t in completed if t.latency_seconds > 0]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    max_latency = max(latencies) if latencies else 0
    min_latency = min(latencies) if latencies else 0

    duration = (end_time - start_time).total_seconds()
    throughput = (len(completed) / duration * 60) if duration > 0 else 0

    return StressTestResult(
        mode="burst",
        start_time=start_time,
        end_time=end_time,
        docs_submitted=len(trackers),
        docs_completed=len(completed),
        docs_failed=len(failed),
        total_duration_seconds=duration,
        avg_latency_seconds=avg_latency,
        max_latency_seconds=max_latency,
        min_latency_seconds=min_latency,
        throughput_docs_per_minute=throughput,
        queue_depth_max=max_queue_depth,
        errors=errors + [t.error for t in failed if t.error],
    )


def run_sustained_test(
    duration_seconds: int,
    docs_per_minute: float = 2.0,
    timeout_buffer: int = 300
) -> StressTestResult:
    """
    Run a sustained test - submit documents at a steady rate.

    Args:
        duration_seconds: How long to run the test
        docs_per_minute: Target submission rate
        timeout_buffer: Extra time to wait for completion after submission ends
    """
    logger.info(f"Starting sustained test for {duration_seconds}s at {docs_per_minute} docs/min")

    start_time = datetime.utcnow()
    corpus_files = get_corpus_files()

    if not corpus_files:
        raise ValueError("No corpus files found")

    trackers: List[DocTracker] = []
    errors = []
    max_queue_depth = 0

    interval = 60.0 / docs_per_minute
    end_submission = time.time() + duration_seconds
    doc_idx = 0

    # Submit documents at steady rate
    while time.time() < end_submission:
        file_info = corpus_files[doc_idx % len(corpus_files)]
        filename = f"sustained_test_{doc_idx}_{Path(file_info['path']).name}"

        doc_id = submit_document(
            content=file_info["content"],
            filename=filename,
            metadata=file_info["metadata"]
        )

        if doc_id:
            trackers.append(DocTracker(
                doc_id=doc_id,
                submit_time=datetime.utcnow(),
                status="processing"
            ))
        else:
            errors.append(f"Failed to submit document {doc_idx}")

        doc_idx += 1

        # Check queue depths
        depths = get_queue_depths()
        total_depth = sum(depths.values())
        max_queue_depth = max(max_queue_depth, total_depth)

        if doc_idx % 5 == 0:
            logger.info(f"Submitted {doc_idx} docs, queue depth: {total_depth}")

        time.sleep(interval)

    logger.info(f"Submission complete, submitted {len(trackers)} docs. Waiting for completion...")

    # Wait for completion
    deadline = time.time() + timeout_buffer
    while time.time() < deadline:
        depths = get_queue_depths()
        total_depth = sum(depths.values())
        max_queue_depth = max(max_queue_depth, total_depth)

        pending = 0
        for tracker in trackers:
            if tracker.status == "processing":
                status = check_document_status(tracker.doc_id)
                if status != "processing":
                    tracker.status = status
                    tracker.complete_time = datetime.utcnow()
                else:
                    pending += 1

        if pending == 0:
            logger.info("All documents completed")
            break

        logger.info(f"Pending: {pending}, Queue depth: {total_depth}")
        time.sleep(5)

    end_time = datetime.utcnow()

    # Calculate metrics
    completed = [t for t in trackers if t.status == "completed"]
    failed = [t for t in trackers if t.status == "failed"]

    latencies = [t.latency_seconds for t in completed if t.latency_seconds > 0]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    max_latency = max(latencies) if latencies else 0
    min_latency = min(latencies) if latencies else 0

    duration = (end_time - start_time).total_seconds()
    throughput = (len(completed) / duration * 60) if duration > 0 else 0

    return StressTestResult(
        mode="sustained",
        start_time=start_time,
        end_time=end_time,
        docs_submitted=len(trackers),
        docs_completed=len(completed),
        docs_failed=len(failed),
        total_duration_seconds=duration,
        avg_latency_seconds=avg_latency,
        max_latency_seconds=max_latency,
        min_latency_seconds=min_latency,
        throughput_docs_per_minute=throughput,
        queue_depth_max=max_queue_depth,
        errors=errors + [t.error for t in failed if t.error],
    )


def run_concurrency_test(num_workers: int = 4, docs_per_worker: int = 5) -> StressTestResult:
    """
    Run a concurrency test with multiple parallel submitters.

    Args:
        num_workers: Number of parallel submission threads
        docs_per_worker: Documents each worker should submit
    """
    logger.info(f"Starting concurrency test with {num_workers} workers, {docs_per_worker} docs each")

    start_time = datetime.utcnow()
    corpus_files = get_corpus_files()

    if not corpus_files:
        raise ValueError("No corpus files found")

    all_trackers: List[DocTracker] = []
    errors = []
    lock = threading.Lock()

    def worker_submit(worker_id: int):
        local_trackers = []
        for i in range(docs_per_worker):
            file_info = corpus_files[(worker_id * docs_per_worker + i) % len(corpus_files)]
            filename = f"concurrency_w{worker_id}_d{i}_{Path(file_info['path']).name}"

            doc_id = submit_document(
                content=file_info["content"],
                filename=filename,
                metadata=file_info["metadata"]
            )

            if doc_id:
                local_trackers.append(DocTracker(
                    doc_id=doc_id,
                    submit_time=datetime.utcnow(),
                    status="processing"
                ))

        with lock:
            all_trackers.extend(local_trackers)

    # Submit documents in parallel
    with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = [executor.submit(worker_submit, i) for i in range(num_workers)]
        concurrent.futures.wait(futures)

    logger.info(f"Submitted {len(all_trackers)} documents, waiting for completion...")

    # Wait for completion (same as burst test)
    max_queue_depth = 0
    deadline = time.time() + 600

    while time.time() < deadline:
        depths = get_queue_depths()
        total_depth = sum(depths.values())
        max_queue_depth = max(max_queue_depth, total_depth)

        pending = 0
        for tracker in all_trackers:
            if tracker.status == "processing":
                status = check_document_status(tracker.doc_id)
                if status != "processing":
                    tracker.status = status
                    tracker.complete_time = datetime.utcnow()
                else:
                    pending += 1

        if pending == 0:
            break

        logger.info(f"Pending: {pending}, Queue depth: {total_depth}")
        time.sleep(5)

    end_time = datetime.utcnow()

    # Calculate metrics
    completed = [t for t in all_trackers if t.status == "completed"]
    failed = [t for t in all_trackers if t.status == "failed"]

    latencies = [t.latency_seconds for t in completed if t.latency_seconds > 0]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    max_latency = max(latencies) if latencies else 0
    min_latency = min(latencies) if latencies else 0

    duration = (end_time - start_time).total_seconds()
    throughput = (len(completed) / duration * 60) if duration > 0 else 0

    return StressTestResult(
        mode=f"concurrency_{num_workers}w",
        start_time=start_time,
        end_time=end_time,
        docs_submitted=len(all_trackers),
        docs_completed=len(completed),
        docs_failed=len(failed),
        total_duration_seconds=duration,
        avg_latency_seconds=avg_latency,
        max_latency_seconds=max_latency,
        min_latency_seconds=min_latency,
        throughput_docs_per_minute=throughput,
        queue_depth_max=max_queue_depth,
        errors=errors,
    )


def print_results(result: StressTestResult):
    """Print stress test results in a formatted way."""
    print("\n" + "=" * 60)
    print(f"STRESS TEST RESULTS - {result.mode.upper()}")
    print("=" * 60)
    print(f"Duration:      {result.total_duration_seconds:.1f} seconds")
    print(f"Docs Submitted: {result.docs_submitted}")
    print(f"Docs Completed: {result.docs_completed}")
    print(f"Docs Failed:    {result.docs_failed}")
    print(f"Success Rate:   {result.docs_completed / max(result.docs_submitted, 1) * 100:.1f}%")
    print("-" * 60)
    print(f"Throughput:     {result.throughput_docs_per_minute:.2f} docs/minute")
    print(f"Avg Latency:    {result.avg_latency_seconds:.1f} seconds")
    print(f"Min Latency:    {result.min_latency_seconds:.1f} seconds")
    print(f"Max Latency:    {result.max_latency_seconds:.1f} seconds")
    print(f"Max Queue:      {result.queue_depth_max}")
    print("-" * 60)

    if result.errors:
        print(f"Errors ({len(result.errors)}):")
        for err in result.errors[:5]:
            print(f"  - {err}")
        if len(result.errors) > 5:
            print(f"  ... and {len(result.errors) - 5} more")

    print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(description="SAFE Corpus Stress Test")
    parser.add_argument("--mode", choices=["burst", "sustained", "concurrency"],
                       default="burst", help="Test mode")
    parser.add_argument("--docs", type=int, default=10,
                       help="Number of documents (burst/concurrency)")
    parser.add_argument("--duration", type=int, default=300,
                       help="Test duration in seconds (sustained)")
    parser.add_argument("--rate", type=float, default=2.0,
                       help="Docs per minute (sustained)")
    parser.add_argument("--workers", type=int, default=4,
                       help="Number of parallel workers (concurrency)")
    parser.add_argument("--output", type=str,
                       help="Output JSON file for results")

    args = parser.parse_args()

    logger.info(f"Starting stress test: mode={args.mode}")

    try:
        if args.mode == "burst":
            result = run_burst_test(num_docs=args.docs)
        elif args.mode == "sustained":
            result = run_sustained_test(
                duration_seconds=args.duration,
                docs_per_minute=args.rate
            )
        elif args.mode == "concurrency":
            result = run_concurrency_test(
                num_workers=args.workers,
                docs_per_worker=args.docs // args.workers
            )

        print_results(result)

        # Save results to file
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result.to_dict(), f, indent=2)
            logger.info(f"Results saved to {args.output}")

        # Exit code based on success rate
        success_rate = result.docs_completed / max(result.docs_submitted, 1)
        sys.exit(0 if success_rate >= 0.9 else 1)

    except Exception as e:
        logger.error(f"Stress test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
