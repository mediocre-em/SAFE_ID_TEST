"""
SAFE Intelligence Engine - Pattern Worker

Worker that processes pattern detection jobs:
1. Fetches signals and their metadata from database
2. Detects patterns using configurable rules:
   - Per document: signals that share TTPs or harm domains
   - Per target actor: signals with same TARGET_x actor refs
   - Per TTP cluster: signals with same or similar TTPs
3. Creates patterns with pattern_hash
4. Updates custody chain
5. Calculates risk scores

Run with: python -m backend.workers.pattern_worker
"""
import os
import sys
import json
import logging
import signal
import time
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any, Set
from collections import defaultdict

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.queue import get_job_queue, Job, QUEUE_PATTERNS
from backend.utils.hashing import compute_pattern_hash, hash_payload
from backend.database import get_cursor
from backend.database.connection import get_default_tenant_id
from backend.utils.failure_logger import log_exception

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Graceful shutdown flag
_shutdown = False

# Pattern detection thresholds
MIN_SIGNALS_FOR_PATTERN = 2  # Minimum signals to form a pattern
TTP_SIMILARITY_THRESHOLD = 0.7  # Minimum confidence for TTP match


def signal_handler(signum, frame):
    """Handle shutdown signals."""
    global _shutdown
    logger.info("Shutdown signal received, finishing current job...")
    _shutdown = True


# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def generate_external_id(prefix: str = "pat") -> str:
    """Generate a safe external ID."""
    short_uuid = str(uuid.uuid4())[:12].replace('-', '')
    return f"{prefix}_{short_uuid}"


def get_signals_for_doc(doc_id: int) -> List[Dict[str, Any]]:
    """
    Get all signals for a document with their metadata.

    Returns list of signal dicts with behaviour units and TTP mappings.
    """
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                s.id, s.external_id, s.original_content, s.content_hash,
                s.status, s.doc_id, s.event_unit_id, s.signal_hash
            FROM signals s
            WHERE s.doc_id = %s AND s.status = 'operational'
            ORDER BY s.ingested_at
            """,
            (doc_id,)
        )
        signals = [dict(row) for row in cursor.fetchall()]

        # Get behaviour units and TTP mappings for each signal
        for sig in signals:
            # Get behaviour units
            cursor.execute(
                """
                SELECT bu.id, bu.silo_code, bu.behaviour_text,
                       bu.ttp_id, bu.confidence, t.ttp_code, t.harm_category
                FROM behaviour_units bu
                LEFT JOIN ttps t ON bu.ttp_id = t.id
                WHERE bu.signal_id = %s
                """,
                (sig['id'],)
            )
            sig['behaviour_units'] = [dict(row) for row in cursor.fetchall()]

            # Get provenance for actor refs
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
                sig['actor_role'] = metadata.get('actor_role')
            else:
                sig['harm_domains'] = []
                sig['actor_role'] = None

    return signals


def get_actor_refs_for_doc(doc_id: int) -> Dict[str, List[str]]:
    """
    Get actor references from event units for a document.

    Returns dict mapping actor refs (TARGET_1, PERP_A, etc.) to list of signal IDs.
    """
    actor_signals = defaultdict(list)

    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT s.id as signal_id, eu.actor_refs
            FROM signals s
            JOIN event_units eu ON s.event_unit_id = eu.event_unit_id
            WHERE s.doc_id = %s AND s.status = 'operational'
            """,
            (doc_id,)
        )

        for row in cursor.fetchall():
            actor_refs = row.get('actor_refs', [])
            if isinstance(actor_refs, str):
                actor_refs = json.loads(actor_refs)
            for actor in actor_refs or []:
                if actor.startswith('TARGET'):
                    actor_signals[actor].append(str(row['signal_id']))

    return dict(actor_signals)


def detect_ttp_patterns(signals: List[Dict]) -> List[Dict[str, Any]]:
    """
    Detect patterns based on TTP clusters.

    Groups signals by their TTP codes and creates patterns for clusters.
    """
    patterns = []
    ttp_signals = defaultdict(list)

    # Group signals by TTP
    for sig in signals:
        for bu in sig.get('behaviour_units', []):
            ttp_code = bu.get('ttp_code')
            if ttp_code:
                ttp_signals[ttp_code].append(sig['id'])

    # Create patterns for TTP clusters with enough signals
    for ttp_code, signal_ids in ttp_signals.items():
        unique_ids = list(set(str(sid) for sid in signal_ids))
        if len(unique_ids) >= MIN_SIGNALS_FOR_PATTERN:
            patterns.append({
                'pattern_type': 'ttp_cluster',
                'name': f"TTP Cluster: {ttp_code}",
                'description': f"Signals exhibiting {ttp_code} behaviour pattern",
                'signal_ids': unique_ids,
                'granularity': 'cluster',
                'metadata': {
                    'ttp_code': ttp_code,
                    'signal_count': len(unique_ids),
                }
            })

    return patterns


def detect_harm_domain_patterns(signals: List[Dict]) -> List[Dict[str, Any]]:
    """
    Detect patterns based on harm domains.

    Groups signals by harm domain and creates patterns for clusters.
    """
    patterns = []
    domain_signals = defaultdict(list)

    # Group signals by harm domain
    for sig in signals:
        for domain in sig.get('harm_domains', []):
            domain_signals[domain].append(sig['id'])

    # Create patterns for harm domain clusters
    for domain, signal_ids in domain_signals.items():
        unique_ids = list(set(str(sid) for sid in signal_ids))
        if len(unique_ids) >= MIN_SIGNALS_FOR_PATTERN:
            patterns.append({
                'pattern_type': 'harm_domain',
                'name': f"Harm Domain: {domain.replace('_', ' ').title()}",
                'description': f"Signals involving {domain} harm",
                'signal_ids': unique_ids,
                'granularity': 'cluster',
                'metadata': {
                    'harm_domain': domain,
                    'signal_count': len(unique_ids),
                }
            })

    return patterns


def detect_target_actor_patterns(doc_id: int, signals: List[Dict]) -> List[Dict[str, Any]]:
    """
    Detect patterns based on target actors.

    Groups signals by TARGET_x references to identify patterns affecting same victim.
    """
    patterns = []
    actor_signals = get_actor_refs_for_doc(doc_id)

    for actor, signal_ids in actor_signals.items():
        unique_ids = list(set(signal_ids))
        if len(unique_ids) >= MIN_SIGNALS_FOR_PATTERN:
            patterns.append({
                'pattern_type': 'target_actor',
                'name': f"Target Pattern: {actor}",
                'description': f"Behaviours affecting {actor}",
                'signal_ids': unique_ids,
                'granularity': 'cluster',
                'metadata': {
                    'actor_ref': actor,
                    'signal_count': len(unique_ids),
                }
            })

    return patterns


def detect_document_pattern(doc_id: int, signals: List[Dict]) -> Optional[Dict[str, Any]]:
    """
    Create a document-level pattern encompassing all signals.

    This represents the overall pattern of behaviour documented in a single source.
    """
    if len(signals) < MIN_SIGNALS_FOR_PATTERN:
        return None

    signal_ids = [str(sig['id']) for sig in signals]

    # Aggregate TTPs and harm domains
    all_ttps = set()
    all_domains = set()
    for sig in signals:
        for bu in sig.get('behaviour_units', []):
            if bu.get('ttp_code'):
                all_ttps.add(bu['ttp_code'])
        for domain in sig.get('harm_domains', []):
            all_domains.add(domain)

    return {
        'pattern_type': 'document',
        'name': f"Document Pattern: DOC-{doc_id}",
        'description': f"Pattern of {len(signals)} signals from document {doc_id}",
        'signal_ids': signal_ids,
        'granularity': 'composite',
        'metadata': {
            'doc_id': doc_id,
            'signal_count': len(signals),
            'ttp_codes': list(all_ttps),
            'harm_domains': list(all_domains),
        }
    }


def store_pattern(pattern: Dict[str, Any], tenant_id: str, run_id: int) -> Optional[str]:
    """
    Store a detected pattern in the database.

    Returns pattern_id on success, None on failure.
    """
    pattern_id = str(uuid.uuid4())
    external_id = generate_external_id()
    pattern_code = f"PAT_{datetime.utcnow().strftime('%Y%m%d')}_{pattern_id[:8]}"

    # Compute pattern_hash
    pattern_hash = compute_pattern_hash(
        pattern_type=pattern['pattern_type'],
        description=pattern['description'],
        signal_ids=pattern['signal_ids']
    )

    try:
        with get_cursor() as cursor:
            # Check if pattern with same hash already exists
            cursor.execute(
                "SELECT id FROM patterns WHERE pattern_hash = %s",
                (pattern_hash,)
            )
            existing = cursor.fetchone()
            if existing:
                logger.debug(f"Pattern with hash {pattern_hash[:16]}... already exists")
                return existing['id']

            # Insert pattern
            cursor.execute(
                """
                INSERT INTO patterns (
                    id, external_id, pattern_code, tenant_id,
                    name, pattern_type, granularity,
                    state, maturity, created_by, pattern_hash, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', 'emerging', %s, %s, %s)
                RETURNING id
                """,
                (
                    pattern_id, external_id, pattern_code, tenant_id,
                    pattern['name'], pattern['pattern_type'],
                    pattern.get('granularity', 'cluster'),
                    'pattern_worker_v1', pattern_hash,
                    json.dumps(pattern.get('metadata', {}))
                )
            )

            # Record lineage
            cursor.execute(
                """
                INSERT INTO pattern_lineage (
                    pattern_id, event_type, rationale, performed_by
                ) VALUES (%s, 'created', %s, %s)
                """,
                (pattern_id, f"Auto-detected {pattern['pattern_type']} pattern", 'pattern_worker')
            )

            # Add signals to pattern membership
            for signal_id in pattern['signal_ids']:
                cursor.execute(
                    """
                    INSERT INTO pattern_membership (
                        pattern_id, signal_id, role, added_by
                    ) VALUES (%s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                    """,
                    (pattern_id, signal_id, 'member', 'pattern_worker')
                )

            logger.info(f"Created pattern {external_id} ({pattern['pattern_type']}) with {len(pattern['signal_ids'])} signals")
            return pattern_id

    except Exception as e:
        logger.error(f"Failed to store pattern: {e}")
        return None


def calculate_risk_score(pattern: Dict[str, Any], pattern_id: str) -> Optional[float]:
    """
    Calculate a simple risk score for a pattern.

    This is a basic implementation - production would use more sophisticated risk geometry.
    """
    score = 0.0
    metadata = pattern.get('metadata', {})

    # Base score from signal count
    signal_count = metadata.get('signal_count', len(pattern.get('signal_ids', [])))
    score += min(signal_count * 0.1, 0.5)  # Max 0.5 from signal count

    # Bonus for high-risk TTPs
    high_risk_ttps = {'PHYS', 'STALK', 'COERCE'}
    ttp_codes = metadata.get('ttp_codes', [])
    if metadata.get('ttp_code'):
        ttp_codes = [metadata['ttp_code']]
    for ttp in ttp_codes:
        if any(hr in ttp.upper() for hr in high_risk_ttps):
            score += 0.2

    # Bonus for multiple harm domains
    harm_domains = metadata.get('harm_domains', [])
    if metadata.get('harm_domain'):
        harm_domains = [metadata['harm_domain']]
    if len(harm_domains) >= 3:
        score += 0.2
    elif len(harm_domains) >= 2:
        score += 0.1

    # Cap at 1.0
    return min(score, 1.0)


def store_risk_score(pattern_id: str, score: float) -> bool:
    """Store risk score with hash for the pattern."""
    try:
        score_hash = hash_payload({
            'pattern_id': pattern_id,
            'score': score,
            'version': 'risk_v1'
        })

        with get_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO risk_scores (pattern_id, score, hash)
                VALUES (%s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                (pattern_id, score, score_hash)
            )
        return True
    except Exception as e:
        logger.error(f"Failed to store risk score: {e}")
        return False


def process_pattern_job(job: Job) -> bool:
    """
    Process a single pattern detection job.

    Returns True on success, False on failure.
    """
    doc_id = job.payload["doc_id"]
    run_id = job.payload["run_id"]

    logger.info(f"Processing pattern detection for doc_id={doc_id}, run_id={run_id}")

    try:
        # Get tenant ID
        tenant_id = get_default_tenant_id()

        # Update processing run to started
        with get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE processing_runs
                SET tool_name = 'pattern_worker_v1', started_at = NOW()
                WHERE run_id = %s
                """,
                (run_id,)
            )

        # Get signals for document
        signals = get_signals_for_doc(doc_id)
        logger.info(f"Found {len(signals)} signals for doc_id={doc_id}")

        if len(signals) < MIN_SIGNALS_FOR_PATTERN:
            logger.info(f"Not enough signals ({len(signals)}) to form patterns")
            with get_cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE processing_runs
                    SET finished_at = NOW(), success = TRUE,
                        error_message = %s
                    WHERE run_id = %s
                    """,
                    (f"Only {len(signals)} signals - minimum {MIN_SIGNALS_FOR_PATTERN} required", run_id)
                )

                cursor.execute(
                    """
                    INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                    VALUES (%s, 'PATTERN_BUILT', %s, %s)
                    """,
                    (doc_id, f"0 patterns detected ({len(signals)} signals insufficient)", run_id)
                )
            return True

        # Detect patterns
        all_patterns = []

        # 1. TTP cluster patterns
        ttp_patterns = detect_ttp_patterns(signals)
        all_patterns.extend(ttp_patterns)
        logger.info(f"Detected {len(ttp_patterns)} TTP cluster patterns")

        # 2. Harm domain patterns
        domain_patterns = detect_harm_domain_patterns(signals)
        all_patterns.extend(domain_patterns)
        logger.info(f"Detected {len(domain_patterns)} harm domain patterns")

        # 3. Target actor patterns
        actor_patterns = detect_target_actor_patterns(doc_id, signals)
        all_patterns.extend(actor_patterns)
        logger.info(f"Detected {len(actor_patterns)} target actor patterns")

        # 4. Document-level pattern
        doc_pattern = detect_document_pattern(doc_id, signals)
        if doc_pattern:
            all_patterns.append(doc_pattern)
            logger.info("Created document-level pattern")

        # Store patterns and calculate risk scores
        stored_count = 0
        risk_scores_count = 0
        for pattern in all_patterns:
            pattern_id = store_pattern(pattern, tenant_id, run_id)
            if pattern_id:
                stored_count += 1
                # Calculate and store risk score
                score = calculate_risk_score(pattern, pattern_id)
                if score is not None and store_risk_score(pattern_id, score):
                    risk_scores_count += 1

        # Update processing run to success
        with get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE processing_runs
                SET finished_at = NOW(), success = TRUE
                WHERE run_id = %s
                """,
                (run_id,)
            )

            # Add custody chain event
            cursor.execute(
                """
                INSERT INTO custody_chain (doc_id, event_type, event_details, related_run_id)
                VALUES (%s, 'PATTERN_BUILT', %s, %s)
                """,
                (
                    doc_id,
                    f"Created {stored_count} patterns with {risk_scores_count} risk scores from {len(signals)} signals",
                    run_id
                )
            )

        logger.info(f"Pattern detection complete for doc_id={doc_id}. Created {stored_count} patterns.")

        return True

    except Exception as e:
        logger.error(f"Pattern detection failed for doc_id={doc_id}: {e}")

        # Log to pipeline_failures table
        log_exception(
            doc_id=doc_id,
            phase='patterns',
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
                VALUES (%s, 'PATTERN_DETECTION_FAILED', %s, %s)
                """,
                (doc_id, f"Error: {str(e)[:500]}", run_id)
            )

        return False


def run_worker(poll_interval: int = 5):
    """
    Run the pattern detection worker loop.

    Args:
        poll_interval: Seconds to wait between queue polls
    """
    logger.info("Pattern worker starting...")

    job_queue = get_job_queue()

    while not _shutdown:
        try:
            # Blocking dequeue with timeout
            job = job_queue.dequeue_patterns(timeout=poll_interval)

            if job:
                success = process_pattern_job(job)

                if success:
                    job_queue.complete(QUEUE_PATTERNS, job.job_id)
                else:
                    job_queue.fail(QUEUE_PATTERNS, job, "Pattern detection failed")

        except Exception as e:
            logger.error(f"Worker error: {e}")
            time.sleep(poll_interval)

    logger.info("Pattern worker shutdown complete")


if __name__ == "__main__":
    run_worker()
