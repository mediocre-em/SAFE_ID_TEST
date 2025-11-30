"""
SAFE Intelligence Engine - Document Ingest API

Handles document upload, hashing, storage, and custody chain initialization.

POST /ingest/document - Upload a document
GET /ingest/documents/{doc_id} - Get document metadata
GET /ingest/documents/{doc_id}/custody - Get custody chain
"""
import os
import logging
from datetime import datetime
from typing import Optional
from hashlib import sha256

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends, Query
from pydantic import BaseModel

from ..storage import get_storage_client
from ..queue import get_job_queue
from ..utils import hash_bytes
from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ingest", tags=["ingest"])


# =============================================================================
# PYDANTIC MODELS
# =============================================================================

class DocumentResponse(BaseModel):
    doc_id: int
    external_ref: Optional[str]
    intel_type: str
    doc_type: Optional[str]
    storage_path: str
    ingest_hash: str
    quality: Optional[str]
    received_at: str
    is_duplicate: bool = False
    queued_job: Optional[str] = None


class CustodyEvent(BaseModel):
    custody_id: int
    event_type: str
    event_details: Optional[str]
    created_at: str
    related_run_id: Optional[int]


class CustodyChainResponse(BaseModel):
    doc_id: int
    events: list[CustodyEvent]


class DocumentMetadata(BaseModel):
    doc_id: int
    external_ref: Optional[str]
    intel_type: str
    doc_type: Optional[str]
    jurisdiction: Optional[str]
    quality: Optional[str]
    ingest_hash: str
    storage_path: str
    received_at: str
    extraction_status: Optional[str] = None
    signal_count: int = 0


# =============================================================================
# INGEST ENDPOINTS
# =============================================================================

@router.post("/document", response_model=DocumentResponse)
async def ingest_document(
    file: UploadFile = File(...),
    intel_type: str = Form(..., description="Type: research, social, threat, technology"),
    doc_type: Optional[str] = Form(None, description="Document type: coronial_report, court_judgement, etc"),
    external_ref: Optional[str] = Form(None, description="External reference ID"),
    source_org: Optional[str] = Form(None, description="Source organization"),
    jurisdiction: Optional[str] = Form(None, description="Jurisdiction (e.g., NSW, VIC)"),
    data_agreement_id: Optional[int] = Form(None, description="Data agreement ID"),
):
    """
    Ingest a document into the SAFE evidence vault.

    This endpoint:
    1. Hashes the raw file
    2. Checks for duplicates
    3. Stores the file in MinIO
    4. Creates database records (documents, custody_chain, processing_runs)
    5. Enqueues an extraction job

    Returns immediately - extraction happens asynchronously.
    """
    # Validate intel_type
    valid_intel_types = ["research", "social", "threat", "technology", "unknown"]
    if intel_type not in valid_intel_types:
        raise HTTPException(
            status_code=400,
            detail=f"intel_type must be one of: {valid_intel_types}"
        )

    try:
        # Read file content
        file_content = await file.read()
        if len(file_content) == 0:
            raise HTTPException(status_code=400, detail="Empty file")

        # Hash the raw file
        ingest_hash = hash_bytes(file_content)

        # Check for duplicates
        with get_cursor() as cursor:
            cursor.execute(
                "SELECT doc_id FROM documents WHERE ingest_hash = %s",
                (ingest_hash,)
            )
            existing = cursor.fetchone()

            if existing:
                # Return existing document info
                cursor.execute(
                    """
                    SELECT doc_id, external_ref, intel_type, doc_type, storage_path,
                           ingest_hash, quality, received_at
                    FROM documents WHERE doc_id = %s
                    """,
                    (existing['doc_id'],)
                )
                doc = cursor.fetchone()
                return DocumentResponse(
                    doc_id=doc['doc_id'],
                    external_ref=doc['external_ref'],
                    intel_type=doc['intel_type'],
                    doc_type=doc['doc_type'],
                    storage_path=doc['storage_path'],
                    ingest_hash=doc['ingest_hash'],
                    quality=doc['quality'],
                    received_at=doc['received_at'].isoformat() + 'Z',
                    is_duplicate=True,
                    queued_job=None,
                )

        # Not a duplicate - proceed with ingest
        storage_client = get_storage_client()
        job_queue = get_job_queue()

        with get_cursor() as cursor:
            # Insert document record (get doc_id first)
            cursor.execute(
                """
                INSERT INTO documents (
                    external_ref, data_agreement_id, source_org, intel_type,
                    doc_type, jurisdiction, hash, ingest_hash, storage_path
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'pending')
                RETURNING doc_id
                """,
                (
                    external_ref,
                    data_agreement_id,
                    source_org,
                    intel_type,
                    doc_type,
                    jurisdiction,
                    ingest_hash,  # Use same hash for now
                    ingest_hash,
                )
            )
            doc_id = cursor.fetchone()['doc_id']

            # Store file in MinIO
            storage_path = storage_client.store_document(
                doc_id=doc_id,
                file_data=file_content,
                filename=file.filename or f"document_{doc_id}",
                content_type=file.content_type or "application/octet-stream",
            )

            # Update storage path
            cursor.execute(
                "UPDATE documents SET storage_path = %s WHERE doc_id = %s",
                (storage_path, doc_id)
            )

            # Create custody chain event
            cursor.execute(
                """
                INSERT INTO custody_chain (doc_id, event_type, event_details)
                VALUES (%s, 'INGEST', %s)
                """,
                (doc_id, f"File uploaded: {file.filename}, size={len(file_content)}, hash={ingest_hash[:16]}...")
            )

            # Create processing run for extraction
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
            job_id = job_queue.enqueue_extract(doc_id=doc_id, run_id=run_id)

            logger.info(f"Ingested document {doc_id}, queued extraction job {job_id}")

            return DocumentResponse(
                doc_id=doc_id,
                external_ref=external_ref,
                intel_type=intel_type,
                doc_type=doc_type,
                storage_path=storage_path,
                ingest_hash=ingest_hash,
                quality=None,
                received_at=datetime.utcnow().isoformat() + 'Z',
                is_duplicate=False,
                queued_job=job_id,
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ingest failed: {e}")
        raise HTTPException(status_code=500, detail=f"Ingest failed: {str(e)}")


@router.get("/documents/{doc_id}", response_model=DocumentMetadata)
async def get_document(doc_id: int):
    """Get document metadata by ID."""
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT doc_id, external_ref, intel_type, doc_type, jurisdiction,
                   quality, ingest_hash, storage_path, received_at
            FROM documents WHERE doc_id = %s
            """,
            (doc_id,)
        )
        doc = cursor.fetchone()

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        # Get extraction status
        cursor.execute(
            """
            SELECT success, error_message
            FROM processing_runs
            WHERE doc_id = %s AND phase = 'EXTRACT'
            ORDER BY started_at DESC LIMIT 1
            """,
            (doc_id,)
        )
        extraction = cursor.fetchone()

        extraction_status = None
        if extraction:
            if extraction['success'] is None:
                extraction_status = "pending"
            elif extraction['success']:
                extraction_status = "completed"
            else:
                extraction_status = "failed"

        # Get signal count
        cursor.execute(
            "SELECT COUNT(*) as count FROM signals WHERE doc_id = %s",
            (doc_id,)
        )
        signal_count = cursor.fetchone()['count']

        return DocumentMetadata(
            doc_id=doc['doc_id'],
            external_ref=doc['external_ref'],
            intel_type=doc['intel_type'],
            doc_type=doc['doc_type'],
            jurisdiction=doc['jurisdiction'],
            quality=doc['quality'],
            ingest_hash=doc['ingest_hash'],
            storage_path=doc['storage_path'],
            received_at=doc['received_at'].isoformat() + 'Z',
            extraction_status=extraction_status,
            signal_count=signal_count,
        )


@router.get("/documents/{doc_id}/custody", response_model=CustodyChainResponse)
async def get_custody_chain(doc_id: int):
    """Get custody chain for a document."""
    with get_cursor() as cursor:
        # Verify document exists
        cursor.execute("SELECT doc_id FROM documents WHERE doc_id = %s", (doc_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Document not found")

        # Get custody events
        cursor.execute(
            """
            SELECT custody_id, event_type, event_details, created_at, related_run_id
            FROM custody_chain
            WHERE doc_id = %s
            ORDER BY created_at ASC
            """,
            (doc_id,)
        )
        events = cursor.fetchall()

        return CustodyChainResponse(
            doc_id=doc_id,
            events=[
                CustodyEvent(
                    custody_id=e['custody_id'],
                    event_type=e['event_type'],
                    event_details=e['event_details'],
                    created_at=e['created_at'].isoformat() + 'Z',
                    related_run_id=e['related_run_id'],
                )
                for e in events
            ]
        )


@router.get("/documents", response_model=list[DocumentMetadata])
async def list_documents(
    intel_type: Optional[str] = Query(None),
    has_signals: Optional[bool] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
):
    """List documents with optional filters."""
    with get_cursor() as cursor:
        query = """
            SELECT d.doc_id, d.external_ref, d.intel_type, d.doc_type,
                   d.jurisdiction, d.quality, d.ingest_hash, d.storage_path,
                   d.received_at,
                   (SELECT COUNT(*) FROM signals s WHERE s.doc_id = d.doc_id) as signal_count
            FROM documents d
            WHERE 1=1
        """
        params = []

        if intel_type:
            query += " AND d.intel_type = %s"
            params.append(intel_type)

        if has_signals is True:
            query += " AND EXISTS (SELECT 1 FROM signals s WHERE s.doc_id = d.doc_id)"
        elif has_signals is False:
            query += " AND NOT EXISTS (SELECT 1 FROM signals s WHERE s.doc_id = d.doc_id)"

        query += " ORDER BY d.received_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])

        cursor.execute(query, params)
        docs = cursor.fetchall()

        return [
            DocumentMetadata(
                doc_id=d['doc_id'],
                external_ref=d['external_ref'],
                intel_type=d['intel_type'],
                doc_type=d['doc_type'],
                jurisdiction=d['jurisdiction'],
                quality=d['quality'],
                ingest_hash=d['ingest_hash'],
                storage_path=d['storage_path'],
                received_at=d['received_at'].isoformat() + 'Z',
                signal_count=d['signal_count'],
            )
            for d in docs
        ]


@router.get("/queue/stats")
async def get_queue_stats():
    """Get job queue statistics."""
    job_queue = get_job_queue()
    return job_queue.get_stats()


@router.get("/storage/health")
async def get_storage_health():
    """Get storage health status."""
    storage_client = get_storage_client()
    return storage_client.health_check()
