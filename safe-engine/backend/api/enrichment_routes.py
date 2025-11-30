"""
SAFE Semantic Enrichment API Routes
Phase 11: Topics and Enabling Systems for analyst-grade signal tagging

Topics = Thematic categories (NFS, Coercive Control, Post-Separation Abuse, etc.)
Enabling Systems = Technologies/services perpetrators abuse (PayID, smart home devices, etc.)

Constitutional Requirements:
- Article 4: Survivor priority - enrichment must support survivor safety decisions
- Article 5: Source preservation - all enrichment changes logged with provenance
"""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/enrichment", tags=["Semantic Enrichment"])


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class TopicResponse(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    status: str = "active"


class EnablingSystemResponse(BaseModel):
    code: str
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    status: str = "active"


class SignalTopicCreate(BaseModel):
    topic_code: str = Field(..., description="Topic code (e.g., 'NFS', 'COERCIVE_CONTROL')")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score 0-1")
    source: str = Field(default="manual", description="'auto' or 'manual'")


class SignalSystemCreate(BaseModel):
    system_code: str = Field(..., description="System code (e.g., 'PAYID', 'SMART_HOME')")
    role: Optional[str] = Field(None, description="Role: 'enabling', 'facilitating', 'targeted'")
    notes: Optional[str] = Field(None, description="Additional notes")
    source: str = Field(default="manual", description="'auto' or 'manual'")


class EnrichmentResponse(BaseModel):
    topics: List[dict]
    systems: List[dict]


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    try:
        return get_default_tenant_id()
    except Exception:
        return "default"


# ============================================================================
# TOPIC ENDPOINTS
# ============================================================================

@router.get("/topics", response_model=dict)
async def list_topics(
    status: Optional[str] = Query(default=None, description="Filter by status (active/inactive)"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    List all available topics for signal enrichment.

    Topics are thematic categories that describe the nature of abuse patterns:
    - NFS (Non-Fatal Strangulation)
    - COERCIVE_CONTROL
    - POST_SEP_ABUSE (Post-Separation Abuse)
    - TECH_MONITORING
    - etc.
    """
    try:
        with get_cursor() as cursor:
            query = "SELECT topic_id, code, name, description, status, created_at FROM topics"
            params = []

            if status:
                query += " WHERE status = %s"
                params.append(status)
            else:
                query += " WHERE status = 'active'"

            query += " ORDER BY name"

            cursor.execute(query, params)
            topics = cursor.fetchall()

        return {
            "topics": [
                {
                    "topic_id": t['topic_id'],
                    "code": t['code'],
                    "name": t['name'],
                    "description": t.get('description'),
                    "status": t['status'],
                    "created_at": t['created_at'].isoformat() + 'Z' if t['created_at'] else None
                }
                for t in topics
            ],
            "count": len(topics),
            "phase": "11",
            "type": "semantic_enrichment"
        }

    except Exception as e:
        logger.error(f"Failed to list topics: {e}")
        return {
            "topics": [],
            "count": 0,
            "error": str(e)
        }


# ============================================================================
# ENABLING SYSTEMS ENDPOINTS
# ============================================================================

@router.get("/enabling-systems", response_model=dict)
async def list_enabling_systems(
    category: Optional[str] = Query(default=None, description="Filter by category (financial, technology, etc.)"),
    status: Optional[str] = Query(default=None, description="Filter by status (active/inactive)"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    List all available enabling systems for signal enrichment.

    Enabling systems are technologies/services perpetrators abuse:
    - PAYID (financial)
    - SMART_HOME (technology)
    - GPS_TRACKING (technology)
    - FAMILY_COURT (legal)
    - etc.

    These differ from Q5 Silo systems (institutional systems that fail victims).
    """
    try:
        with get_cursor() as cursor:
            query = """
                SELECT system_id, code, name, category, description, status, created_at
                FROM systems
            """
            params = []
            where_clauses = []

            if status:
                where_clauses.append("status = %s")
                params.append(status)
            else:
                where_clauses.append("status = 'active'")

            if category:
                where_clauses.append("category = %s")
                params.append(category)

            if where_clauses:
                query += " WHERE " + " AND ".join(where_clauses)

            query += " ORDER BY category, name"

            cursor.execute(query, params)
            systems = cursor.fetchall()

        # Group by category
        categories = {}
        for s in systems:
            cat = s.get('category') or 'other'
            if cat not in categories:
                categories[cat] = []
            categories[cat].append({
                "system_id": s['system_id'],
                "code": s['code'],
                "name": s['name'],
                "description": s.get('description'),
                "status": s['status']
            })

        return {
            "systems": [
                {
                    "system_id": s['system_id'],
                    "code": s['code'],
                    "name": s['name'],
                    "category": s.get('category'),
                    "description": s.get('description'),
                    "status": s['status'],
                    "created_at": s['created_at'].isoformat() + 'Z' if s['created_at'] else None
                }
                for s in systems
            ],
            "by_category": categories,
            "count": len(systems),
            "phase": "11",
            "type": "semantic_enrichment"
        }

    except Exception as e:
        logger.error(f"Failed to list enabling systems: {e}")
        return {
            "systems": [],
            "by_category": {},
            "count": 0,
            "error": str(e)
        }


# ============================================================================
# SIGNAL ENRICHMENT ENDPOINTS
# ============================================================================

@router.get("/signals/{signal_id}", response_model=dict)
async def get_signal_enrichment(
    signal_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get all topics and enabling systems tagged to a signal.

    Returns the full enrichment layer for analyst review.
    """
    try:
        with get_cursor() as cursor:
            # Verify signal exists
            cursor.execute(
                "SELECT id FROM signals WHERE id::text = %s OR external_id = %s",
                (signal_id, signal_id)
            )
            signal = cursor.fetchone()
            if not signal:
                raise HTTPException(status_code=404, detail="Signal not found")

            signal_uuid = signal['id']

            # Get topics
            cursor.execute("""
                SELECT st.id, t.code, t.name, t.description,
                       st.confidence, st.source, st.created_at
                FROM signal_topics st
                JOIN topics t ON st.topic_id = t.topic_id
                WHERE st.signal_id = %s
                ORDER BY st.confidence DESC NULLS LAST, t.name
            """, (signal_uuid,))
            topics = cursor.fetchall()

            # Get enabling systems
            cursor.execute("""
                SELECT ss.id, s.code, s.name, s.category, s.description,
                       ss.role, ss.notes, ss.source, ss.created_at
                FROM signal_systems ss
                JOIN systems s ON ss.system_id = s.system_id
                WHERE ss.signal_id = %s
                ORDER BY s.category, s.name
            """, (signal_uuid,))
            systems = cursor.fetchall()

        return {
            "signal_id": signal_id,
            "topics": [
                {
                    "link_id": t['id'],
                    "code": t['code'],
                    "name": t['name'],
                    "description": t.get('description'),
                    "confidence": float(t['confidence']) if t['confidence'] else None,
                    "source": t['source'],
                    "tagged_at": t['created_at'].isoformat() + 'Z' if t['created_at'] else None
                }
                for t in topics
            ],
            "systems": [
                {
                    "link_id": s['id'],
                    "code": s['code'],
                    "name": s['name'],
                    "category": s.get('category'),
                    "description": s.get('description'),
                    "role": s.get('role'),
                    "notes": s.get('notes'),
                    "source": s['source'],
                    "tagged_at": s['created_at'].isoformat() + 'Z' if s['created_at'] else None
                }
                for s in systems
            ],
            "topic_count": len(topics),
            "system_count": len(systems),
            "phase": "11"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get signal enrichment: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get enrichment: {str(e)}")


@router.post("/signals/{signal_id}/topics", response_model=dict)
async def add_signal_topic(
    signal_id: str,
    topic: SignalTopicCreate,
    x_user_id: Optional[str] = Header(None, description="User ID for audit trail"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Add a topic tag to a signal.

    Constitutional Requirement (Article 5):
    - Logs created_by and source for full provenance
    """
    try:
        with get_cursor() as cursor:
            # Get signal UUID
            cursor.execute(
                "SELECT id FROM signals WHERE id::text = %s OR external_id = %s",
                (signal_id, signal_id)
            )
            signal = cursor.fetchone()
            if not signal:
                raise HTTPException(status_code=404, detail="Signal not found")

            signal_uuid = signal['id']

            # Get topic ID
            cursor.execute(
                "SELECT topic_id FROM topics WHERE code = %s",
                (topic.topic_code,)
            )
            topic_row = cursor.fetchone()
            if not topic_row:
                raise HTTPException(status_code=404, detail=f"Topic '{topic.topic_code}' not found")

            # Insert link (will fail on duplicate)
            try:
                cursor.execute("""
                    INSERT INTO signal_topics (signal_id, topic_id, confidence, source, created_by)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id, created_at
                """, (
                    signal_uuid,
                    topic_row['topic_id'],
                    topic.confidence,
                    topic.source,
                    int(x_user_id) if x_user_id and x_user_id.isdigit() else None
                ))
                result = cursor.fetchone()
            except Exception as e:
                if 'unique constraint' in str(e).lower() or 'duplicate key' in str(e).lower():
                    raise HTTPException(
                        status_code=409,
                        detail=f"Topic '{topic.topic_code}' already tagged to this signal"
                    )
                raise

        logger.info(f"Tagged signal {signal_id} with topic {topic.topic_code} (source={topic.source})")

        return {
            "status": "created",
            "signal_id": signal_id,
            "topic_code": topic.topic_code,
            "link_id": result['id'],
            "source": topic.source,
            "created_at": result['created_at'].isoformat() + 'Z' if result['created_at'] else None,
            "provenance": {
                "created_by": x_user_id,
                "source": topic.source
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to add topic to signal: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to add topic: {str(e)}")


@router.delete("/signals/{signal_id}/topics/{topic_code}", response_model=dict)
async def remove_signal_topic(
    signal_id: str,
    topic_code: str,
    x_user_id: Optional[str] = Header(None, description="User ID for audit trail"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Remove a topic tag from a signal.

    Constitutional Requirement (Article 5):
    - Deletion is logged for audit purposes
    """
    try:
        with get_cursor() as cursor:
            # Get signal UUID
            cursor.execute(
                "SELECT id FROM signals WHERE id::text = %s OR external_id = %s",
                (signal_id, signal_id)
            )
            signal = cursor.fetchone()
            if not signal:
                raise HTTPException(status_code=404, detail="Signal not found")

            signal_uuid = signal['id']

            # Get topic ID
            cursor.execute(
                "SELECT topic_id FROM topics WHERE code = %s",
                (topic_code,)
            )
            topic = cursor.fetchone()
            if not topic:
                raise HTTPException(status_code=404, detail=f"Topic '{topic_code}' not found")

            # Delete link
            cursor.execute("""
                DELETE FROM signal_topics
                WHERE signal_id = %s AND topic_id = %s
                RETURNING id
            """, (signal_uuid, topic['topic_id']))

            result = cursor.fetchone()
            if not result:
                raise HTTPException(
                    status_code=404,
                    detail=f"Topic '{topic_code}' was not tagged to this signal"
                )

        logger.info(f"Removed topic {topic_code} from signal {signal_id} (by user={x_user_id})")

        return {
            "status": "deleted",
            "signal_id": signal_id,
            "topic_code": topic_code,
            "removed_by": x_user_id
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to remove topic from signal: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to remove topic: {str(e)}")


@router.post("/signals/{signal_id}/systems", response_model=dict)
async def add_signal_system(
    signal_id: str,
    system: SignalSystemCreate,
    x_user_id: Optional[str] = Header(None, description="User ID for audit trail"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Add an enabling system tag to a signal.

    Roles:
    - 'enabling': System enabled the abuse (e.g., PayID for financial tracking)
    - 'facilitating': System was used to facilitate abuse (e.g., smart speakers for surveillance)
    - 'targeted': System was specifically targeted (e.g., changing passwords)

    Constitutional Requirement (Article 5):
    - Logs created_by and source for full provenance
    """
    try:
        with get_cursor() as cursor:
            # Get signal UUID
            cursor.execute(
                "SELECT id FROM signals WHERE id::text = %s OR external_id = %s",
                (signal_id, signal_id)
            )
            signal = cursor.fetchone()
            if not signal:
                raise HTTPException(status_code=404, detail="Signal not found")

            signal_uuid = signal['id']

            # Get system ID
            cursor.execute(
                "SELECT system_id FROM systems WHERE code = %s",
                (system.system_code,)
            )
            system_row = cursor.fetchone()
            if not system_row:
                raise HTTPException(status_code=404, detail=f"System '{system.system_code}' not found")

            # Insert link
            try:
                cursor.execute("""
                    INSERT INTO signal_systems (signal_id, system_id, role, notes, source, created_by)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id, created_at
                """, (
                    signal_uuid,
                    system_row['system_id'],
                    system.role,
                    system.notes,
                    system.source,
                    int(x_user_id) if x_user_id and x_user_id.isdigit() else None
                ))
                result = cursor.fetchone()
            except Exception as e:
                if 'unique constraint' in str(e).lower() or 'duplicate key' in str(e).lower():
                    raise HTTPException(
                        status_code=409,
                        detail=f"System '{system.system_code}' already tagged to this signal"
                    )
                raise

        logger.info(f"Tagged signal {signal_id} with system {system.system_code} (role={system.role}, source={system.source})")

        return {
            "status": "created",
            "signal_id": signal_id,
            "system_code": system.system_code,
            "role": system.role,
            "link_id": result['id'],
            "source": system.source,
            "created_at": result['created_at'].isoformat() + 'Z' if result['created_at'] else None,
            "provenance": {
                "created_by": x_user_id,
                "source": system.source
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to add system to signal: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to add system: {str(e)}")


@router.delete("/signals/{signal_id}/systems/{system_code}", response_model=dict)
async def remove_signal_system(
    signal_id: str,
    system_code: str,
    x_user_id: Optional[str] = Header(None, description="User ID for audit trail"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Remove an enabling system tag from a signal.

    Constitutional Requirement (Article 5):
    - Deletion is logged for audit purposes
    """
    try:
        with get_cursor() as cursor:
            # Get signal UUID
            cursor.execute(
                "SELECT id FROM signals WHERE id::text = %s OR external_id = %s",
                (signal_id, signal_id)
            )
            signal = cursor.fetchone()
            if not signal:
                raise HTTPException(status_code=404, detail="Signal not found")

            signal_uuid = signal['id']

            # Get system ID
            cursor.execute(
                "SELECT system_id FROM systems WHERE code = %s",
                (system_code,)
            )
            system = cursor.fetchone()
            if not system:
                raise HTTPException(status_code=404, detail=f"System '{system_code}' not found")

            # Delete link
            cursor.execute("""
                DELETE FROM signal_systems
                WHERE signal_id = %s AND system_id = %s
                RETURNING id
            """, (signal_uuid, system['system_id']))

            result = cursor.fetchone()
            if not result:
                raise HTTPException(
                    status_code=404,
                    detail=f"System '{system_code}' was not tagged to this signal"
                )

        logger.info(f"Removed system {system_code} from signal {signal_id} (by user={x_user_id})")

        return {
            "status": "deleted",
            "signal_id": signal_id,
            "system_code": system_code,
            "removed_by": x_user_id
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to remove system from signal: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to remove system: {str(e)}")


# ============================================================================
# BULK/SUGGEST ENDPOINTS
# ============================================================================

@router.post("/signals/{signal_id}/suggest", response_model=dict)
async def suggest_enrichment(
    signal_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Suggest topics and enabling systems for a signal based on content analysis.

    Uses keyword matching and pattern detection to suggest enrichments.
    Does NOT auto-apply - returns suggestions for analyst review.

    This is the auto-tagger entry point per Phase 11.4.
    """
    try:
        with get_cursor() as cursor:
            # Get signal content
            cursor.execute("""
                SELECT id, original_content, external_id
                FROM signals
                WHERE id::text = %s OR external_id = %s
            """, (signal_id, signal_id))
            signal = cursor.fetchone()

            if not signal:
                raise HTTPException(status_code=404, detail="Signal not found")

            content = (signal.get('original_content') or '').lower()

            # Get all active topics and systems
            cursor.execute("SELECT topic_id, code, name FROM topics WHERE status = 'active'")
            topics = cursor.fetchall()

            cursor.execute("SELECT system_id, code, name, category FROM systems WHERE status = 'active'")
            systems = cursor.fetchall()

        # Keyword-based topic suggestions
        topic_keywords = {
            'NFS': ['strangle', 'strangled', 'strangulation', 'choke', 'choking', 'choked', 'neck', 'throat', 'breathing'],
            'POST_SEP_ABUSE': ['separation', 'separated', 'after leaving', 'left him', 'left her', 'divorce', 'post-separation'],
            'TECH_MONITORING': ['track', 'tracking', 'monitor', 'monitoring', 'spy', 'spyware', 'stalkerware', 'location'],
            'FIN_STRANGULATION': ['financial', 'money', 'bank', 'account', 'spending', 'allowance', 'bills', 'centrelink'],
            'ISOLATION': ['isolate', 'isolated', 'cut off', 'friends', 'family', 'alone', 'no contact'],
            'FAMILY_COURT_WEAPONISATION': ['family court', 'custody', 'parenting order', 'access', 'children used'],
            'THREATS_TO_CHILDREN': ['children', 'kids', 'threaten', 'hurt the kids', 'take the kids'],
            'STALKING': ['stalk', 'stalking', 'follow', 'following', 'watching', 'appearing'],
            'DIGITAL_IMPERSONATION': ['fake account', 'pretend', 'impersonate', 'posing as'],
            'TECH_WEAPONISATION': ['smart home', 'smart speaker', 'alexa', 'google home', 'thermostat', 'lock', 'camera'],
            'SERVICE_INTERFERENCE': ['centrelink', 'mygov', 'cancel', 'cancelled', 'stopped payments'],
            'COERCIVE_CONTROL': ['control', 'controlling', 'permission', 'allowed', 'rules', 'must', 'obey']
        }

        suggested_topics = []
        for topic in topics:
            keywords = topic_keywords.get(topic['code'], [])
            matches = sum(1 for kw in keywords if kw in content)
            if matches > 0:
                confidence = min(0.9, 0.3 + (matches * 0.15))
                suggested_topics.append({
                    "code": topic['code'],
                    "name": topic['name'],
                    "confidence": round(confidence, 2),
                    "match_count": matches,
                    "matched_keywords": [kw for kw in keywords if kw in content]
                })

        # Keyword-based system suggestions
        system_keywords = {
            'PAYID': ['payid', 'pay id', 'bank transfer', 'osko'],
            'BANK_APP': ['banking app', 'bank app', 'westpac', 'commbank', 'nab', 'anz'],
            'FAMILY_COURT': ['family court', 'parenting order', 'custody order'],
            'POLICE': ['police', 'cops', 'reported to police', 'avo', 'dvo'],
            'CENTRELINK': ['centrelink', 'welfare', 'payment'],
            'MYGOV': ['mygov', 'my gov'],
            'SOCIAL_MEDIA': ['facebook', 'instagram', 'twitter', 'tiktok', 'social media'],
            'EMAIL': ['email', 'gmail', 'outlook'],
            'SMART_HOME': ['smart home', 'alexa', 'google home', 'ring', 'nest', 'smart lock', 'smart camera'],
            'GPS_TRACKING': ['gps', 'tracker', 'airtag', 'tile', 'location tracking', 'find my'],
            'MESSAGING_APP': ['whatsapp', 'signal', 'telegram', 'messenger', 'text message'],
            'DATING_APP': ['tinder', 'bumble', 'hinge', 'dating app'],
            'HEALTHCARE': ['hospital', 'doctor', 'gp', 'medical', 'mental health']
        }

        suggested_systems = []
        for system in systems:
            keywords = system_keywords.get(system['code'], [])
            matches = sum(1 for kw in keywords if kw in content)
            if matches > 0:
                confidence = min(0.9, 0.3 + (matches * 0.2))
                suggested_systems.append({
                    "code": system['code'],
                    "name": system['name'],
                    "category": system.get('category'),
                    "confidence": round(confidence, 2),
                    "match_count": matches,
                    "matched_keywords": [kw for kw in keywords if kw in content]
                })

        # Sort by confidence
        suggested_topics.sort(key=lambda x: x['confidence'], reverse=True)
        suggested_systems.sort(key=lambda x: x['confidence'], reverse=True)

        return {
            "signal_id": signal_id,
            "suggested_topics": suggested_topics[:5],  # Top 5
            "suggested_systems": suggested_systems[:5],  # Top 5
            "total_topic_suggestions": len(suggested_topics),
            "total_system_suggestions": len(suggested_systems),
            "note": "Suggestions based on keyword analysis. Apply via POST endpoints.",
            "phase": "11"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to suggest enrichment: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to suggest enrichment: {str(e)}")


@router.post("/signals/{signal_id}/apply-suggestions", response_model=dict)
async def apply_suggestions(
    signal_id: str,
    topic_codes: List[str] = Query(default=[], description="Topic codes to apply"),
    system_codes: List[str] = Query(default=[], description="System codes to apply"),
    x_user_id: Optional[str] = Header(None, description="User ID for audit trail"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Apply selected suggestions to a signal.

    This is a convenience endpoint to apply multiple enrichments at once.
    All applied enrichments are marked as source='auto' with analyst confirmation.
    """
    try:
        applied_topics = []
        applied_systems = []
        errors = []

        with get_cursor() as cursor:
            # Get signal UUID
            cursor.execute(
                "SELECT id FROM signals WHERE id::text = %s OR external_id = %s",
                (signal_id, signal_id)
            )
            signal = cursor.fetchone()
            if not signal:
                raise HTTPException(status_code=404, detail="Signal not found")

            signal_uuid = signal['id']

            # Apply topics
            for topic_code in topic_codes:
                try:
                    cursor.execute("SELECT topic_id FROM topics WHERE code = %s", (topic_code,))
                    topic = cursor.fetchone()
                    if topic:
                        cursor.execute("""
                            INSERT INTO signal_topics (signal_id, topic_id, source, created_by)
                            VALUES (%s, %s, 'auto', %s)
                            ON CONFLICT (signal_id, topic_id) DO NOTHING
                            RETURNING id
                        """, (
                            signal_uuid,
                            topic['topic_id'],
                            int(x_user_id) if x_user_id and x_user_id.isdigit() else None
                        ))
                        if cursor.fetchone():
                            applied_topics.append(topic_code)
                except Exception as e:
                    errors.append(f"Topic {topic_code}: {str(e)}")

            # Apply systems
            for system_code in system_codes:
                try:
                    cursor.execute("SELECT system_id FROM systems WHERE code = %s", (system_code,))
                    system = cursor.fetchone()
                    if system:
                        cursor.execute("""
                            INSERT INTO signal_systems (signal_id, system_id, source, created_by)
                            VALUES (%s, %s, 'auto', %s)
                            ON CONFLICT (signal_id, system_id) DO NOTHING
                            RETURNING id
                        """, (
                            signal_uuid,
                            system['system_id'],
                            int(x_user_id) if x_user_id and x_user_id.isdigit() else None
                        ))
                        if cursor.fetchone():
                            applied_systems.append(system_code)
                except Exception as e:
                    errors.append(f"System {system_code}: {str(e)}")

        logger.info(f"Applied enrichments to signal {signal_id}: topics={applied_topics}, systems={applied_systems}")

        return {
            "signal_id": signal_id,
            "applied_topics": applied_topics,
            "applied_systems": applied_systems,
            "skipped_topics": [t for t in topic_codes if t not in applied_topics],
            "skipped_systems": [s for s in system_codes if s not in applied_systems],
            "errors": errors if errors else None,
            "confirmed_by": x_user_id
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to apply suggestions: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to apply suggestions: {str(e)}")
