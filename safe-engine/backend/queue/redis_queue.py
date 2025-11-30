"""
SAFE Intelligence Engine - Redis Job Queue

Simple job queue for coordinating pipeline workers.

Queue Names:
- safe:extract - Document extraction jobs
- safe:unitise - Text unitisation jobs
- safe:signals - Signal extraction jobs
- safe:silos - Silo classification jobs
- safe:ttps - TTP mapping jobs
- safe:patterns - Pattern detection jobs
"""
import os
import json
import logging
from typing import Optional, Any, Dict, List
from datetime import datetime
import uuid

import redis

logger = logging.getLogger(__name__)

# Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Queue names
QUEUE_EXTRACT = "safe:extract"
QUEUE_UNITISE = "safe:unitise"
QUEUE_SIGNALS = "safe:signals"
QUEUE_SILOS = "safe:silos"
QUEUE_TTPS = "safe:ttps"
QUEUE_PATTERNS = "safe:patterns"

# Processing queues (for in-progress jobs)
PROCESSING_PREFIX = "safe:processing:"

# Dead letter queue
QUEUE_DEAD_LETTER = "safe:dead_letter"


class Job:
    """Represents a job in the queue."""

    def __init__(
        self,
        job_type: str,
        payload: Dict[str, Any],
        job_id: Optional[str] = None,
        created_at: Optional[str] = None,
    ):
        self.job_id = job_id or str(uuid.uuid4())
        self.job_type = job_type
        self.payload = payload
        self.created_at = created_at or datetime.utcnow().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "job_id": self.job_id,
            "job_type": self.job_type,
            "payload": self.payload,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Job":
        return cls(
            job_id=data["job_id"],
            job_type=data["job_type"],
            payload=data["payload"],
            created_at=data.get("created_at"),
        )

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_json(cls, json_str: str) -> "Job":
        return cls.from_dict(json.loads(json_str))


class JobQueue:
    """Redis-based job queue for SAFE pipeline workers."""

    def __init__(self, redis_url: str = REDIS_URL):
        """Initialize Redis connection."""
        self.redis = redis.from_url(redis_url, decode_responses=True)
        self.redis_url = redis_url

    # =========================================================================
    # ENQUEUE OPERATIONS
    # =========================================================================

    def enqueue(self, queue_name: str, job: Job) -> str:
        """
        Add a job to a queue.

        Args:
            queue_name: Name of the queue
            job: Job to enqueue

        Returns:
            Job ID
        """
        self.redis.lpush(queue_name, job.to_json())
        logger.info(f"Enqueued job {job.job_id} to {queue_name}")
        return job.job_id

    def enqueue_extract(self, doc_id: int, run_id: int) -> str:
        """Enqueue a document extraction job."""
        job = Job(
            job_type="extract",
            payload={"doc_id": doc_id, "run_id": run_id},
        )
        return self.enqueue(QUEUE_EXTRACT, job)

    def enqueue_unitise(self, doc_id: int, run_id: int) -> str:
        """Enqueue a unitisation job."""
        job = Job(
            job_type="unitise",
            payload={"doc_id": doc_id, "run_id": run_id},
        )
        return self.enqueue(QUEUE_UNITISE, job)

    def enqueue_signals(self, doc_id: int, run_id: int) -> str:
        """Enqueue a signal extraction job."""
        job = Job(
            job_type="signals",
            payload={"doc_id": doc_id, "run_id": run_id},
        )
        return self.enqueue(QUEUE_SIGNALS, job)

    def enqueue_silos(self, doc_id: int, run_id: int) -> str:
        """Enqueue a silo classification job."""
        job = Job(
            job_type="silos",
            payload={"doc_id": doc_id, "run_id": run_id},
        )
        return self.enqueue(QUEUE_SILOS, job)

    def enqueue_ttps(self, doc_id: int, run_id: int) -> str:
        """Enqueue a TTP mapping job."""
        job = Job(
            job_type="ttps",
            payload={"doc_id": doc_id, "run_id": run_id},
        )
        return self.enqueue(QUEUE_TTPS, job)

    def enqueue_patterns(self, doc_id: int, run_id: int) -> str:
        """Enqueue a pattern detection job."""
        job = Job(
            job_type="patterns",
            payload={"doc_id": doc_id, "run_id": run_id},
        )
        return self.enqueue(QUEUE_PATTERNS, job)

    # =========================================================================
    # DEQUEUE OPERATIONS
    # =========================================================================

    def dequeue(self, queue_name: str, timeout: int = 0) -> Optional[Job]:
        """
        Remove and return a job from a queue.

        Args:
            queue_name: Name of the queue
            timeout: Blocking timeout in seconds (0 = non-blocking)

        Returns:
            Job or None if queue is empty
        """
        if timeout > 0:
            # Blocking pop
            result = self.redis.brpop(queue_name, timeout=timeout)
            if result:
                _, job_json = result
                job = Job.from_json(job_json)
                # Move to processing queue
                self.redis.hset(
                    PROCESSING_PREFIX + queue_name,
                    job.job_id,
                    job_json,
                )
                return job
        else:
            # Non-blocking pop
            job_json = self.redis.rpop(queue_name)
            if job_json:
                job = Job.from_json(job_json)
                self.redis.hset(
                    PROCESSING_PREFIX + queue_name,
                    job.job_id,
                    job_json,
                )
                return job

        return None

    def dequeue_extract(self, timeout: int = 0) -> Optional[Job]:
        """Dequeue an extraction job."""
        return self.dequeue(QUEUE_EXTRACT, timeout)

    def dequeue_unitise(self, timeout: int = 0) -> Optional[Job]:
        """Dequeue a unitisation job."""
        return self.dequeue(QUEUE_UNITISE, timeout)

    def dequeue_signals(self, timeout: int = 0) -> Optional[Job]:
        """Dequeue a signal extraction job."""
        return self.dequeue(QUEUE_SIGNALS, timeout)

    def dequeue_silos(self, timeout: int = 0) -> Optional[Job]:
        """Dequeue a silo classification job."""
        return self.dequeue(QUEUE_SILOS, timeout)

    def dequeue_ttps(self, timeout: int = 0) -> Optional[Job]:
        """Dequeue a TTP mapping job."""
        return self.dequeue(QUEUE_TTPS, timeout)

    def dequeue_patterns(self, timeout: int = 0) -> Optional[Job]:
        """Dequeue a pattern detection job."""
        return self.dequeue(QUEUE_PATTERNS, timeout)

    # =========================================================================
    # JOB COMPLETION
    # =========================================================================

    def complete(self, queue_name: str, job_id: str) -> None:
        """
        Mark a job as completed (remove from processing queue).

        Args:
            queue_name: Original queue name
            job_id: Job ID to complete
        """
        self.redis.hdel(PROCESSING_PREFIX + queue_name, job_id)
        logger.info(f"Completed job {job_id} from {queue_name}")

    def fail(self, queue_name: str, job: Job, error: str) -> None:
        """
        Mark a job as failed (move to dead letter queue).

        Args:
            queue_name: Original queue name
            job: Failed job
            error: Error message
        """
        self.redis.hdel(PROCESSING_PREFIX + queue_name, job.job_id)

        # Add error info and move to dead letter
        failed_job = {
            **job.to_dict(),
            "failed_at": datetime.utcnow().isoformat(),
            "error": error,
            "original_queue": queue_name,
        }
        self.redis.lpush(QUEUE_DEAD_LETTER, json.dumps(failed_job))
        logger.error(f"Job {job.job_id} failed: {error}")

    def retry(self, queue_name: str, job: Job, delay_seconds: int = 0) -> None:
        """
        Retry a failed job.

        Args:
            queue_name: Queue to retry on
            job: Job to retry
            delay_seconds: Delay before retry (not implemented yet)
        """
        self.redis.hdel(PROCESSING_PREFIX + queue_name, job.job_id)
        # Re-enqueue (could add delay with sorted sets later)
        self.enqueue(queue_name, job)
        logger.info(f"Retrying job {job.job_id}")

    # =========================================================================
    # MONITORING
    # =========================================================================

    def queue_length(self, queue_name: str) -> int:
        """Get the number of jobs waiting in a queue."""
        return self.redis.llen(queue_name)

    def processing_count(self, queue_name: str) -> int:
        """Get the number of jobs currently being processed."""
        return self.redis.hlen(PROCESSING_PREFIX + queue_name)

    def dead_letter_count(self) -> int:
        """Get the number of failed jobs in dead letter queue."""
        return self.redis.llen(QUEUE_DEAD_LETTER)

    def get_stats(self) -> Dict[str, Any]:
        """Get queue statistics."""
        queues = [
            QUEUE_EXTRACT,
            QUEUE_UNITISE,
            QUEUE_SIGNALS,
            QUEUE_SILOS,
            QUEUE_TTPS,
            QUEUE_PATTERNS,
        ]

        stats = {
            "queues": {},
            "dead_letter": self.dead_letter_count(),
        }

        for queue in queues:
            stats["queues"][queue] = {
                "pending": self.queue_length(queue),
                "processing": self.processing_count(queue),
            }

        return stats

    def health_check(self) -> Dict[str, Any]:
        """Check queue health."""
        try:
            self.redis.ping()
            return {
                "status": "healthy",
                "stats": self.get_stats(),
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
            }

    # =========================================================================
    # ADMIN OPERATIONS
    # =========================================================================

    def clear_queue(self, queue_name: str) -> int:
        """Clear all jobs from a queue. Returns count of removed jobs."""
        count = self.redis.llen(queue_name)
        self.redis.delete(queue_name)
        self.redis.delete(PROCESSING_PREFIX + queue_name)
        logger.warning(f"Cleared {count} jobs from {queue_name}")
        return count

    def get_dead_letter_jobs(self, limit: int = 100) -> List[Dict]:
        """Get jobs from the dead letter queue."""
        jobs_json = self.redis.lrange(QUEUE_DEAD_LETTER, 0, limit - 1)
        return [json.loads(j) for j in jobs_json]

    def requeue_dead_letter(self, job_id: str) -> bool:
        """Move a job from dead letter back to its original queue."""
        jobs = self.get_dead_letter_jobs(1000)
        for i, job_data in enumerate(jobs):
            if job_data.get("job_id") == job_id:
                # Remove from dead letter
                self.redis.lrem(QUEUE_DEAD_LETTER, 1, json.dumps(job_data))
                # Re-enqueue to original queue
                original_queue = job_data.get("original_queue")
                if original_queue:
                    job = Job(
                        job_id=job_data["job_id"],
                        job_type=job_data["job_type"],
                        payload=job_data["payload"],
                    )
                    self.enqueue(original_queue, job)
                    return True
        return False


# Singleton instance
_job_queue: Optional[JobQueue] = None


def get_job_queue() -> JobQueue:
    """Get or create the job queue singleton."""
    global _job_queue
    if _job_queue is None:
        _job_queue = JobQueue()
    return _job_queue
