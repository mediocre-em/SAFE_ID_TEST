"""
SAFE Intelligence Engine - Pipeline Failure Logger

Centralized utility for logging pipeline failures to the database.
All workers should use this for consistent failure tracking.
"""

import logging
import traceback
from typing import Optional
from datetime import datetime

from ..database import get_cursor

logger = logging.getLogger(__name__)


# Error type constants
ERROR_TIMEOUT = 'timeout'
ERROR_EXCEPTION = 'exception'
ERROR_BAD_FORMAT = 'bad_format'
ERROR_NO_CONTENT = 'no_content'
ERROR_NO_SIGNALS = 'no_signals'
ERROR_OVERSIZED = 'oversized'
ERROR_MODEL_ERROR = 'model_error'
ERROR_API_ERROR = 'api_error'
ERROR_RATE_LIMIT = 'rate_limit'
ERROR_VALIDATION = 'validation'
ERROR_UNKNOWN = 'unknown'


def log_pipeline_failure(
    doc_id: int,
    phase: str,
    error_type: str,
    error_message: str,
    run_id: Optional[int] = None,
    chunk_id: Optional[int] = None,
    signal_id: Optional[str] = None,
    include_traceback: bool = True,
    retry_count: int = 0
) -> int:
    """
    Log a pipeline failure to the database.

    Args:
        doc_id: Document ID
        phase: Pipeline phase ('extract', 'unitise', 'signals', 'silos', 'ttps', 'patterns')
        error_type: Categorized error type (use constants above)
        error_message: Human-readable error message
        run_id: Optional processing_runs.run_id
        chunk_id: Optional chunk_id if failure relates to specific chunk
        signal_id: Optional signal_id if failure relates to specific signal
        include_traceback: Whether to capture current traceback
        retry_count: Number of retries attempted

    Returns:
        ID of the created failure record
    """
    stack_trace = None
    if include_traceback:
        stack_trace = traceback.format_exc()
        # Don't include if it's "NoneType: None" (no exception)
        if 'NoneType: None' in stack_trace:
            stack_trace = None

    try:
        with get_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO pipeline_failures (
                    doc_id, run_id, phase, error_type, error_message,
                    stack_trace, chunk_id, signal_id, retry_count
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    doc_id,
                    run_id,
                    phase,
                    error_type,
                    error_message[:2000] if error_message else None,
                    stack_trace[:5000] if stack_trace else None,
                    chunk_id,
                    signal_id,
                    retry_count
                )
            )
            failure_id = cursor.fetchone()['id']

            logger.warning(
                f"Pipeline failure logged: doc_id={doc_id}, phase={phase}, "
                f"type={error_type}, failure_id={failure_id}"
            )

            return failure_id

    except Exception as e:
        # Don't let failure logging crash the worker
        logger.error(f"Failed to log pipeline failure: {e}")
        return -1


def categorize_exception(exception: Exception) -> str:
    """
    Categorize an exception into an error type.

    Args:
        exception: The exception to categorize

    Returns:
        Error type constant
    """
    exc_type = type(exception).__name__
    exc_str = str(exception).lower()

    # Timeout errors
    if 'timeout' in exc_str or exc_type in ('TimeoutError', 'ReadTimeout', 'ConnectTimeout'):
        return ERROR_TIMEOUT

    # Rate limiting
    if 'rate' in exc_str and 'limit' in exc_str:
        return ERROR_RATE_LIMIT

    # Model/API errors
    if 'api' in exc_str or 'anthropic' in exc_str or 'openai' in exc_str:
        if 'credit' in exc_str or 'balance' in exc_str:
            return ERROR_API_ERROR
        return ERROR_MODEL_ERROR

    # Format errors
    if 'format' in exc_str or 'parse' in exc_str or 'decode' in exc_str:
        return ERROR_BAD_FORMAT

    # Validation errors
    if 'valid' in exc_str:
        return ERROR_VALIDATION

    # Size errors
    if 'size' in exc_str or 'large' in exc_str or 'long' in exc_str:
        return ERROR_OVERSIZED

    return ERROR_EXCEPTION


def log_exception(
    doc_id: int,
    phase: str,
    exception: Exception,
    run_id: Optional[int] = None,
    chunk_id: Optional[int] = None,
    signal_id: Optional[str] = None,
    retry_count: int = 0
) -> int:
    """
    Convenience function to log an exception as a pipeline failure.

    Automatically categorizes the error type based on the exception.

    Args:
        doc_id: Document ID
        phase: Pipeline phase
        exception: The exception that occurred
        run_id: Optional processing run ID
        chunk_id: Optional chunk ID
        signal_id: Optional signal ID
        retry_count: Number of retries attempted

    Returns:
        ID of the created failure record
    """
    error_type = categorize_exception(exception)
    error_message = f"{type(exception).__name__}: {str(exception)}"

    return log_pipeline_failure(
        doc_id=doc_id,
        phase=phase,
        error_type=error_type,
        error_message=error_message,
        run_id=run_id,
        chunk_id=chunk_id,
        signal_id=signal_id,
        include_traceback=True,
        retry_count=retry_count
    )


def get_failure_count(doc_id: int, phase: Optional[str] = None) -> int:
    """
    Get count of failures for a document.

    Args:
        doc_id: Document ID
        phase: Optional phase to filter by

    Returns:
        Count of failures
    """
    with get_cursor() as cursor:
        if phase:
            cursor.execute(
                "SELECT COUNT(*) FROM pipeline_failures WHERE doc_id = %s AND phase = %s",
                (doc_id, phase)
            )
        else:
            cursor.execute(
                "SELECT COUNT(*) FROM pipeline_failures WHERE doc_id = %s",
                (doc_id,)
            )
        return cursor.fetchone()['count']


def has_hard_failure(doc_id: int) -> bool:
    """
    Check if a document has any unrecoverable failures.

    Hard failures are: bad_format, oversized, no_content.
    These typically cannot be resolved by retrying.

    Args:
        doc_id: Document ID

    Returns:
        True if document has hard failures
    """
    hard_types = (ERROR_BAD_FORMAT, ERROR_OVERSIZED, ERROR_NO_CONTENT)

    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT COUNT(*) FROM pipeline_failures
            WHERE doc_id = %s AND error_type = ANY(%s)
            """,
            (doc_id, list(hard_types))
        )
        return cursor.fetchone()['count'] > 0
