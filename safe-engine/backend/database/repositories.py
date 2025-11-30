"""
SAFE Constitutional AI - Database Repositories
Data access layer for all entities with constitutional compliance.
"""

import uuid
import hashlib
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
import json

from .connection import get_cursor, TenantContext, log_db_operation
from ..constitutional.enforcement import (
    article_8_preserve_contradictions,
    article_16_survivor_testimony_legitimate,
    audit_trail
)
from ..utils.hashing import compute_pattern_hash, hash_payload

logger = logging.getLogger(__name__)


def generate_external_id(prefix: str) -> str:
    """Generate a safe external ID (internal UUIDs never exposed)."""
    short_uuid = str(uuid.uuid4())[:12].replace('-', '')
    return f"{prefix}_{short_uuid}"


class SignalRepository:
    """Repository for signal operations."""

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.tenant_ctx = TenantContext(tenant_id)

    @log_db_operation("create_signal", constitutional_article="Module 4: Signal Governance")
    def create(self, content: str, source_channel: str,
               source_metadata: Optional[Dict] = None,
               subject_id: Optional[str] = None) -> Dict:
        """Create a new signal with provenance."""
        signal_id = str(uuid.uuid4())
        external_id = generate_external_id("sig")
        content_hash = hashlib.sha256(content.encode()).hexdigest()

        with self.tenant_ctx.get_cursor() as cursor:
            # Insert signal
            cursor.execute("""
                INSERT INTO signals (
                    id, external_id, tenant_id, original_content,
                    content_hash, subject_id, status
                ) VALUES (%s, %s, %s, %s, %s, %s, 'operational')
                RETURNING id, external_id, ingested_at
            """, (signal_id, external_id, self.tenant_id, content,
                  content_hash, subject_id))

            result = cursor.fetchone()

            # Insert provenance
            cursor.execute("""
                INSERT INTO signal_provenance (
                    signal_id, source_channel, source_metadata, trust_chain
                ) VALUES (%s, %s, %s, %s)
            """, (signal_id, source_channel,
                  json.dumps(source_metadata) if source_metadata else None,
                  'initial_ingestion'))

            return {
                'signal_id': result['id'],
                'external_id': result['external_id'],
                'ingested_at': result['ingested_at'].isoformat() + 'Z',
                'content_hash': content_hash,
                'status': 'operational'
            }

    def get_by_id(self, signal_id: str) -> Optional[Dict]:
        """Get signal by internal ID."""
        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                SELECT s.*, sp.source_channel, sp.source_metadata
                FROM signals s
                LEFT JOIN signal_provenance sp ON s.id = sp.signal_id
                WHERE s.id = %s AND s.tenant_id = %s
            """, (signal_id, self.tenant_id))

            return cursor.fetchone()

    def get_by_external_id(self, external_id: str) -> Optional[Dict]:
        """Get signal by external ID (API-safe)."""
        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                SELECT s.*, sp.source_channel, sp.source_metadata
                FROM signals s
                LEFT JOIN signal_provenance sp ON s.id = sp.signal_id
                WHERE s.external_id = %s AND s.tenant_id = %s
            """, (external_id, self.tenant_id))

            return cursor.fetchone()

    def list_active(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """List active signals (not superseded, not rejected)."""
        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                SELECT s.id, s.external_id, s.status, s.ingested_at,
                       sp.source_channel
                FROM signals s
                LEFT JOIN signal_provenance sp ON s.id = sp.signal_id
                WHERE s.tenant_id = %s
                  AND s.superseded_by IS NULL
                  AND s.status != 'rejected'
                ORDER BY s.ingested_at DESC
                LIMIT %s OFFSET %s
            """, (self.tenant_id, limit, offset))

            return cursor.fetchall()

    def update_status(self, signal_id: str, new_status: str,
                      reason: str, performed_by: str) -> bool:
        """Update signal status with lifecycle event."""
        with self.tenant_ctx.get_cursor() as cursor:
            # Get current status
            cursor.execute(
                "SELECT status FROM signals WHERE id = %s AND tenant_id = %s",
                (signal_id, self.tenant_id)
            )
            result = cursor.fetchone()
            if not result:
                return False

            old_status = result['status']

            # Update status
            cursor.execute("""
                UPDATE signals SET status = %s WHERE id = %s AND tenant_id = %s
            """, (new_status, signal_id, self.tenant_id))

            # Record lifecycle event
            cursor.execute("""
                INSERT INTO signal_lifecycle_events (
                    signal_id, event_type, old_status, new_status,
                    reason, performed_by
                ) VALUES (%s, 'status_change', %s, %s, %s, %s)
            """, (signal_id, old_status, new_status, reason, performed_by))

            return True


class SiloClassificationRepository:
    """Repository for silo classification operations."""

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.tenant_ctx = TenantContext(tenant_id)

    @log_db_operation("store_classification", constitutional_article="Module 2: Silo Constitutions")
    def store(self, signal_id: str, silo_code: str,
              classification_data: Dict) -> Dict:
        """Store a silo classification."""
        classification_id = str(uuid.uuid4())

        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO silo_classifications (
                    id, signal_id, silo_code, tenant_id,
                    domain_classification, confidence_band,
                    bias_notes, adversarial_notes, metadata,
                    classifier_version, classified_by
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (signal_id, silo_code, tenant_id)
                DO UPDATE SET
                    domain_classification = EXCLUDED.domain_classification,
                    confidence_band = EXCLUDED.confidence_band,
                    metadata = EXCLUDED.metadata,
                    classified_at = NOW()
                RETURNING id, classified_at
            """, (
                classification_id,
                signal_id,
                silo_code,
                self.tenant_id,
                classification_data.get('domain', classification_data.get('domain_classification', '')),
                classification_data.get('confidence', classification_data.get('confidence_band', 'MEDIUM')),
                classification_data.get('bias_notes'),
                classification_data.get('adversarial_notes'),
                json.dumps(classification_data.get('metadata', classification_data)),
                classification_data.get('classifier_version', '1.0'),
                classification_data.get('classified_by', 'system')
            ))

            result = cursor.fetchone()

            return {
                'classification_id': result['id'],
                'silo_code': silo_code,
                'classified_at': result['classified_at'].isoformat() + 'Z'
            }

    def get_for_signal(self, signal_id: str) -> Dict[str, Optional[Dict]]:
        """Get all silo classifications for a signal."""
        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                SELECT silo_code, domain_classification, confidence_band,
                       metadata, classified_at
                FROM silo_classifications
                WHERE signal_id = %s AND tenant_id = %s
            """, (signal_id, self.tenant_id))

            results = cursor.fetchall()

            # Build silo map
            classifications = {f'Q{i}': None for i in range(1, 7)}
            for row in results:
                classifications[row['silo_code']] = {
                    'domain_classification': row['domain_classification'],
                    'confidence': row['confidence_band'],
                    'metadata': row['metadata'],
                    'classified_at': row['classified_at'].isoformat() + 'Z'
                }

            return classifications


class PatternRepository:
    """Repository for pattern operations."""

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.tenant_ctx = TenantContext(tenant_id)

    @log_db_operation("create_pattern", constitutional_article="Module 5: Pattern Engine")
    def create(self, name: str, pattern_type: str,
               granularity: str = 'atomic',
               created_by: str = 'system',
               signal_ids: List[str] = None,
               description: str = None) -> Dict:
        """Create a new pattern with pattern_hash for tamper detection."""
        pattern_id = str(uuid.uuid4())
        external_id = generate_external_id("pat")
        pattern_code = f"PAT_{datetime.utcnow().strftime('%Y%m%d')}_{pattern_id[:8]}"

        # Compute pattern_hash based on definition
        pattern_hash = compute_pattern_hash(
            pattern_type=pattern_type,
            description=description or name,
            signal_ids=signal_ids or []
        )

        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO patterns (
                    id, external_id, pattern_code, tenant_id,
                    name, pattern_type, granularity,
                    state, maturity, created_by, pattern_hash
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', 'emerging', %s, %s)
                RETURNING id, external_id, pattern_code, created_at
            """, (pattern_id, external_id, pattern_code, self.tenant_id,
                  name, pattern_type, granularity, created_by, pattern_hash))

            result = cursor.fetchone()

            # Record lineage
            cursor.execute("""
                INSERT INTO pattern_lineage (
                    pattern_id, event_type, rationale, performed_by
                ) VALUES (%s, 'created', 'Initial pattern creation', %s)
            """, (pattern_id, created_by))

            return {
                'pattern_id': result['id'],
                'external_id': result['external_id'],
                'pattern_code': result['pattern_code'],
                'pattern_hash': pattern_hash,
                'created_at': result['created_at'].isoformat() + 'Z',
                'maturity': 'emerging'
            }

    def add_signal(self, pattern_id: str, signal_id: str,
                   role: str = 'primary', added_by: str = 'system') -> bool:
        """Add a signal to a pattern."""
        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO pattern_membership (
                    pattern_id, signal_id, role, added_by
                ) VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (pattern_id, signal_id, role, added_by))

            return cursor.rowcount > 0

    @article_8_preserve_contradictions
    def update_maturity(self, pattern_id: str, new_maturity: str,
                        rationale: str, updated_by: str) -> Dict:
        """Update pattern maturity level."""
        with self.tenant_ctx.get_cursor() as cursor:
            # Get current maturity
            cursor.execute(
                "SELECT maturity FROM patterns WHERE id = %s AND tenant_id = %s",
                (pattern_id, self.tenant_id)
            )
            result = cursor.fetchone()
            if not result:
                raise ValueError(f"Pattern {pattern_id} not found")

            old_maturity = result['maturity']

            # Update maturity
            cursor.execute("""
                UPDATE patterns SET maturity = %s WHERE id = %s AND tenant_id = %s
            """, (new_maturity, pattern_id, self.tenant_id))

            # Record version
            cursor.execute("""
                INSERT INTO entity_versions (
                    entity_type, entity_id, version_number, state_snapshot,
                    changed_by, change_reason
                ) VALUES (
                    'pattern', %s,
                    (SELECT COALESCE(MAX(version_number), 0) + 1
                     FROM entity_versions
                     WHERE entity_type = 'pattern' AND entity_id = %s),
                    %s, %s, %s
                )
            """, (pattern_id, pattern_id,
                  json.dumps({'maturity': new_maturity, 'old_maturity': old_maturity}),
                  updated_by, rationale))

            return {
                'pattern_id': pattern_id,
                'old_maturity': old_maturity,
                'new_maturity': new_maturity,
                'rationale': rationale
            }


class FusionStateRepository:
    """Repository for fusion state operations."""

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.tenant_ctx = TenantContext(tenant_id)

    @article_8_preserve_contradictions
    @log_db_operation("store_fusion_state", constitutional_article="Module 3: Fusion Layer")
    def store(self, pattern_id: str, fusion_data: Dict) -> Dict:
        """Store fusion state for a pattern."""
        fusion_id = str(uuid.uuid4())

        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO fusion_state (
                    id, pattern_id, tenant_id, maturity_stage,
                    contributing_silos, contradictions, gaps,
                    confidence_variance, updated_by
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (pattern_id)
                DO UPDATE SET
                    maturity_stage = EXCLUDED.maturity_stage,
                    contributing_silos = EXCLUDED.contributing_silos,
                    contradictions = EXCLUDED.contradictions,
                    gaps = EXCLUDED.gaps,
                    confidence_variance = EXCLUDED.confidence_variance,
                    updated_at = NOW()
                RETURNING id, updated_at
            """, (
                fusion_id,
                pattern_id,
                self.tenant_id,
                fusion_data.get('maturity', 'emerging'),
                fusion_data.get('participating_silos', []),
                json.dumps(fusion_data.get('contradictions', [])),
                fusion_data.get('gaps', []),
                json.dumps(fusion_data.get('confidence_variance', {})),
                fusion_data.get('updated_by', 'fusion_engine')
            ))

            result = cursor.fetchone()

            return {
                'fusion_id': result['id'],
                'updated_at': result['updated_at'].isoformat() + 'Z',
                'contradictions_preserved': len(fusion_data.get('contradictions', [])) > 0
            }

    @article_8_preserve_contradictions
    def store_contradiction(self, signal_id: Optional[str],
                           pattern_id: Optional[str],
                           contradiction_data: Dict) -> str:
        """Store a detected contradiction."""
        contradiction_id = str(uuid.uuid4())

        with self.tenant_ctx.get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO contradictions (
                    id, signal_id, pattern_id, contradiction_type,
                    silo_a, silo_b, description, severity,
                    detected_by, detection_rule, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                contradiction_id,
                signal_id,
                pattern_id,
                contradiction_data.get('type', 'confidence_disagreement'),
                contradiction_data.get('silo_a', ''),
                contradiction_data.get('silo_b', ''),
                contradiction_data.get('description', ''),
                contradiction_data.get('severity', 'MEDIUM'),
                contradiction_data.get('detected_by', 'fusion_engine'),
                contradiction_data.get('detection_rule'),
                json.dumps(contradiction_data.get('metadata', {}))
            ))

            return contradiction_id


class TTTRepository:
    """Repository for TTP (Tactics, Techniques, Procedures) operations."""

    def __init__(self, tenant_id: str = None):
        # TTPs are global (not tenant-scoped)
        self.tenant_id = tenant_id

    @log_db_operation("create_ttp", constitutional_article="Module 5: TTP Taxonomy")
    def create(self, ttp_code: str, name: str, description: str,
               harm_category: str, mechanism: str,
               medium: str = None, stage: str = None,
               approval_status: str = 'requires_review') -> Dict:
        """Create a new TTP entry."""
        ttp_id = str(uuid.uuid4())
        external_id = generate_external_id("ttp")

        with get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO ttps (
                    id, external_id, ttp_code, name, description,
                    harm_category, mechanism, medium, stage,
                    approval_status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (ttp_code) DO UPDATE SET
                    name = EXCLUDED.name,
                    description = EXCLUDED.description
                RETURNING id, external_id, created_at
            """, (ttp_id, external_id, ttp_code, name, description,
                  harm_category, mechanism, medium, stage, approval_status))

            result = cursor.fetchone()

            return {
                'ttp_id': result['id'],
                'external_id': result['external_id'],
                'ttp_code': ttp_code,
                'created_at': result['created_at'].isoformat() + 'Z'
            }

    def get_by_code(self, ttp_code: str) -> Optional[Dict]:
        """Get TTP by code."""
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT * FROM ttps WHERE ttp_code = %s
            """, (ttp_code,))

            return cursor.fetchone()

    def list_by_category(self, harm_category: str) -> List[Dict]:
        """List TTPs by harm category."""
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT id, external_id, ttp_code, name, mechanism, approval_status
                FROM ttps
                WHERE harm_category = %s
                ORDER BY ttp_code
            """, (harm_category,))

            return cursor.fetchall()


class AuditRepository:
    """Repository for immutable audit log."""

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id

    def log(self, action_type: str, entity_type: str, entity_id: str,
            user_id: str = None, before_state: Dict = None,
            after_state: Dict = None, constitutional_article: str = None,
            metadata: Dict = None):
        """Create an immutable audit log entry."""
        with get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO audit_log (
                    action_type, entity_type, entity_id,
                    user_id, tenant_id, before_state, after_state,
                    constitutional_article, metadata
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                action_type, entity_type, entity_id, user_id, self.tenant_id,
                json.dumps(before_state) if before_state else None,
                json.dumps(after_state) if after_state else None,
                constitutional_article,
                json.dumps(metadata) if metadata else None
            ))

    def get_entity_history(self, entity_type: str, entity_id: str,
                          limit: int = 100) -> List[Dict]:
        """Get audit history for an entity."""
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT * FROM audit_log
                WHERE entity_type = %s AND entity_id = %s AND tenant_id = %s
                ORDER BY timestamp DESC
                LIMIT %s
            """, (entity_type, entity_id, self.tenant_id, limit))

            return cursor.fetchall()
