"""
SAFE Intelligence Engine - MinIO Storage Client

Evidence vault wrapper for storing and retrieving documents, extractions,
and other artifacts with proper path conventions.

Bucket Structure:
- safe-evidence: Original uploaded documents
- safe-extractions: Extracted text and chunks
- safe-exports: Generated reports and exports
"""
import os
import io
import logging
from typing import Optional, BinaryIO
from datetime import timedelta

from minio import Minio
from minio.error import S3Error

logger = logging.getLogger(__name__)

# Configuration from environment
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")
MINIO_SECURE = os.getenv("MINIO_SECURE", "false").lower() == "true"

# Bucket names
BUCKET_EVIDENCE = "safe-evidence"
BUCKET_EXTRACTIONS = "safe-extractions"
BUCKET_EXPORTS = "safe-exports"


class StorageClient:
    """MinIO storage client for SAFE evidence vault."""

    def __init__(
        self,
        endpoint: str = MINIO_ENDPOINT,
        access_key: str = MINIO_ACCESS_KEY,
        secret_key: str = MINIO_SECRET_KEY,
        secure: bool = MINIO_SECURE,
    ):
        """Initialize MinIO client."""
        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )
        self._ensure_buckets()

    def _ensure_buckets(self) -> None:
        """Ensure required buckets exist."""
        for bucket in [BUCKET_EVIDENCE, BUCKET_EXTRACTIONS, BUCKET_EXPORTS]:
            if not self.client.bucket_exists(bucket):
                self.client.make_bucket(bucket)
                logger.info(f"Created bucket: {bucket}")

    # =========================================================================
    # DOCUMENT STORAGE (Evidence Vault)
    # =========================================================================

    def store_document(
        self,
        doc_id: int,
        file_data: bytes,
        filename: str,
        content_type: str = "application/octet-stream",
    ) -> str:
        """
        Store an original document in the evidence vault.

        Args:
            doc_id: Document ID
            file_data: Raw file bytes
            filename: Original filename
            content_type: MIME type

        Returns:
            Storage path (e.g., "DOC-123/original/document.pdf")
        """
        object_name = f"DOC-{doc_id}/original/{filename}"

        self.client.put_object(
            BUCKET_EVIDENCE,
            object_name,
            io.BytesIO(file_data),
            length=len(file_data),
            content_type=content_type,
        )

        storage_path = f"minio://{BUCKET_EVIDENCE}/{object_name}"
        logger.info(f"Stored document: {storage_path}")
        return storage_path

    def get_document(self, doc_id: int, filename: str) -> bytes:
        """
        Retrieve an original document from the evidence vault.

        Args:
            doc_id: Document ID
            filename: Original filename

        Returns:
            Raw file bytes
        """
        object_name = f"DOC-{doc_id}/original/{filename}"

        response = self.client.get_object(BUCKET_EVIDENCE, object_name)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def get_document_by_path(self, storage_path: str) -> bytes:
        """
        Retrieve a document by its full storage path.

        Args:
            storage_path: Full MinIO path (e.g., "minio://safe-evidence/DOC-123/original/doc.pdf")

        Returns:
            Raw file bytes
        """
        # Parse path: minio://bucket/object_name
        path = storage_path.replace("minio://", "")
        bucket, object_name = path.split("/", 1)

        response = self.client.get_object(bucket, object_name)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    # =========================================================================
    # EXTRACTION STORAGE
    # =========================================================================

    def store_extracted_text(
        self,
        doc_id: int,
        text: str,
        filename: str = "extracted_text.txt",
    ) -> str:
        """
        Store extracted text from a document.

        Args:
            doc_id: Document ID
            text: Extracted text content
            filename: Output filename

        Returns:
            Storage path
        """
        object_name = f"DOC-{doc_id}/extractions/{filename}"
        text_bytes = text.encode("utf-8")

        self.client.put_object(
            BUCKET_EXTRACTIONS,
            object_name,
            io.BytesIO(text_bytes),
            length=len(text_bytes),
            content_type="text/plain; charset=utf-8",
        )

        storage_path = f"minio://{BUCKET_EXTRACTIONS}/{object_name}"
        logger.info(f"Stored extraction: {storage_path}")
        return storage_path

    def get_extracted_text(self, doc_id: int, filename: str = "extracted_text.txt") -> str:
        """
        Retrieve extracted text for a document.

        Args:
            doc_id: Document ID
            filename: Extraction filename

        Returns:
            Extracted text content
        """
        object_name = f"DOC-{doc_id}/extractions/{filename}"

        response = self.client.get_object(BUCKET_EXTRACTIONS, object_name)
        try:
            return response.read().decode("utf-8")
        finally:
            response.close()
            response.release_conn()

    def store_chunk(
        self,
        doc_id: int,
        chunk_id: int,
        text: str,
    ) -> str:
        """
        Store a document chunk.

        Args:
            doc_id: Document ID
            chunk_id: Chunk ID
            text: Chunk text content

        Returns:
            Storage path (text_pointer)
        """
        object_name = f"DOC-{doc_id}/chunks/chunk_{chunk_id}.txt"
        text_bytes = text.encode("utf-8")

        self.client.put_object(
            BUCKET_EXTRACTIONS,
            object_name,
            io.BytesIO(text_bytes),
            length=len(text_bytes),
            content_type="text/plain; charset=utf-8",
        )

        storage_path = f"minio://{BUCKET_EXTRACTIONS}/{object_name}"
        return storage_path

    def get_chunk(self, text_pointer: str) -> str:
        """
        Retrieve chunk text by its pointer.

        Args:
            text_pointer: Storage path to chunk

        Returns:
            Chunk text content
        """
        path = text_pointer.replace("minio://", "")
        bucket, object_name = path.split("/", 1)

        response = self.client.get_object(bucket, object_name)
        try:
            return response.read().decode("utf-8")
        finally:
            response.close()
            response.release_conn()

    # =========================================================================
    # EXPORT STORAGE
    # =========================================================================

    def store_export(
        self,
        output_id: int,
        content: bytes,
        filename: str,
        content_type: str = "application/json",
    ) -> str:
        """
        Store an exported report or data file.

        Args:
            output_id: Intelligence output ID
            content: Export content bytes
            filename: Output filename
            content_type: MIME type

        Returns:
            Storage path
        """
        object_name = f"OUTPUT-{output_id}/{filename}"

        self.client.put_object(
            BUCKET_EXPORTS,
            object_name,
            io.BytesIO(content),
            length=len(content),
            content_type=content_type,
        )

        storage_path = f"minio://{BUCKET_EXPORTS}/{object_name}"
        logger.info(f"Stored export: {storage_path}")
        return storage_path

    # =========================================================================
    # UTILITIES
    # =========================================================================

    def object_exists(self, bucket: str, object_name: str) -> bool:
        """Check if an object exists."""
        try:
            self.client.stat_object(bucket, object_name)
            return True
        except S3Error:
            return False

    def delete_document(self, doc_id: int) -> None:
        """
        Delete all files associated with a document.

        Args:
            doc_id: Document ID to delete
        """
        prefix = f"DOC-{doc_id}/"

        # Delete from evidence bucket
        for obj in self.client.list_objects(BUCKET_EVIDENCE, prefix=prefix, recursive=True):
            self.client.remove_object(BUCKET_EVIDENCE, obj.object_name)

        # Delete from extractions bucket
        for obj in self.client.list_objects(BUCKET_EXTRACTIONS, prefix=prefix, recursive=True):
            self.client.remove_object(BUCKET_EXTRACTIONS, obj.object_name)

        logger.info(f"Deleted all files for DOC-{doc_id}")

    def get_presigned_url(
        self,
        bucket: str,
        object_name: str,
        expires: timedelta = timedelta(hours=1),
    ) -> str:
        """
        Get a presigned URL for temporary access.

        Args:
            bucket: Bucket name
            object_name: Object path
            expires: URL expiration time

        Returns:
            Presigned URL
        """
        return self.client.presigned_get_object(bucket, object_name, expires=expires)

    def health_check(self) -> dict:
        """Check storage health."""
        try:
            buckets = [b.name for b in self.client.list_buckets()]
            return {
                "status": "healthy",
                "buckets": buckets,
                "endpoint": MINIO_ENDPOINT,
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
            }


# Singleton instance
_storage_client: Optional[StorageClient] = None


def get_storage_client() -> StorageClient:
    """Get or create the storage client singleton."""
    global _storage_client
    if _storage_client is None:
        _storage_client = StorageClient()
    return _storage_client
