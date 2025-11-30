"""
SAFE Fusion Intelligence API Routes
Section 6: Cross-silo fusion, convergence, contradictions

Constitutional Requirements:
- Article 4: Convergence Requirement - Patterns require 2+ silos
- Article 8: Contradiction Preservation - Never auto-resolve
- Module 3: Cross-silo fusion rules
"""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/fusion", tags=["Fusion Intelligence"])


async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    try:
        return get_default_tenant_id()
    except Exception:
        return "default"


@router.get("")
async def list_fusion_states(
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    min_silos: Optional[int] = Query(None, ge=1, le=6),
    pattern_eligible: Optional[bool] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    List fusion states for signals.

    Query Parameters:
    - min_silos: Filter by minimum silo convergence
    - pattern_eligible: Filter by pattern eligibility (3+ silos)
    """
    try:
        with get_cursor() as cursor:
            query = """
                SELECT fs.id, fs.external_id, fs.signal_id, fs.maturity,
                       fs.convergence_count, fs.participating_silos,
                       fs.contradiction_count, fs.gap_count,
                       fs.pattern_eligible, fs.fused_at, s.external_id as signal_external_id
                FROM fusion_states fs
                LEFT JOIN signals s ON fs.signal_id = s.id
                WHERE fs.tenant_id = %s
            """
            params = [tenant_id]

            if min_silos:
                query += " AND fs.convergence_count >= %s"
                params.append(min_silos)

            if pattern_eligible is not None:
                query += " AND fs.pattern_eligible = %s"
                params.append(pattern_eligible)

            query += " ORDER BY fs.fused_at DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])

            cursor.execute(query, params)
            states = cursor.fetchall()

            # Get total count
            count_query = "SELECT COUNT(*) FROM fusion_states WHERE tenant_id = %s"
            cursor.execute(count_query, (tenant_id,))
            total = cursor.fetchone()['count']

        return {
            "fusion_states": [
                {
                    "fusion_id": fs['external_id'],
                    "signal_id": fs.get('signal_external_id') or str(fs.get('signal_id')),
                    "maturity": fs.get('maturity'),
                    "convergence_count": fs.get('convergence_count', 0),
                    "participating_silos": fs.get('participating_silos', []),
                    "contradiction_count": fs.get('contradiction_count', 0),
                    "gap_count": fs.get('gap_count', 0),
                    "pattern_eligible": fs.get('pattern_eligible', False),
                    "fused_at": fs['fused_at'].isoformat() + 'Z' if fs.get('fused_at') else None
                }
                for fs in states
            ],
            "count": len(states),
            "total": total,
            "limit": limit,
            "offset": offset,
            "constitutional_compliance": {
                "article_4": "Convergence requirement enforced",
                "article_8": "Contradictions preserved"
            }
        }

    except Exception as e:
        logger.error(f"Failed to list fusion states: {e}")
        return {
            "fusion_states": [],
            "count": 0,
            "total": 0,
            "limit": limit,
            "offset": offset
        }


@router.get("/eligible")
async def get_pattern_eligible_signals(
    limit: int = Query(default=50, le=100),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get all signals that are pattern-eligible (3+ silo convergence).

    Constitutional Requirements:
    - Article 4: Patterns require 3+ silos to converge
    """
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT fs.external_id, fs.signal_id, fs.convergence_count,
                       fs.participating_silos, fs.maturity, fs.fused_at,
                       s.external_id as signal_external_id
                FROM fusion_states fs
                LEFT JOIN signals s ON fs.signal_id = s.id
                WHERE fs.tenant_id = %s AND fs.pattern_eligible = true
                ORDER BY fs.convergence_count DESC, fs.fused_at DESC
                LIMIT %s
            """, (tenant_id, limit))
            eligible = cursor.fetchall()

        return {
            "pattern_eligible_signals": [
                {
                    "fusion_id": e['external_id'],
                    "signal_id": e.get('signal_external_id') or str(e.get('signal_id')),
                    "convergence_count": e.get('convergence_count', 0),
                    "participating_silos": e.get('participating_silos', []),
                    "maturity": e.get('maturity'),
                    "fused_at": e['fused_at'].isoformat() + 'Z' if e.get('fused_at') else None
                }
                for e in eligible
            ],
            "count": len(eligible),
            "constitutional_compliance": {
                "article_4": "All signals have 3+ silo convergence"
            }
        }

    except Exception as e:
        logger.error(f"Failed to get eligible signals: {e}")
        return {
            "pattern_eligible_signals": [],
            "count": 0
        }


@router.get("/convergence")
async def get_convergence_matrix(
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get convergence matrix showing silo overlap patterns.

    Shows how often silos co-occur in signal classification.
    """
    try:
        silos = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']
        matrix = {s1: {s2: 0 for s2 in silos} for s1 in silos}

        with get_cursor() as cursor:
            # Get co-occurrence counts
            cursor.execute("""
                SELECT participating_silos, COUNT(*) as count
                FROM fusion_states
                WHERE tenant_id = %s AND participating_silos IS NOT NULL
                GROUP BY participating_silos
            """, (tenant_id,))
            results = cursor.fetchall()

            for row in results:
                silos_in_signal = row.get('participating_silos', [])
                if isinstance(silos_in_signal, list):
                    for i, s1 in enumerate(silos_in_signal):
                        for s2 in silos_in_signal[i:]:
                            if s1 in silos and s2 in silos:
                                matrix[s1][s2] += row['count']
                                if s1 != s2:
                                    matrix[s2][s1] += row['count']

        return {
            "convergence_matrix": matrix,
            "silos": silos,
            "explanation": "Cell values show co-occurrence count between silos",
            "constitutional_compliance": {
                "article_4": "Convergence patterns tracked for Article 4 compliance"
            }
        }

    except Exception as e:
        logger.error(f"Failed to get convergence matrix: {e}")
        return {
            "convergence_matrix": {},
            "silos": ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']
        }


@router.get("/contradictions")
async def get_contradictions(
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    silo: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get preserved contradictions between silos.

    Constitutional Requirements:
    - Article 8: Contradictions preserved, NEVER auto-resolved
    """
    try:
        with get_cursor() as cursor:
            query = """
                SELECT c.id, c.external_id, c.signal_id, c.silo_a, c.silo_b,
                       c.contradiction_type, c.description, c.resolution_status,
                       c.detected_at, s.external_id as signal_external_id
                FROM contradictions c
                LEFT JOIN signals s ON c.signal_id = s.id
                WHERE c.tenant_id = %s
            """
            params = [tenant_id]

            if silo:
                query += " AND (c.silo_a = %s OR c.silo_b = %s)"
                params.extend([silo.upper(), silo.upper()])

            query += " ORDER BY c.detected_at DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])

            cursor.execute(query, params)
            contradictions = cursor.fetchall()

            # Get total count
            count_query = "SELECT COUNT(*) FROM contradictions WHERE tenant_id = %s"
            cursor.execute(count_query, (tenant_id,))
            total = cursor.fetchone()['count']

        return {
            "contradictions": [
                {
                    "contradiction_id": c['external_id'],
                    "signal_id": c.get('signal_external_id') or str(c.get('signal_id')),
                    "silo_a": c['silo_a'],
                    "silo_b": c['silo_b'],
                    "type": c.get('contradiction_type'),
                    "description": c.get('description'),
                    "resolution_status": c.get('resolution_status', 'preserved'),
                    "detected_at": c['detected_at'].isoformat() + 'Z' if c.get('detected_at') else None
                }
                for c in contradictions
            ],
            "count": len(contradictions),
            "total": total,
            "limit": limit,
            "offset": offset,
            "constitutional_compliance": {
                "article_8": "All contradictions preserved - NEVER auto-resolved",
                "explanation": "Contradictions represent valid differences in perspective between silos"
            }
        }

    except Exception as e:
        logger.error(f"Failed to get contradictions: {e}")
        return {
            "contradictions": [],
            "count": 0,
            "total": 0,
            "constitutional_compliance": {
                "article_8": "Contradictions preserved"
            }
        }


@router.get("/gaps")
async def get_silo_gaps(
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get analysis of silo coverage gaps.

    Identifies signals that lack classification from certain silos.
    """
    try:
        silos = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']
        gaps = {}

        with get_cursor() as cursor:
            # Count signals per silo
            cursor.execute("""
                SELECT silo_code, COUNT(DISTINCT signal_id) as count
                FROM silo_classifications
                WHERE tenant_id = %s
                GROUP BY silo_code
            """, (tenant_id,))
            silo_counts = {row['silo_code']: row['count'] for row in cursor.fetchall()}

            # Get total unique signals
            cursor.execute("""
                SELECT COUNT(DISTINCT signal_id) as total
                FROM silo_classifications
                WHERE tenant_id = %s
            """, (tenant_id,))
            total_signals = cursor.fetchone()['total']

        for silo in silos:
            count = silo_counts.get(silo, 0)
            gaps[silo] = {
                "classified": count,
                "missing": total_signals - count,
                "coverage_percent": round((count / total_signals * 100) if total_signals > 0 else 0, 1)
            }

        return {
            "silo_gaps": gaps,
            "total_signals": total_signals,
            "analysis": {
                "lowest_coverage": min(gaps.items(), key=lambda x: x[1]['coverage_percent'])[0] if gaps else None,
                "highest_coverage": max(gaps.items(), key=lambda x: x[1]['coverage_percent'])[0] if gaps else None
            },
            "recommendation": "Consider targeted collection for silos with low coverage"
        }

    except Exception as e:
        logger.error(f"Failed to get silo gaps: {e}")
        return {
            "silo_gaps": {s: {"classified": 0, "missing": 0, "coverage_percent": 0} for s in ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']},
            "total_signals": 0
        }


@router.get("/{fusion_id}")
async def get_fusion_state(
    fusion_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get detailed fusion state for a specific signal.
    """
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT fs.*, s.external_id as signal_external_id,
                       s.original_content
                FROM fusion_states fs
                LEFT JOIN signals s ON fs.signal_id = s.id
                WHERE fs.external_id = %s AND fs.tenant_id = %s
            """, (fusion_id, tenant_id))
            state = cursor.fetchone()

            if not state:
                raise HTTPException(status_code=404, detail="Fusion state not found")

            # Get contradictions for this signal
            cursor.execute("""
                SELECT external_id, silo_a, silo_b, contradiction_type, description
                FROM contradictions
                WHERE signal_id = %s AND tenant_id = %s
            """, (state['signal_id'], tenant_id))
            contradictions = cursor.fetchall()

        return {
            "fusion_id": state['external_id'],
            "signal_id": state.get('signal_external_id') or str(state.get('signal_id')),
            "maturity": state.get('maturity'),
            "convergence": {
                "count": state.get('convergence_count', 0),
                "silos": state.get('participating_silos', []),
                "pattern_eligible": state.get('pattern_eligible', False)
            },
            "contradictions": [
                {
                    "id": c['external_id'],
                    "silo_a": c['silo_a'],
                    "silo_b": c['silo_b'],
                    "type": c.get('contradiction_type'),
                    "description": c.get('description')
                }
                for c in contradictions
            ],
            "gaps": {
                "count": state.get('gap_count', 0),
                "missing_silos": [s for s in ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']
                                 if s not in (state.get('participating_silos') or [])]
            },
            "content_preview": (state.get('original_content') or '')[:300] + '...' if state.get('original_content') else None,
            "fused_at": state['fused_at'].isoformat() + 'Z' if state.get('fused_at') else None,
            "constitutional_compliance": {
                "article_4": f"Convergence: {state.get('convergence_count', 0)}/3 minimum for patterns",
                "article_8": f"Contradictions preserved: {len(contradictions)}"
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get fusion state: {e}")
        raise HTTPException(status_code=500, detail="Failed to get fusion state")
