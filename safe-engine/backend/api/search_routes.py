"""
SAFE Intelligence Engine - Search API Routes

Provides search endpoints for signals, patterns, and documents.
Supports full-text search, filtering, and faceted results.
"""

import logging
from typing import Optional, List
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/search", tags=["search"])


class SearchResult(BaseModel):
    """Individual search result."""
    id: str
    external_id: str
    result_type: str  # signal, pattern, document
    title: str
    snippet: str
    score: float
    metadata: dict


class SearchResponse(BaseModel):
    """Search response with results and facets."""
    query: str
    total_count: int
    results: List[SearchResult]
    facets: dict
    page: int
    page_size: int


class SignalSearchResult(BaseModel):
    """Signal-specific search result."""
    external_id: str
    status: str
    content_snippet: str
    source_channel: Optional[str]
    harm_domains: List[str]
    ttp_codes: List[str]
    silo_codes: List[str]
    ingested_at: Optional[str]
    doc_id: Optional[int]


async def get_tenant_id() -> str:
    """Get default tenant ID."""
    try:
        return get_default_tenant_id()
    except Exception:
        raise HTTPException(status_code=500, detail="Could not determine tenant")


@router.get("/signals", response_model=dict)
async def search_signals(
    q: Optional[str] = Query(None, description="Full-text search query"),
    harm_domain: Optional[str] = Query(None, description="Filter by harm domain (physical, psychological, financial, etc.)"),
    ttp_code: Optional[str] = Query(None, description="Filter by TTP code (e.g., PHYS.STRANGULATION)"),
    silo_code: Optional[str] = Query(None, description="Filter by silo code (Q1-Q6)"),
    topic: Optional[str] = Query(None, description="Filter by topic code (e.g., NFS, COERCIVE_CONTROL, POST_SEP_ABUSE)"),
    enabling_system: Optional[str] = Query(None, description="Filter by enabling system code (e.g., GPS_TRACKING, SMART_HOME)"),
    status: Optional[str] = Query(None, description="Filter by signal status"),
    doc_id: Optional[int] = Query(None, description="Filter by source document ID"),
    actor_role: Optional[str] = Query(None, description="Filter by actor role (perpetrator, target, bystander, system)"),
    date_from: Optional[str] = Query(None, description="Filter by ingestion date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter by ingestion date (ISO format)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Results per page"),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Search signals with full-text search and filtering.

    Supports:
    - Full-text search on signal content
    - Filtering by harm domain, TTP, silo, topic, enabling system, status, document
    - Pagination
    - Faceted counts

    Example queries:
    - /search/signals?q=strangulation&harm_domain=physical
    - /search/signals?ttp_code=PHYS.STRANGULATION&silo_code=Q4
    - /search/signals?topic=NFS&enabling_system=GPS_TRACKING
    - /search/signals?doc_id=4&status=operational
    """
    try:
        offset = (page - 1) * page_size
        results = []
        total_count = 0

        with get_cursor() as cursor:
            # Build dynamic WHERE clause
            where_clauses = ["s.tenant_id = %s"]
            params = [tenant_id]

            # Full-text search
            if q:
                where_clauses.append("s.original_content ILIKE %s")
                params.append(f"%{q}%")

            # Status filter
            if status:
                where_clauses.append("s.status = %s")
                params.append(status)

            # Document filter
            if doc_id:
                where_clauses.append("s.doc_id = %s")
                params.append(doc_id)

            # Date range filters
            if date_from:
                where_clauses.append("s.ingested_at >= %s")
                params.append(date_from)
            if date_to:
                where_clauses.append("s.ingested_at <= %s")
                params.append(date_to)

            # Build base query
            where_sql = " AND ".join(where_clauses)

            # Get total count
            count_sql = f"""
                SELECT COUNT(DISTINCT s.id) as cnt
                FROM signals s
                LEFT JOIN signal_provenance sp ON s.id = sp.signal_id
                WHERE {where_sql}
            """
            cursor.execute(count_sql, params)
            total_count = cursor.fetchone()['cnt']

            # Get signals with metadata
            search_sql = f"""
                SELECT DISTINCT ON (s.id)
                    s.id,
                    s.external_id,
                    s.status,
                    s.original_content,
                    s.doc_id,
                    s.ingested_at,
                    sp.source_channel,
                    sp.source_metadata
                FROM signals s
                LEFT JOIN signal_provenance sp ON s.id = sp.signal_id
                WHERE {where_sql}
                ORDER BY s.id, s.ingested_at DESC
                LIMIT %s OFFSET %s
            """
            cursor.execute(search_sql, params + [page_size, offset])
            signal_rows = cursor.fetchall()

            # Process each signal
            for row in signal_rows:
                signal_id = row['id']

                # Get harm domains and actor role from provenance
                harm_domains = []
                actor_role_val = None
                if row.get('source_metadata'):
                    metadata = row['source_metadata']
                    if isinstance(metadata, str):
                        import json
                        metadata = json.loads(metadata)
                    harm_domains = metadata.get('harm_domains', [])
                    actor_role_val = metadata.get('actor_role')

                # Apply harm_domain filter
                if harm_domain and harm_domain not in harm_domains:
                    continue

                # Apply actor_role filter
                if actor_role and actor_role_val != actor_role:
                    continue

                # Get TTP codes for this signal
                cursor.execute("""
                    SELECT DISTINCT t.ttp_code
                    FROM behaviour_units bu
                    JOIN ttps t ON bu.ttp_id = t.id
                    WHERE bu.signal_id = %s
                """, (signal_id,))
                ttp_codes = [r['ttp_code'] for r in cursor.fetchall()]

                # Apply ttp_code filter
                if ttp_code and ttp_code not in ttp_codes:
                    continue

                # Get silo codes for this signal
                cursor.execute("""
                    SELECT DISTINCT silo_code
                    FROM silo_classifications
                    WHERE signal_id = %s
                """, (signal_id,))
                silo_codes = [r['silo_code'] for r in cursor.fetchall()]

                # Apply silo_code filter
                if silo_code and silo_code not in silo_codes:
                    continue

                # Get topic codes for this signal (Phase 11)
                cursor.execute("""
                    SELECT t.code
                    FROM signal_topics st
                    JOIN topics t ON st.topic_id = t.topic_id
                    WHERE st.signal_id = %s
                """, (signal_id,))
                topic_codes = [r['code'] for r in cursor.fetchall()]

                # Apply topic filter
                if topic and topic not in topic_codes:
                    continue

                # Get enabling system codes for this signal (Phase 11)
                cursor.execute("""
                    SELECT sys.code
                    FROM signal_systems ss
                    JOIN systems sys ON ss.system_id = sys.system_id
                    WHERE ss.signal_id = %s
                """, (signal_id,))
                system_codes = [r['code'] for r in cursor.fetchall()]

                # Apply enabling_system filter
                if enabling_system and enabling_system not in system_codes:
                    continue

                # Build result
                content = row.get('original_content', '')
                snippet = content[:200] + '...' if len(content) > 200 else content

                results.append({
                    'external_id': row['external_id'],
                    'status': row['status'],
                    'content_snippet': snippet,
                    'source_channel': row.get('source_channel'),
                    'harm_domains': harm_domains,
                    'ttp_codes': ttp_codes,
                    'silo_codes': silo_codes,
                    'topic_codes': topic_codes,          # Phase 11 topics
                    'system_codes': system_codes,        # Phase 11 enabling systems
                    'ingested_at': row['ingested_at'].isoformat() + 'Z' if row.get('ingested_at') else None,
                    'doc_id': row.get('doc_id'),
                })

            # Get facets (counts by category)
            facets = {}

            # Harm domain facets
            cursor.execute("""
                SELECT
                    jsonb_array_elements_text(
                        COALESCE(sp.source_metadata::jsonb->'harm_domains', '[]'::jsonb)
                    ) as domain,
                    COUNT(DISTINCT s.id) as count
                FROM signals s
                JOIN signal_provenance sp ON s.id = sp.signal_id
                WHERE s.tenant_id = %s AND sp.source_metadata IS NOT NULL
                GROUP BY domain
                ORDER BY count DESC
                LIMIT 10
            """, (tenant_id,))
            facets['harm_domains'] = {r['domain']: r['count'] for r in cursor.fetchall()}

            # Status facets
            cursor.execute("""
                SELECT status, COUNT(*) as count
                FROM signals
                WHERE tenant_id = %s
                GROUP BY status
            """, (tenant_id,))
            facets['status'] = {r['status']: r['count'] for r in cursor.fetchall()}

            # Silo facets
            cursor.execute("""
                SELECT sc.silo_code, COUNT(DISTINCT sc.signal_id) as count
                FROM silo_classifications sc
                JOIN signals s ON sc.signal_id = s.id
                WHERE s.tenant_id = %s
                GROUP BY sc.silo_code
                ORDER BY sc.silo_code
            """, (tenant_id,))
            facets['silos'] = {r['silo_code']: r['count'] for r in cursor.fetchall()}

            # TTP category facets
            cursor.execute("""
                SELECT t.harm_category, COUNT(DISTINCT bu.signal_id) as count
                FROM behaviour_units bu
                JOIN ttps t ON bu.ttp_id = t.id
                JOIN signals s ON bu.signal_id = s.id
                WHERE s.tenant_id = %s
                GROUP BY t.harm_category
                ORDER BY count DESC
                LIMIT 10
            """, (tenant_id,))
            facets['ttp_categories'] = {r['harm_category']: r['count'] for r in cursor.fetchall()}

            # Phase 11: Topic facets
            cursor.execute("""
                SELECT t.code, t.name, COUNT(DISTINCT st.signal_id) as count
                FROM signal_topics st
                JOIN topics t ON st.topic_id = t.topic_id
                JOIN signals s ON st.signal_id = s.id
                WHERE s.tenant_id = %s
                GROUP BY t.topic_id, t.code, t.name
                ORDER BY count DESC
            """, (tenant_id,))
            facets['topics'] = {r['code']: {'name': r['name'], 'count': r['count']} for r in cursor.fetchall()}

            # Phase 11: Enabling systems facets
            cursor.execute("""
                SELECT sys.code, sys.name, sys.category, COUNT(DISTINCT ss.signal_id) as count
                FROM signal_systems ss
                JOIN systems sys ON ss.system_id = sys.system_id
                JOIN signals s ON ss.signal_id = s.id
                WHERE s.tenant_id = %s
                GROUP BY sys.system_id, sys.code, sys.name, sys.category
                ORDER BY count DESC
            """, (tenant_id,))
            facets['enabling_systems'] = {r['code']: {'name': r['name'], 'category': r['category'], 'count': r['count']} for r in cursor.fetchall()}

        return {
            'query': q,
            'filters': {
                'harm_domain': harm_domain,
                'ttp_code': ttp_code,
                'silo_code': silo_code,
                'topic': topic,                 # Phase 11 topic filter
                'enabling_system': enabling_system,  # Phase 11 system filter
                'status': status,
                'doc_id': doc_id,
                'actor_role': actor_role,
            },
            'total_count': total_count,
            'results': results,
            'result_count': len(results),
            'facets': facets,
            'page': page,
            'page_size': page_size,
            'total_pages': (total_count + page_size - 1) // page_size if page_size > 0 else 0,
        }

    except Exception as e:
        logger.error(f"Signal search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/patterns", response_model=dict)
async def search_patterns(
    q: Optional[str] = Query(None, description="Search pattern name/description"),
    pattern_type: Optional[str] = Query(None, description="Filter by pattern type"),
    maturity: Optional[str] = Query(None, description="Filter by maturity (emerging, provisional, validated, settled)"),
    state: Optional[str] = Query(None, description="Filter by state (active, monitoring, deprecated)"),
    ttp_code: Optional[str] = Query(None, description="Filter by TTP code in pattern"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Search patterns with filtering.

    Example queries:
    - /search/patterns?pattern_type=ttp_cluster
    - /search/patterns?maturity=validated&state=active
    """
    try:
        offset = (page - 1) * page_size
        results = []

        with get_cursor() as cursor:
            # Build WHERE clause
            where_clauses = ["p.tenant_id = %s"]
            params = [tenant_id]

            if q:
                where_clauses.append("(p.name ILIKE %s OR p.pattern_code ILIKE %s)")
                params.extend([f"%{q}%", f"%{q}%"])

            if pattern_type:
                where_clauses.append("p.pattern_type = %s")
                params.append(pattern_type)

            if maturity:
                where_clauses.append("p.maturity = %s")
                params.append(maturity)

            if state:
                where_clauses.append("p.state = %s")
                params.append(state)

            where_sql = " AND ".join(where_clauses)

            # Get total count
            cursor.execute(f"""
                SELECT COUNT(*) as cnt FROM patterns p WHERE {where_sql}
            """, params)
            total_count = cursor.fetchone()['cnt']

            # Get patterns
            cursor.execute(f"""
                SELECT
                    p.id, p.external_id, p.pattern_code, p.name,
                    p.pattern_type, p.granularity, p.state, p.maturity,
                    p.created_at, p.metadata,
                    (SELECT COUNT(*) FROM pattern_membership pm WHERE pm.pattern_id = p.id AND pm.removed_at IS NULL) as signal_count
                FROM patterns p
                WHERE {where_sql}
                ORDER BY p.created_at DESC
                LIMIT %s OFFSET %s
            """, params + [page_size, offset])

            for row in cursor.fetchall():
                pattern_id = row['id']

                # Get TTP codes in this pattern
                cursor.execute("""
                    SELECT DISTINCT t.ttp_code
                    FROM pattern_membership pm
                    JOIN signals s ON pm.signal_id = s.id
                    JOIN behaviour_units bu ON bu.signal_id = s.id
                    JOIN ttps t ON bu.ttp_id = t.id
                    WHERE pm.pattern_id = %s AND pm.removed_at IS NULL
                    LIMIT 10
                """, (pattern_id,))
                pattern_ttps = [r['ttp_code'] for r in cursor.fetchall()]

                # Apply TTP filter
                if ttp_code and ttp_code not in pattern_ttps:
                    continue

                results.append({
                    'external_id': row['external_id'],
                    'pattern_code': row['pattern_code'],
                    'name': row['name'],
                    'pattern_type': row['pattern_type'],
                    'granularity': row['granularity'],
                    'state': row['state'],
                    'maturity': row['maturity'],
                    'signal_count': row['signal_count'],
                    'ttp_codes': pattern_ttps,
                    'created_at': row['created_at'].isoformat() + 'Z' if row.get('created_at') else None,
                    'metadata': row.get('metadata'),
                })

            # Get facets
            facets = {}

            cursor.execute("""
                SELECT pattern_type, COUNT(*) as count
                FROM patterns WHERE tenant_id = %s
                GROUP BY pattern_type
            """, (tenant_id,))
            facets['pattern_types'] = {r['pattern_type']: r['count'] for r in cursor.fetchall()}

            cursor.execute("""
                SELECT maturity, COUNT(*) as count
                FROM patterns WHERE tenant_id = %s
                GROUP BY maturity
            """, (tenant_id,))
            facets['maturity'] = {r['maturity']: r['count'] for r in cursor.fetchall()}

            cursor.execute("""
                SELECT state, COUNT(*) as count
                FROM patterns WHERE tenant_id = %s
                GROUP BY state
            """, (tenant_id,))
            facets['states'] = {r['state']: r['count'] for r in cursor.fetchall()}

        return {
            'query': q,
            'filters': {
                'pattern_type': pattern_type,
                'maturity': maturity,
                'state': state,
                'ttp_code': ttp_code,
            },
            'total_count': total_count,
            'results': results,
            'result_count': len(results),
            'facets': facets,
            'page': page,
            'page_size': page_size,
        }

    except Exception as e:
        logger.error(f"Pattern search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/documents", response_model=dict)
async def search_documents(
    q: Optional[str] = Query(None, description="Search in document metadata"),
    intel_type: Optional[str] = Query(None, description="Filter by intel type"),
    doc_type: Optional[str] = Query(None, description="Filter by document type"),
    jurisdiction: Optional[str] = Query(None, description="Filter by jurisdiction"),
    has_signals: Optional[bool] = Query(None, description="Filter by presence of signals"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """
    Search documents with filtering.

    Example queries:
    - /search/documents?intel_type=research
    - /search/documents?has_signals=true&jurisdiction=NSW
    """
    try:
        offset = (page - 1) * page_size
        results = []

        with get_cursor() as cursor:
            # Build WHERE clause
            where_clauses = ["1=1"]
            params = []

            if q:
                where_clauses.append("(d.external_ref ILIKE %s OR d.source_org ILIKE %s)")
                params.extend([f"%{q}%", f"%{q}%"])

            if intel_type:
                where_clauses.append("d.intel_type = %s")
                params.append(intel_type)

            if doc_type:
                where_clauses.append("d.doc_type = %s")
                params.append(doc_type)

            if jurisdiction:
                where_clauses.append("d.jurisdiction = %s")
                params.append(jurisdiction)

            where_sql = " AND ".join(where_clauses)

            # Get documents with counts
            having_clause = ""
            if has_signals is not None:
                if has_signals:
                    having_clause = "HAVING COUNT(s.id) > 0"
                else:
                    having_clause = "HAVING COUNT(s.id) = 0"

            cursor.execute(f"""
                SELECT
                    d.doc_id, d.external_ref, d.intel_type, d.doc_type,
                    d.jurisdiction, d.quality, d.source_org,
                    d.received_at,
                    COUNT(DISTINCT s.id) as signal_count,
                    COUNT(DISTINCT eu.event_unit_id) as event_unit_count,
                    COUNT(DISTINCT c.chunk_id) as chunk_count
                FROM documents d
                LEFT JOIN signals s ON s.doc_id = d.doc_id
                LEFT JOIN event_units eu ON eu.doc_id = d.doc_id
                LEFT JOIN chunks c ON c.doc_id = d.doc_id
                WHERE {where_sql}
                GROUP BY d.doc_id
                {having_clause}
                ORDER BY d.received_at DESC
                LIMIT %s OFFSET %s
            """, params + [page_size, offset])

            for row in cursor.fetchall():
                doc_id = row['doc_id']

                # Get processing status
                cursor.execute("""
                    SELECT phase, success, finished_at
                    FROM processing_runs
                    WHERE doc_id = %s
                    ORDER BY run_id DESC
                    LIMIT 1
                """, (doc_id,))
                last_run = cursor.fetchone()

                results.append({
                    'doc_id': doc_id,
                    'external_ref': row['external_ref'],
                    'intel_type': row['intel_type'],
                    'doc_type': row['doc_type'],
                    'jurisdiction': row['jurisdiction'],
                    'quality': row['quality'],
                    'source_org': row['source_org'],
                    'received_at': row['received_at'].isoformat() + 'Z' if row.get('received_at') else None,
                    'signal_count': row['signal_count'],
                    'event_unit_count': row['event_unit_count'],
                    'chunk_count': row['chunk_count'],
                    'last_phase': last_run['phase'] if last_run else None,
                    'processing_success': last_run['success'] if last_run else None,
                })

            # Get facets
            facets = {}

            cursor.execute("""
                SELECT intel_type, COUNT(*) as count
                FROM documents
                GROUP BY intel_type
            """)
            facets['intel_types'] = {r['intel_type']: r['count'] for r in cursor.fetchall()}

            cursor.execute("""
                SELECT doc_type, COUNT(*) as count
                FROM documents
                WHERE doc_type IS NOT NULL
                GROUP BY doc_type
            """)
            facets['doc_types'] = {r['doc_type']: r['count'] for r in cursor.fetchall() if r['doc_type']}

            cursor.execute("""
                SELECT jurisdiction, COUNT(*) as count
                FROM documents
                WHERE jurisdiction IS NOT NULL
                GROUP BY jurisdiction
            """)
            facets['jurisdictions'] = {r['jurisdiction']: r['count'] for r in cursor.fetchall() if r['jurisdiction']}

            # Total count
            cursor.execute(f"""
                SELECT COUNT(*) as cnt FROM documents d WHERE {where_sql}
            """, params)
            total_count = cursor.fetchone()['cnt']

        return {
            'query': q,
            'filters': {
                'intel_type': intel_type,
                'doc_type': doc_type,
                'jurisdiction': jurisdiction,
                'has_signals': has_signals,
            },
            'total_count': total_count,
            'results': results,
            'result_count': len(results),
            'facets': facets,
            'page': page,
            'page_size': page_size,
        }

    except Exception as e:
        logger.error(f"Document search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/ttps", response_model=dict)
async def search_ttps(
    q: Optional[str] = Query(None, description="Search TTP name/description"),
    harm_category: Optional[str] = Query(None, description="Filter by harm category"),
    mechanism: Optional[str] = Query(None, description="Filter by mechanism"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
):
    """
    Search TTPs with filtering.

    Example queries:
    - /search/ttps?q=strangulation
    - /search/ttps?harm_category=physical_violence
    """
    try:
        offset = (page - 1) * page_size
        results = []

        with get_cursor() as cursor:
            # Build WHERE clause
            where_clauses = ["1=1"]
            params = []

            if q:
                where_clauses.append("(t.name ILIKE %s OR t.description ILIKE %s OR t.ttp_code ILIKE %s)")
                params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])

            if harm_category:
                where_clauses.append("t.harm_category = %s")
                params.append(harm_category)

            if mechanism:
                where_clauses.append("t.mechanism = %s")
                params.append(mechanism)

            where_sql = " AND ".join(where_clauses)

            # Get total count
            cursor.execute(f"""
                SELECT COUNT(*) as cnt FROM ttps t WHERE {where_sql}
            """, params)
            total_count = cursor.fetchone()['cnt']

            # Get TTPs with usage counts
            cursor.execute(f"""
                SELECT
                    t.id, t.external_id, t.ttp_code, t.name, t.description,
                    t.harm_category, t.mechanism, t.medium, t.stage,
                    t.approval_status,
                    COUNT(DISTINCT bu.signal_id) as signal_count
                FROM ttps t
                LEFT JOIN behaviour_units bu ON bu.ttp_id = t.id
                WHERE {where_sql}
                GROUP BY t.id
                ORDER BY t.harm_category, t.ttp_code
                LIMIT %s OFFSET %s
            """, params + [page_size, offset])

            for row in cursor.fetchall():
                results.append({
                    'external_id': row['external_id'],
                    'ttp_code': row['ttp_code'],
                    'name': row['name'],
                    'description': row['description'],
                    'harm_category': row['harm_category'],
                    'mechanism': row['mechanism'],
                    'medium': row['medium'],
                    'stage': row['stage'],
                    'approval_status': row['approval_status'],
                    'signal_count': row['signal_count'],
                })

            # Get facets
            facets = {}

            cursor.execute("""
                SELECT harm_category, COUNT(*) as count
                FROM ttps
                GROUP BY harm_category
                ORDER BY harm_category
            """)
            facets['harm_categories'] = {r['harm_category']: r['count'] for r in cursor.fetchall()}

            cursor.execute("""
                SELECT mechanism, COUNT(*) as count
                FROM ttps
                GROUP BY mechanism
                ORDER BY count DESC
                LIMIT 10
            """)
            facets['mechanisms'] = {r['mechanism']: r['count'] for r in cursor.fetchall()}

        return {
            'query': q,
            'filters': {
                'harm_category': harm_category,
                'mechanism': mechanism,
            },
            'total_count': total_count,
            'results': results,
            'result_count': len(results),
            'facets': facets,
            'page': page,
            'page_size': page_size,
        }

    except Exception as e:
        logger.error(f"TTP search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")
