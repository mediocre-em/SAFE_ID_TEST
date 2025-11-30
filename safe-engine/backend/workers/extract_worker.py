"""
SAFE Intelligence Engine - Extract Worker

Worker that processes document extraction jobs:
1. Fetches document from MinIO
2. Extracts text using PDF library
3. Splits into chunks
4. Stores extracted text and chunks
5. Updates database records
6. Enqueues unitisation job

Run with: python -m backend.workers.extract_worker
"""
import os
import sys
import logging
import signal
import time
from datetime import datetime
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.storage import get_storage_client
from backend.queue import get_job_queue, Job, QUEUE_EXTRACT
from backend.utils import hash_text
from backend.database import get_cursor
from backend.utils.failure_logger import log_exception, log_pipeline_failure, ERROR_NO_CONTENT, ERROR_BAD_FORMAT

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


def extract_text_from_file(file_bytes: bytes, filename: str) -> tuple[str, float, str]:
    """
    Extract text from various file types.

    Args:
        file_bytes: Raw file content
        filename: Original filename (used to determine type)

    Returns:
        Tuple of (extracted_text, quality_score, method)
    """
    ext = filename.lower().split('.')[-1] if '.' in filename else ''

    # Plain text files
    if ext in ('txt', 'md', 'csv', 'json', 'xml', 'html', 'log'):
        return extract_text_from_text(file_bytes, ext)

    # PDF files
    if ext == 'pdf':
        return extract_text_from_pdf(file_bytes)

    # Word documents (basic support)
    if ext in ('doc', 'docx'):
        return extract_text_from_docx(file_bytes)

    # Default: try as text
    try:
        text = file_bytes.decode('utf-8')
        return text, 0.8, 'utf8_decode'
    except UnicodeDecodeError:
        # Try as PDF anyway
        return extract_text_from_pdf(file_bytes)


def extract_text_from_text(file_bytes: bytes, ext: str) -> tuple[str, float, str]:
    """Extract text from plain text files."""
    try:
        text = file_bytes.decode('utf-8')
    except UnicodeDecodeError:
        text = file_bytes.decode('latin-1')

    # For structured formats, add page markers
    if ext == 'csv':
        lines = text.split('\n')
        # Treat every 50 lines as a "page" for chunking
        pages = []
        for i in range(0, len(lines), 50):
            page_lines = lines[i:i+50]
            pages.append(f"--- Page {i//50 + 1} ---\n" + '\n'.join(page_lines))
        text = '\n\n'.join(pages)

    quality_score = 0.95 if len(text) > 100 else 0.7
    return text, quality_score, f'text_{ext}'


def extract_text_from_pdf(pdf_bytes: bytes) -> tuple[str, float, str]:
    """
    Extract text from PDF bytes.

    Returns:
        Tuple of (extracted_text, quality_score, method)
    """
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text_parts = []

        for page_num, page in enumerate(doc):
            text = page.get_text()
            if text.strip():
                text_parts.append(f"--- Page {page_num + 1} ---\n{text}")

        doc.close()

        full_text = "\n\n".join(text_parts)

        # Simple quality score based on text length and structure
        if len(full_text) < 100:
            quality_score = 0.3  # Low quality - probably scanned/image PDF
        elif len(full_text) < 1000:
            quality_score = 0.6  # Medium quality
        else:
            quality_score = 0.9  # High quality

        return full_text, quality_score, 'pymupdf'

    except Exception as e:
        logger.warning(f"PyMuPDF extraction failed: {e}, trying pdfplumber")

        try:
            import pdfplumber
            import io

            text_parts = []
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if text:
                        text_parts.append(f"--- Page {page_num + 1} ---\n{text}")

            full_text = "\n\n".join(text_parts)
            quality_score = 0.7 if len(full_text) > 500 else 0.4

            return full_text, quality_score, 'pdfplumber'

        except Exception as e2:
            logger.error(f"All PDF extraction methods failed: {e2}")
            raise


def extract_text_from_docx(file_bytes: bytes) -> tuple[str, float, str]:
    """Extract text from Word documents (basic support)."""
    try:
        import zipfile
        import io
        import xml.etree.ElementTree as ET

        # DOCX is a zip file with XML content
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            # Read document.xml
            with zf.open('word/document.xml') as doc_xml:
                tree = ET.parse(doc_xml)
                root = tree.getroot()

                # Extract text from w:t elements
                ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                text_parts = []
                for para in root.findall('.//w:p', ns):
                    para_text = ''.join(t.text or '' for t in para.findall('.//w:t', ns))
                    if para_text.strip():
                        text_parts.append(para_text)

                full_text = '\n'.join(text_parts)
                quality_score = 0.85 if len(full_text) > 100 else 0.5
                return full_text, quality_score, 'docx_xml'

    except Exception as e:
        logger.error(f"DOCX extraction failed: {e}")
        raise ValueError(f"Cannot extract text from DOCX: {e}")


def create_chunks(text: str, doc_id: int, extraction_id: int) -> list[dict]:
    """
    Split text into chunks based on page markers.

    Returns list of chunk dictionaries.
    """
    chunks = []
    current_offset = 0

    # Split by page markers
    parts = text.split("--- Page ")
    page_num = 0

    for part in parts:
        if not part.strip():
            continue

        # Extract page number from start of part
        if " ---\n" in part:
            page_str, content = part.split(" ---\n", 1)
            try:
                page_num = int(page_str)
            except ValueError:
                page_num += 1
                content = part
        else:
            page_num += 1
            content = part

        if content.strip():
            chunk = {
                "doc_id": doc_id,
                "extraction_id": extraction_id,
                "section_title": f"Page {page_num}",
                "page_start": page_num,
                "page_end": page_num,
                "start_offset": current_offset,
                "end_offset": current_offset + len(content),
                "text": content,
            }
            chunks.append(chunk)

        current_offset += len(part) + len("--- Page ")

    return chunks


def process_extraction_job(job: Job) -> bool:
    """
    Process a single extraction job.

    Returns True on success, False on failure.
    """
    doc_id = job.payload["doc_id"]
    run_id = job.payload["run_id"]

    logger.info(f"Processing extraction for doc_id={doc_id}, run_id={run_id}")

    storage_client = get_storage_client()
    job_queue = get_job_queue()

    try:
        # Update processing run to started
        with get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE processing_runs
                SET tool_name = 'extract_worker_v1', started_at = NOW()
                WHERE run_id = %s
                """,
                (run_id,)
            )

            # Get document info
            cursor.execute(
                "SELECT storage_path, ingest_hash FROM documents WHERE doc_id = %s",
                (doc_id,)
            )
            doc = cursor.fetchone()
            if not doc:
                raise ValueError(f"Document {doc_id} not found")

        storage_path = doc['storage_path']

        # Extract filename from storage path (e.g., "minio://bucket/DOC-1/original/file.pdf")
        filename = storage_path.split('/')[-1] if '/' in storage_path else 'unknown'

        # Fetch file from MinIO
        logger.info(f"Fetching document from {storage_path}")
        file_bytes = storage_client.get_document_by_path(storage_path)

        # Extract text based on file type
        logger.info(f"Extracting text from {filename}")
        extracted_text, quality_score, method = extract_text_from_file(file_bytes, filename)
        logger.info(f"Extraction method: {method}, quality: {quality_score}")

        if not extracted_text.strip():
            raise ValueError("No text could be extracted from document")

        # Hash extracted text
        extracted_hash = hash_text(extracted_text)

        # Store extracted text in MinIO
        extracted_path = storage_client.store_extracted_text(doc_id, extracted_text)

        # Insert text_extractions record
        with get_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO text_extractions (
                    doc_id, run_id, method, quality_score,
                    extracted_text_path, extracted_hash
                ) VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING extraction_id
                """,
                (doc_id, run_id, method, quality_score, extracted_path, extracted_hash)
            )
            extraction_id = cursor.fetchone()['extraction_id']

            # Create chunks
            chunks = create_chunks(extracted_text, doc_id, extraction_id)
            logger.info(f"Created {len(chunks)} chunks")

            # Store each chunk
            for chunk in chunks:
                # Store chunk text in MinIO
                text_pointer = storage_client.store_chunk(
                    doc_id,
                    len(chunks),  # Use index as chunk_id temp
                    chunk["text"]
                )

                cursor.execute(
                    """
                    INSERT INTO chunks (
                        doc_id, extraction_id, section_title,
                        page_start, page_end, start_offset, end_offset,
                        text_pointer
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        doc_id, extraction_id, chunk["section_title"],
                        chunk["page_start"], chunk["page_end"],
                        chunk["start_offset"], chunk["end_offset"],
                        text_pointer
                    )
                )

            # Update document quality
            quality_label = "high" if quality_score > 0.7 else "medium" if quality_score > 0.4 else "low"
            cursor.execute(
                "UPDATE documents SET quality = %s WHERE doc_id = %s",
                (quality_label, doc_id)
            )

            # Add custody chain event
            cursor.execute(
                """
                INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                VALUES (%s, 'TEXT_EXTRACTED', %s, %s)
                """,
                (
                    doc_id,
                    f"Extracted {len(extracted_text)} chars, {len(chunks)} chunks, quality={quality_label}, hash={extracted_hash[:16]}...",
                    run_id
                )
            )

            # Update processing run to success
            cursor.execute(
                """
                UPDATE processing_runs
                SET finished_at = NOW(), success = TRUE
                WHERE run_id = %s
                """,
                (run_id,)
            )

            # Create new processing run for unitisation
            cursor.execute(
                """
                INSERT INTO processing_runs (doc_id, phase, tool_name)
                VALUES (%s, 'UNITISE', 'pending')
                RETURNING run_id
                """,
                (doc_id,)
            )
            new_run_id = cursor.fetchone()['run_id']

        # Enqueue unitisation job
        job_queue.enqueue_unitise(doc_id=doc_id, run_id=new_run_id)

        logger.info(f"Extraction complete for doc_id={doc_id}")
        return True

    except Exception as e:
        logger.error(f"Extraction failed for doc_id={doc_id}: {e}")

        # Log to pipeline_failures table
        log_exception(
            doc_id=doc_id,
            phase='extract',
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
                VALUES (%s, 'EXTRACTION_FAILED', %s, %s)
                """,
                (doc_id, f"Error: {str(e)[:500]}", run_id)
            )

        return False


def run_worker(poll_interval: int = 5):
    """
    Run the extraction worker loop.

    Args:
        poll_interval: Seconds to wait between queue polls
    """
    logger.info("Extract worker starting...")
    job_queue = get_job_queue()

    while not _shutdown:
        try:
            # Blocking dequeue with timeout
            job = job_queue.dequeue_extract(timeout=poll_interval)

            if job:
                success = process_extraction_job(job)

                if success:
                    job_queue.complete(QUEUE_EXTRACT, job.job_id)
                else:
                    job_queue.fail(QUEUE_EXTRACT, job, "Extraction processing failed")

        except Exception as e:
            logger.error(f"Worker error: {e}")
            time.sleep(poll_interval)

    logger.info("Extract worker shutdown complete")


if __name__ == "__main__":
    run_worker()
