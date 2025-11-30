"""
Phase 0: Infrastructure Stress Tests

Tests that verify the core infrastructure is working:
- PostgreSQL connection and tables
- MinIO object storage
- Redis job queue
- Full ingest flow simulation

Run with: pytest tests/test_phase0_infra.py -v
"""
import os
import pytest
from hashlib import sha256

# Set test environment before imports
os.environ.setdefault("DATABASE_URL", "postgresql://safe:safe@localhost:5432/safe")
os.environ.setdefault("MINIO_ENDPOINT", "localhost:9000")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

import psycopg2


class TestPostgresConnection:
    """Tests for PostgreSQL database connectivity and schema."""

    @pytest.fixture
    def db_connection(self):
        """Create a database connection."""
        conn = psycopg2.connect(os.environ["DATABASE_URL"])
        yield conn
        conn.close()

    def test_can_connect(self, db_connection):
        """Can connect to PostgreSQL."""
        cursor = db_connection.cursor()
        cursor.execute("SELECT 1")
        assert cursor.fetchone()[0] == 1

    def test_base_tables_exist(self, db_connection):
        """Base schema tables exist (from schema_v2_fixed.sql)."""
        cursor = db_connection.cursor()

        base_tables = [
            "tenants",
            "signals",
            "signal_provenance",
            "silo_classifications",
            "patterns",
            "ttps",
            "audit_log",
        ]

        for table in base_tables:
            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables
                    WHERE table_schema = 'public' AND table_name = %s
                )
                """,
                (table,),
            )
            exists = cursor.fetchone()[0]
            assert exists, f"Base table '{table}' does not exist"

    def test_migration_tables_exist(self, db_connection):
        """Migration tables exist (from alembic migration)."""
        cursor = db_connection.cursor()

        migration_tables = [
            "data_agreements",
            "documents",
            "custody_chain",
            "processing_runs",
            "text_extractions",
            "chunks",
            "event_units",
            "signal_lineage",
            "signal_ttp_map",
            "ttp_provenance",
            "intelligence_outputs",
            "output_signals",
            "drift_reports",
            "risk_scores",
        ]

        for table in migration_tables:
            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables
                    WHERE table_schema = 'public' AND table_name = %s
                )
                """,
                (table,),
            )
            exists = cursor.fetchone()[0]
            assert exists, f"Migration table '{table}' does not exist - run 'alembic upgrade head'"

    def test_hash_columns_exist(self, db_connection):
        """Hash columns were added by migration."""
        cursor = db_connection.cursor()

        hash_columns = [
            ("documents", "ingest_hash"),
            ("text_extractions", "extracted_hash"),
            ("event_units", "unit_hash"),
            ("signals", "signal_hash"),
            ("silo_classifications", "hash"),
            ("patterns", "pattern_hash"),
            ("signal_ttp_map", "hash"),
            ("ttp_provenance", "hash"),
            ("risk_scores", "hash"),
        ]

        for table, column in hash_columns:
            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = %s AND column_name = %s
                )
                """,
                (table, column),
            )
            exists = cursor.fetchone()[0]
            assert exists, f"Hash column '{table}.{column}' does not exist"


class TestMinIOStorage:
    """Tests for MinIO object storage."""

    @pytest.fixture
    def storage_client(self):
        """Create storage client."""
        from backend.storage import get_storage_client
        return get_storage_client()

    def test_can_connect(self, storage_client):
        """Can connect to MinIO."""
        health = storage_client.health_check()
        assert health["status"] == "healthy", f"MinIO unhealthy: {health.get('error')}"

    def test_buckets_exist(self, storage_client):
        """Required buckets exist."""
        health = storage_client.health_check()
        buckets = health.get("buckets", [])

        required = ["safe-evidence", "safe-extractions", "safe-exports"]
        for bucket in required:
            assert bucket in buckets, f"Bucket '{bucket}' does not exist"

    def test_can_upload_and_retrieve(self, storage_client):
        """Can upload and retrieve files."""
        test_data = b"Test document content for stress test"
        test_doc_id = 999999  # Use high ID to avoid conflicts

        # Upload
        path = storage_client.store_document(
            doc_id=test_doc_id,
            file_data=test_data,
            filename="stress_test.pdf",
            content_type="application/pdf",
        )
        assert path.startswith("minio://")

        # Retrieve
        retrieved = storage_client.get_document(test_doc_id, "stress_test.pdf")
        assert retrieved == test_data

        # Cleanup
        storage_client.delete_document(test_doc_id)

    def test_extraction_storage(self, storage_client):
        """Can store and retrieve extracted text."""
        test_doc_id = 999998
        test_text = "This is extracted text from a document."

        # Store
        path = storage_client.store_extracted_text(test_doc_id, test_text)
        assert "extractions" in path

        # Retrieve
        retrieved = storage_client.get_extracted_text(test_doc_id)
        assert retrieved == test_text

        # Cleanup
        storage_client.delete_document(test_doc_id)


class TestRedisQueue:
    """Tests for Redis job queue."""

    @pytest.fixture
    def job_queue(self):
        """Create job queue."""
        from backend.queue import get_job_queue
        return get_job_queue()

    def test_can_connect(self, job_queue):
        """Can connect to Redis."""
        health = job_queue.health_check()
        assert health["status"] == "healthy", f"Redis unhealthy: {health.get('error')}"

    def test_enqueue_dequeue(self, job_queue):
        """Can enqueue and dequeue jobs."""
        from backend.queue import Job

        # Create and enqueue
        job = Job(job_type="test", payload={"test_key": "test_value"})
        job_queue.enqueue("safe:test", job)

        # Dequeue
        retrieved = job_queue.dequeue("safe:test")
        assert retrieved is not None
        assert retrieved.job_type == "test"
        assert retrieved.payload["test_key"] == "test_value"

        # Complete
        job_queue.complete("safe:test", retrieved.job_id)

        # Cleanup
        job_queue.clear_queue("safe:test")

    def test_extract_queue(self, job_queue):
        """Can use extraction queue."""
        job_id = job_queue.enqueue_extract(doc_id=12345, run_id=1)
        assert job_id is not None

        job = job_queue.dequeue_extract()
        assert job is not None
        assert job.payload["doc_id"] == 12345
        assert job.payload["run_id"] == 1

        job_queue.complete("safe:extract", job.job_id)

    def test_queue_stats(self, job_queue):
        """Can get queue statistics."""
        stats = job_queue.get_stats()
        assert "queues" in stats
        assert "dead_letter" in stats


class TestFullIngestFlow:
    """End-to-end test simulating document ingestion."""

    @pytest.fixture
    def db_connection(self):
        conn = psycopg2.connect(os.environ["DATABASE_URL"])
        yield conn
        conn.rollback()  # Don't commit test data
        conn.close()

    @pytest.fixture
    def storage_client(self):
        from backend.storage import get_storage_client
        return get_storage_client()

    @pytest.fixture
    def job_queue(self):
        from backend.queue import get_job_queue
        return get_job_queue()

    def test_full_ingest_simulation(self, db_connection, storage_client, job_queue):
        """
        Simulate full ingest flow:
        1. Hash file
        2. Store in MinIO
        3. Insert documents row
        4. Insert custody_chain event
        5. Create processing_runs row
        6. Enqueue extraction job
        """
        cursor = db_connection.cursor()

        # Test file
        test_content = b"This is a test PDF content for stress testing."
        ingest_hash = sha256(test_content).hexdigest()

        # 1. Store in MinIO
        test_doc_id = 888888
        storage_path = storage_client.store_document(
            doc_id=test_doc_id,
            file_data=test_content,
            filename="stress_test.pdf",
        )

        # 2. Insert documents row
        cursor.execute(
            """
            INSERT INTO documents (doc_id, intel_type, hash, ingest_hash, storage_path)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING doc_id
            """,
            (test_doc_id, "research", ingest_hash, ingest_hash, storage_path),
        )
        doc_id = cursor.fetchone()[0]
        assert doc_id == test_doc_id

        # 3. Insert custody_chain event
        cursor.execute(
            """
            INSERT INTO custody_chain (doc_id, event_type, event_details)
            VALUES (%s, 'INGEST', %s)
            RETURNING custody_id
            """,
            (doc_id, f"Stress test ingest, hash={ingest_hash[:16]}..."),
        )
        custody_id = cursor.fetchone()[0]
        assert custody_id > 0

        # 4. Create processing_runs row
        cursor.execute(
            """
            INSERT INTO processing_runs (doc_id, phase, tool_name)
            VALUES (%s, 'EXTRACT', 'stress_test')
            RETURNING run_id
            """,
            (doc_id,),
        )
        run_id = cursor.fetchone()[0]
        assert run_id > 0

        # 5. Enqueue extraction job
        job_id = job_queue.enqueue_extract(doc_id=doc_id, run_id=run_id)
        assert job_id is not None

        # Verify job was queued
        stats = job_queue.get_stats()
        assert stats["queues"]["safe:extract"]["pending"] >= 1

        # Cleanup: dequeue the job we just added
        job = job_queue.dequeue_extract()
        if job:
            job_queue.complete("safe:extract", job.job_id)

        # Cleanup MinIO
        storage_client.delete_document(test_doc_id)

        # Note: DB cleanup happens via rollback in fixture

    def test_ingest_hash_matches_file(self, storage_client):
        """ingest_hash should match SHA256 of uploaded file."""
        test_content = b"Specific content for hash verification"
        expected_hash = sha256(test_content).hexdigest()

        test_doc_id = 777777
        storage_client.store_document(
            doc_id=test_doc_id,
            file_data=test_content,
            filename="hash_test.pdf",
        )

        # Retrieve and verify
        retrieved = storage_client.get_document(test_doc_id, "hash_test.pdf")
        actual_hash = sha256(retrieved).hexdigest()

        assert actual_hash == expected_hash

        # Cleanup
        storage_client.delete_document(test_doc_id)


class TestHashUtility:
    """Tests for hashing utility functions."""

    def test_hash_bytes(self):
        """hash_bytes produces consistent SHA256."""
        from backend.utils import hash_bytes

        data = b"Test data"
        hash1 = hash_bytes(data)
        hash2 = hash_bytes(data)

        assert hash1 == hash2
        assert len(hash1) == 64  # SHA256 hex length

    def test_hash_text(self):
        """hash_text produces consistent SHA256."""
        from backend.utils import hash_text

        text = "Test text"
        hash1 = hash_text(text)
        hash2 = hash_text(text)

        assert hash1 == hash2
        assert len(hash1) == 64

    def test_hash_payload(self):
        """hash_payload produces consistent SHA256 for dicts."""
        from backend.utils import hash_payload

        payload = {"key": "value", "nested": {"a": 1, "b": 2}}
        hash1 = hash_payload(payload)
        hash2 = hash_payload(payload)

        assert hash1 == hash2
        assert len(hash1) == 64

    def test_hash_payload_order_independent(self):
        """hash_payload is key-order independent."""
        from backend.utils import hash_payload

        payload1 = {"a": 1, "b": 2}
        payload2 = {"b": 2, "a": 1}

        assert hash_payload(payload1) == hash_payload(payload2)

    def test_different_content_different_hash(self):
        """Different content produces different hashes."""
        from backend.utils import hash_text

        hash1 = hash_text("Content A")
        hash2 = hash_text("Content B")

        assert hash1 != hash2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
