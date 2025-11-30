"""
SAFE Intelligence Engine - Hashing Utilities

Provides consistent hashing for all intelligence artefacts to ensure:
- Tamper detection
- Change tracking
- Provenance verification

All hashes are SHA256 in hexadecimal format.
"""
from hashlib import sha256
import json
from typing import Any


def hash_bytes(data: bytes) -> str:
    """
    Hash raw bytes and return hexadecimal digest.

    Use for:
    - Raw file uploads (ingest_hash)
    - Binary content

    Args:
        data: Raw bytes to hash

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    return sha256(data).hexdigest()


def hash_text(text: str) -> str:
    """
    Hash text content (UTF-8 encoded) and return hexadecimal digest.

    Use for:
    - Extracted text (extracted_hash)
    - Signal behaviour/context (signal_hash)
    - Event unit content (unit_hash)

    Args:
        text: String to hash

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    return sha256(text.encode("utf-8")).hexdigest()


def hash_payload(obj: Any) -> str:
    """
    Hash a JSON-serializable object and return hexadecimal digest.

    Objects are serialized with sorted keys and consistent encoding
    to ensure the same content always produces the same hash.

    Use for:
    - Silo view payloads (silo_classifications.hash)
    - Pattern definitions (pattern_hash)
    - Risk scores (risk_scores.hash)
    - Snapshot payloads (output_signals.snapshot_hash)

    Args:
        obj: JSON-serializable object (dict, list, etc.)

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    payload = json.dumps(obj, sort_keys=True, ensure_ascii=False)
    return hash_text(payload)


def compute_signal_hash(doc_id: int, event_unit_id: int,
                        behaviour_text: str, context_text: str) -> str:
    """
    Compute hash for a signal based on its key identifying fields.

    Args:
        doc_id: Source document ID
        event_unit_id: Source event unit ID
        behaviour_text: Signal behaviour description
        context_text: Signal context

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    content = f"{doc_id}|{event_unit_id}|{behaviour_text}|{context_text}"
    return hash_text(content)


def compute_unit_hash(doc_id: int, chunk_id: int,
                      start_offset: int, end_offset: int,
                      raw_text: str) -> str:
    """
    Compute hash for an event unit based on its position and content.

    Args:
        doc_id: Source document ID
        chunk_id: Source chunk ID
        start_offset: Start character offset in document
        end_offset: End character offset in document
        raw_text: The unit's text content

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    content = f"{doc_id}|{chunk_id}|{start_offset}|{end_offset}|{raw_text}"
    return hash_text(content)


def compute_silo_hash(signal_id: str, silo: str,
                      view_version: int, view_payload: dict) -> str:
    """
    Compute hash for a silo view.

    Args:
        signal_id: The signal this view is for
        silo: Silo code (Q1-Q6)
        view_version: Version number of this view
        view_payload: The view content as dict

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    return hash_payload({
        "signal_id": signal_id,
        "silo": silo,
        "version": view_version,
        "payload": view_payload
    })


def compute_ttp_mapping_hash(signal_id: str, doc_id: int, event_unit_id: int,
                             ttp_id: str, confidence: float,
                             context_snippet: str = "") -> str:
    """
    Compute hash for a TTP mapping.

    Args:
        signal_id: The signal being mapped
        doc_id: Source document ID
        event_unit_id: Source event unit ID
        ttp_id: The TTP being mapped to
        confidence: Confidence score (0-1)
        context_snippet: Context text from the source

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    content = f"{signal_id}|{doc_id}|{event_unit_id}|{ttp_id}|{confidence}|{context_snippet or ''}"
    return hash_text(content)


def compute_ttp_provenance_hash(signal_id: str, ttp_id: str,
                                 proof_text: str, rationale: str = "") -> str:
    """
    Compute hash for a TTP provenance record.

    Args:
        signal_id: The signal this provenance is for
        ttp_id: The TTP being documented
        proof_text: The evidence text
        rationale: Explanation of why this TTP was mapped

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    content = f"{signal_id}|{ttp_id}|{proof_text}|{rationale or ''}"
    return hash_text(content)


def compute_pattern_hash(pattern_type: str, description: str,
                         signal_ids: list) -> str:
    """
    Compute hash for a pattern definition.

    Args:
        pattern_type: Type of pattern
        description: Pattern description
        signal_ids: List of signal IDs in this pattern (will be sorted)

    Returns:
        SHA256 hexadecimal digest (64 characters)
    """
    sorted_ids = sorted(signal_ids)
    return hash_payload({
        "pattern_type": pattern_type,
        "description": description,
        "signal_ids": sorted_ids
    })


def verify_hash(content: bytes | str | Any, expected_hash: str) -> bool:
    """
    Verify that content matches an expected hash.

    Args:
        content: Content to verify (bytes, string, or JSON-serializable)
        expected_hash: Expected SHA256 hexadecimal digest

    Returns:
        True if hash matches, False otherwise
    """
    if isinstance(content, bytes):
        actual = hash_bytes(content)
    elif isinstance(content, str):
        actual = hash_text(content)
    else:
        actual = hash_payload(content)

    return actual == expected_hash
