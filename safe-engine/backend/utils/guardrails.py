"""
SAFE Intelligence Engine - Chunk Guardrails

Provides safety limits for content processing:
- Maximum chunk sizes to prevent excessive token usage
- Oversized content handling (truncation with warning)
- Model timeout configuration
- Retry logic with exponential backoff

Ticket 10.9: Chunk guardrails
Ticket 10.10: Model timeouts
"""
import os
import time
import logging
from typing import Optional, Tuple, Callable, TypeVar, Any
from functools import wraps

logger = logging.getLogger(__name__)

# ============================================================================
# CHUNK SIZE LIMITS
# ============================================================================

# Maximum characters per chunk (roughly 4 chars per token = ~25K tokens)
MAX_CHUNK_CHARS = int(os.getenv("SAFE_MAX_CHUNK_CHARS", "100000"))

# Warning threshold - log warning when approaching limit
WARN_CHUNK_CHARS = int(os.getenv("SAFE_WARN_CHUNK_CHARS", "80000"))

# Maximum event units per chunk (prevent runaway unitisation)
MAX_UNITS_PER_CHUNK = int(os.getenv("SAFE_MAX_UNITS_PER_CHUNK", "100"))

# Maximum signals per event unit (prevent runaway signal extraction)
MAX_SIGNALS_PER_UNIT = int(os.getenv("SAFE_MAX_SIGNALS_PER_UNIT", "50"))


# ============================================================================
# TIMEOUT AND RETRY CONFIGURATION
# ============================================================================

# Default model call timeout in seconds
DEFAULT_TIMEOUT = int(os.getenv("SAFE_MODEL_TIMEOUT", "120"))

# Maximum retries for transient failures
MAX_RETRIES = int(os.getenv("SAFE_MAX_RETRIES", "3"))

# Base delay for exponential backoff (seconds)
RETRY_BASE_DELAY = float(os.getenv("SAFE_RETRY_BASE_DELAY", "2.0"))

# Maximum delay between retries (seconds)
RETRY_MAX_DELAY = float(os.getenv("SAFE_RETRY_MAX_DELAY", "60.0"))

# Jitter factor for retries (0.0 - 1.0)
RETRY_JITTER = float(os.getenv("SAFE_RETRY_JITTER", "0.1"))


# ============================================================================
# CHUNK SIZE CHECKING
# ============================================================================

class OversizedContentError(Exception):
    """Raised when content exceeds maximum size and cannot be safely processed."""
    pass


def check_chunk_size(
    text: str,
    doc_id: Optional[int] = None,
    chunk_id: Optional[int] = None,
    raise_on_oversized: bool = False
) -> Tuple[bool, Optional[str]]:
    """
    Check if chunk size is within acceptable limits.

    Args:
        text: Text content to check
        doc_id: Optional document ID for logging
        chunk_id: Optional chunk ID for logging
        raise_on_oversized: If True, raise OversizedContentError instead of returning

    Returns:
        Tuple of (is_ok, warning_message)
        - is_ok: True if size is acceptable
        - warning_message: Optional warning if approaching limit

    Raises:
        OversizedContentError: If raise_on_oversized=True and content is too large
    """
    char_count = len(text)
    context = f"doc_id={doc_id}, chunk_id={chunk_id}" if doc_id else "unknown"

    if char_count > MAX_CHUNK_CHARS:
        msg = f"Content exceeds max size: {char_count:,} chars > {MAX_CHUNK_CHARS:,} ({context})"
        logger.error(msg)
        if raise_on_oversized:
            raise OversizedContentError(msg)
        return False, msg

    if char_count > WARN_CHUNK_CHARS:
        msg = f"Content approaching limit: {char_count:,} chars ({context})"
        logger.warning(msg)
        return True, msg

    return True, None


def truncate_oversized(
    text: str,
    max_chars: int = MAX_CHUNK_CHARS,
    preserve_ending: bool = True,
    doc_id: Optional[int] = None
) -> Tuple[str, bool]:
    """
    Safely truncate oversized content.

    Args:
        text: Text to potentially truncate
        max_chars: Maximum characters to keep
        preserve_ending: If True, try to preserve sentence ending
        doc_id: Optional document ID for logging

    Returns:
        Tuple of (truncated_text, was_truncated)
    """
    if len(text) <= max_chars:
        return text, False

    # Leave room for truncation indicator
    target_len = max_chars - 100
    truncated = text[:target_len]

    if preserve_ending:
        # Try to end at a sentence boundary
        for delimiter in ['. ', '.\n', '! ', '? ', '\n\n']:
            last_idx = truncated.rfind(delimiter)
            if last_idx > target_len * 0.8:  # Don't cut too much
                truncated = truncated[:last_idx + 1]
                break

    truncated += f"\n\n[TRUNCATED: Original length {len(text):,} chars, kept {len(truncated):,} chars]"

    logger.warning(
        f"Truncated oversized content: {len(text):,} -> {len(truncated):,} chars "
        f"(doc_id={doc_id})"
    )

    return truncated, True


def check_unit_count(
    unit_count: int,
    doc_id: Optional[int] = None,
    chunk_id: Optional[int] = None
) -> Tuple[bool, Optional[str]]:
    """
    Check if unit count is within acceptable limits.

    Args:
        unit_count: Number of units generated
        doc_id: Optional document ID for logging
        chunk_id: Optional chunk ID for logging

    Returns:
        Tuple of (is_ok, warning_message)
    """
    if unit_count > MAX_UNITS_PER_CHUNK:
        msg = f"Excessive units generated: {unit_count} > {MAX_UNITS_PER_CHUNK} (doc_id={doc_id}, chunk_id={chunk_id})"
        logger.warning(msg)
        return False, msg

    return True, None


def check_signal_count(
    signal_count: int,
    unit_id: Optional[int] = None
) -> Tuple[bool, Optional[str]]:
    """
    Check if signal count is within acceptable limits.

    Args:
        signal_count: Number of signals generated
        unit_id: Optional unit ID for logging

    Returns:
        Tuple of (is_ok, warning_message)
    """
    if signal_count > MAX_SIGNALS_PER_UNIT:
        msg = f"Excessive signals generated: {signal_count} > {MAX_SIGNALS_PER_UNIT} (unit_id={unit_id})"
        logger.warning(msg)
        return False, msg

    return True, None


# ============================================================================
# RETRY LOGIC
# ============================================================================

T = TypeVar('T')


def calculate_backoff(attempt: int) -> float:
    """
    Calculate exponential backoff delay with jitter.

    Args:
        attempt: Retry attempt number (0-indexed)

    Returns:
        Delay in seconds
    """
    import random

    delay = RETRY_BASE_DELAY * (2 ** attempt)
    delay = min(delay, RETRY_MAX_DELAY)

    # Add jitter
    jitter = delay * RETRY_JITTER * random.random()
    return delay + jitter


def is_retryable_error(error: Exception) -> bool:
    """
    Determine if an error is transient and worth retrying.

    Args:
        error: Exception that occurred

    Returns:
        True if error is likely transient
    """
    error_str = str(error).lower()
    error_type = type(error).__name__

    # Retryable patterns
    retryable_patterns = [
        'timeout',
        'rate limit',
        'rate_limit',
        'overloaded',
        '429',
        '500',
        '502',
        '503',
        '504',
        'connection',
        'temporary',
        'retry',
    ]

    for pattern in retryable_patterns:
        if pattern in error_str or pattern in error_type.lower():
            return True

    return False


def with_retry(
    func: Callable[..., T],
    max_retries: int = MAX_RETRIES,
    on_retry: Optional[Callable[[Exception, int], None]] = None
) -> Callable[..., T]:
    """
    Decorator to add retry logic with exponential backoff.

    Args:
        func: Function to wrap
        max_retries: Maximum retry attempts
        on_retry: Optional callback when retry occurs

    Returns:
        Wrapped function with retry logic
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> T:
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_error = e

                if attempt >= max_retries:
                    logger.error(f"Max retries ({max_retries}) exceeded: {e}")
                    raise

                if not is_retryable_error(e):
                    logger.error(f"Non-retryable error: {e}")
                    raise

                delay = calculate_backoff(attempt)
                logger.warning(
                    f"Retry {attempt + 1}/{max_retries} after {delay:.1f}s: {e}"
                )

                if on_retry:
                    on_retry(e, attempt)

                time.sleep(delay)

        # Should never reach here, but just in case
        raise last_error if last_error else RuntimeError("Retry logic failed")

    return wrapper


# ============================================================================
# CONTENT VALIDATION
# ============================================================================

def validate_model_response(
    response: dict,
    required_fields: Optional[list] = None,
    doc_id: Optional[int] = None
) -> Tuple[bool, Optional[str]]:
    """
    Validate model response structure.

    Args:
        response: Response dict from model
        required_fields: Optional list of required fields
        doc_id: Optional document ID for logging

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not response.get("success"):
        error = response.get("error", "Unknown error")
        return False, f"Model call failed: {error}"

    result = response.get("result")
    if result is None:
        return False, "No result in response"

    if "parse_error" in result:
        return False, f"JSON parse error: {result['parse_error']}"

    if required_fields:
        missing = [f for f in required_fields if f not in result]
        if missing:
            return False, f"Missing required fields: {missing}"

    return True, None


# ============================================================================
# SUMMARY STATS
# ============================================================================

def get_guardrail_config() -> dict:
    """Get current guardrail configuration for diagnostics."""
    return {
        "max_chunk_chars": MAX_CHUNK_CHARS,
        "warn_chunk_chars": WARN_CHUNK_CHARS,
        "max_units_per_chunk": MAX_UNITS_PER_CHUNK,
        "max_signals_per_unit": MAX_SIGNALS_PER_UNIT,
        "default_timeout": DEFAULT_TIMEOUT,
        "max_retries": MAX_RETRIES,
        "retry_base_delay": RETRY_BASE_DELAY,
        "retry_max_delay": RETRY_MAX_DELAY,
    }
