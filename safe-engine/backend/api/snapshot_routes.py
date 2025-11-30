"""
SAFE Intelligence Engine - Snapshot API

Provides forensic-grade snapshots of intelligence outputs.
Each snapshot captures the complete state of signals, silo views,
and TTP mappings for a document at a specific point in time.

POST /documents/{doc_id}/snapshots - Create a snapshot
GET /documents/{doc_id}/snapshots - List snapshots for document
GET /documents/{doc_id}/snapshots/{snapshot_id} - Get specific snapshot
"""
import logging
import json
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..utils.hashing import hash_payload

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["snapshots"])


# =============================================================================
# PYDANTIC MODELS
# =============================================================================

class SnapshotCreateRequest(BaseModel):
    """Request to create a snapshot."""
    output_type: str = Field(default="intelligence_package", description="Type of output")
    audience_type: str = Field(default="practitioner", description="Target audience")
    description: Optional[str] = Field(None, description="Optional description")


class SignalSnapshot(BaseModel):
    """Snapshot of a single signal."""
    signal_id: str
    external_id: str
    content_snippet: str
    status: str
    silo_codes: List[str] = []
    ttp_codes: List[str] = []
    harm_domains: List[str] = []
    snapshot_hash: str


class SnapshotResponse(BaseModel):
    """Full snapshot response."""
    output_id: int
    doc_id: int
    output_type: str
    audience_type: str
    snapshot_time: str
    description: Optional[str]
    signal_count: int
    signals: List[SignalSnapshot]


class SnapshotSummary(BaseModel):
    """Summary for listing snapshots."""
    output_id: int
    output_type: str
    audience_type: str
    snapshot_time: str
    description: Optional[str]
    signal_count: int


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_signals_for_doc(doc_id: int) -> List[dict]:
    """Get all operational signals for a document with their metadata."""
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                s.id, s.external_id, s.original_content, s.status,
                s.signal_hash, s.content_hash
            FROM signals s
            WHERE s.doc_id = %s AND s.status = 'operational'
            ORDER BY s.ingested_at
            """,
            (doc_id,)
        )
        signals = [dict(row) for row in cursor.fetchall()]

        for sig in signals:
            # Get silo codes
            cursor.execute(
                """
                SELECT silo_code, domain_classification, confidence_band
                FROM silo_classifications
                WHERE signal_id = %s
                """,
                (sig['id'],)
            )
            sig['silo_classifications'] = [dict(row) for row in cursor.fetchall()]
            sig['silo_codes'] = [sc['silo_code'] for sc in sig['silo_classifications']]

            # Get TTP codes
            cursor.execute(
                """
                SELECT stm.ttp_id, t.ttp_code, t.name, stm.confidence
                FROM signal_ttp_map stm
                JOIN ttps t ON stm.ttp_id = t.id
                WHERE stm.signal_id = %s
                """,
                (str(sig['id']),)
            )
            sig['ttp_mappings'] = [dict(row) for row in cursor.fetchall()]
            sig['ttp_codes'] = [tm['ttp_code'] for tm in sig['ttp_mappings'] if tm.get('ttp_code')]

            # Get harm domains from provenance
            cursor.execute(
                """
                SELECT source_metadata
                FROM signal_provenance
                WHERE signal_id = %s
                """,
                (sig['id'],)
            )
            prov = cursor.fetchone()
            if prov and prov.get('source_metadata'):
                metadata = prov['source_metadata']
                if isinstance(metadata, str):
                    metadata = json.loads(metadata)
                sig['harm_domains'] = metadata.get('harm_domains', [])
            else:
                sig['harm_domains'] = []

    return signals


def create_snapshot(doc_id: int, output_type: str, audience_type: str,
                    description: Optional[str] = None) -> int:
    """Create a snapshot and return the output_id."""
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO intelligence_outputs (doc_id, output_type, audience_type, description)
            VALUES (%s, %s, %s, %s)
            RETURNING output_id
            """,
            (doc_id, output_type, audience_type, description)
        )
        return cursor.fetchone()['output_id']


def store_signal_snapshot(output_id: int, signal: dict) -> str:
    """Store a signal snapshot and return the hash."""
    # Build the payload for hashing
    snapshot_payload = {
        "signal_id": str(signal['id']),
        "external_id": signal['external_id'],
        "content_snippet": (signal.get('original_content') or '')[:200],
        "status": signal['status'],
        "silo_codes": signal.get('silo_codes', []),
        "ttp_codes": signal.get('ttp_codes', []),
        "harm_domains": signal.get('harm_domains', []),
        "silo_classifications": signal.get('silo_classifications', []),
        "ttp_mappings": signal.get('ttp_mappings', []),
    }

    snapshot_hash = hash_payload(snapshot_payload)

    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO output_signals (output_id, signal_id, snapshot_payload, snapshot_hash)
            VALUES (%s, %s, %s, %s)
            """,
            (output_id, str(signal['id']), json.dumps(snapshot_payload), snapshot_hash)
        )

    return snapshot_hash


# =============================================================================
# SNAPSHOT ENDPOINTS
# =============================================================================

@router.post("/{doc_id}/snapshots", response_model=SnapshotResponse)
async def create_document_snapshot(
    doc_id: int,
    request: SnapshotCreateRequest
):
    """
    Create a forensic snapshot of all signals for a document.

    Captures the complete state of:
    - All operational signals
    - Silo classifications for each signal
    - TTP mappings for each signal
    - Harm domains

    Each signal's snapshot is hashed for tamper detection.
    """
    # Verify document exists
    with get_cursor() as cursor:
        cursor.execute("SELECT doc_id FROM documents WHERE doc_id = %s", (doc_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail=f"Document {doc_id} not found")

    # Get signals
    signals = get_signals_for_doc(doc_id)
    if not signals:
        raise HTTPException(
            status_code=400,
            detail=f"No operational signals found for document {doc_id}"
        )

    # Create the snapshot
    output_id = create_snapshot(
        doc_id=doc_id,
        output_type=request.output_type,
        audience_type=request.audience_type,
        description=request.description
    )

    # Store each signal with hash
    signal_snapshots = []
    for sig in signals:
        snapshot_hash = store_signal_snapshot(output_id, sig)
        signal_snapshots.append(SignalSnapshot(
            signal_id=str(sig['id']),
            external_id=sig['external_id'],
            content_snippet=(sig.get('original_content') or '')[:200],
            status=sig['status'],
            silo_codes=sig.get('silo_codes', []),
            ttp_codes=sig.get('ttp_codes', []),
            harm_domains=sig.get('harm_domains', []),
            snapshot_hash=snapshot_hash
        ))

    # Record in custody chain
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO custody_chain (doc_id, event_type, event_details)
            VALUES (%s, 'SNAPSHOT_CREATED', %s)
            """,
            (doc_id, f"Created snapshot {output_id} with {len(signal_snapshots)} signals")
        )

    logger.info(f"Created snapshot {output_id} for doc_id={doc_id} with {len(signal_snapshots)} signals")

    return SnapshotResponse(
        output_id=output_id,
        doc_id=doc_id,
        output_type=request.output_type,
        audience_type=request.audience_type,
        snapshot_time=datetime.utcnow().isoformat() + 'Z',
        description=request.description,
        signal_count=len(signal_snapshots),
        signals=signal_snapshots
    )


@router.get("/{doc_id}/snapshots", response_model=List[SnapshotSummary])
async def list_document_snapshots(doc_id: int):
    """
    List all snapshots for a document.

    Returns summary information for each snapshot.
    """
    with get_cursor() as cursor:
        cursor.execute("SELECT doc_id FROM documents WHERE doc_id = %s", (doc_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail=f"Document {doc_id} not found")

        cursor.execute(
            """
            SELECT io.output_id, io.output_type, io.audience_type,
                   io.snapshot_time, io.description,
                   COUNT(os.id) as signal_count
            FROM intelligence_outputs io
            LEFT JOIN output_signals os ON io.output_id = os.output_id
            WHERE io.doc_id = %s
            GROUP BY io.output_id, io.output_type, io.audience_type,
                     io.snapshot_time, io.description
            ORDER BY io.snapshot_time DESC
            """,
            (doc_id,)
        )
        snapshots = cursor.fetchall()

    return [
        SnapshotSummary(
            output_id=s['output_id'],
            output_type=s['output_type'],
            audience_type=s['audience_type'],
            snapshot_time=s['snapshot_time'].isoformat() + 'Z' if s['snapshot_time'] else None,
            description=s['description'],
            signal_count=s['signal_count']
        )
        for s in snapshots
    ]


@router.get("/{doc_id}/snapshots/{snapshot_id}", response_model=SnapshotResponse)
async def get_document_snapshot(doc_id: int, snapshot_id: int):
    """
    Get a specific snapshot with all signal data.

    Returns the complete snapshot including all signal hashes
    for forensic verification.
    """
    with get_cursor() as cursor:
        # Get snapshot metadata
        cursor.execute(
            """
            SELECT output_id, doc_id, output_type, audience_type,
                   snapshot_time, description
            FROM intelligence_outputs
            WHERE output_id = %s AND doc_id = %s
            """,
            (snapshot_id, doc_id)
        )
        snapshot = cursor.fetchone()
        if not snapshot:
            raise HTTPException(
                status_code=404,
                detail=f"Snapshot {snapshot_id} not found for document {doc_id}"
            )

        # Get signal snapshots
        cursor.execute(
            """
            SELECT signal_id, snapshot_payload, snapshot_hash
            FROM output_signals
            WHERE output_id = %s
            """,
            (snapshot_id,)
        )
        signal_rows = cursor.fetchall()

    signal_snapshots = []
    for row in signal_rows:
        payload = row['snapshot_payload']
        if isinstance(payload, str):
            payload = json.loads(payload)
        signal_snapshots.append(SignalSnapshot(
            signal_id=payload.get('signal_id', ''),
            external_id=payload.get('external_id', ''),
            content_snippet=payload.get('content_snippet', ''),
            status=payload.get('status', ''),
            silo_codes=payload.get('silo_codes', []),
            ttp_codes=payload.get('ttp_codes', []),
            harm_domains=payload.get('harm_domains', []),
            snapshot_hash=row['snapshot_hash']
        ))

    return SnapshotResponse(
        output_id=snapshot['output_id'],
        doc_id=snapshot['doc_id'],
        output_type=snapshot['output_type'],
        audience_type=snapshot['audience_type'],
        snapshot_time=snapshot['snapshot_time'].isoformat() + 'Z' if snapshot['snapshot_time'] else None,
        description=snapshot['description'],
        signal_count=len(signal_snapshots),
        signals=signal_snapshots
    )


@router.get("/{doc_id}/snapshots/{snapshot_id}/verify")
async def verify_snapshot_integrity(doc_id: int, snapshot_id: int):
    """
    Verify the integrity of a snapshot by recomputing hashes.

    Compares stored hashes with recomputed hashes to detect tampering.
    """
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT output_id FROM intelligence_outputs
            WHERE output_id = %s AND doc_id = %s
            """,
            (snapshot_id, doc_id)
        )
        if not cursor.fetchone():
            raise HTTPException(
                status_code=404,
                detail=f"Snapshot {snapshot_id} not found for document {doc_id}"
            )

        cursor.execute(
            """
            SELECT signal_id, snapshot_payload, snapshot_hash
            FROM output_signals
            WHERE output_id = %s
            """,
            (snapshot_id,)
        )
        signals = cursor.fetchall()

    verification_results = []
    all_valid = True

    for sig in signals:
        payload = sig['snapshot_payload']
        if isinstance(payload, str):
            payload = json.loads(payload)

        recomputed_hash = hash_payload(payload)
        is_valid = recomputed_hash == sig['snapshot_hash']

        if not is_valid:
            all_valid = False

        verification_results.append({
            "signal_id": sig['signal_id'],
            "stored_hash": sig['snapshot_hash'][:16] + "...",
            "recomputed_hash": recomputed_hash[:16] + "...",
            "is_valid": is_valid
        })

    return {
        "snapshot_id": snapshot_id,
        "doc_id": doc_id,
        "integrity_status": "VALID" if all_valid else "TAMPERED",
        "total_signals": len(signals),
        "valid_signals": sum(1 for r in verification_results if r['is_valid']),
        "invalid_signals": sum(1 for r in verification_results if not r['is_valid']),
        "verification_results": verification_results,
        "verified_at": datetime.utcnow().isoformat() + 'Z'
    }
