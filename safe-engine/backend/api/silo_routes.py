"""
SAFE Silo Dashboard API Routes
Section 5: Per-silo data views and statistics

Constitutional Requirements:
- Article 1: Silo Independence - Each silo processes independently
- Article 2: Equal Weight Default
- Article 3: Survivor Voice Priority (Q3 may be weighted higher)
"""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/silos", tags=["Silo Dashboards"])


# Silo definitions
SILO_INFO = {
    'Q1': {
        'name': 'Rigorous Evidence',
        'description': 'Academic research, systematic reviews, peer-reviewed studies',
        'color': 'rgb(59, 130, 246)',
        'source_types': ['peer_reviewed', 'systematic_review', 'meta_analysis', 'rct'],
        'module': 'Module 2.1'
    },
    'Q2': {
        'name': 'Public Discourse',
        'description': 'News reports, public statements, policy documents',
        'color': 'rgb(139, 92, 246)',
        'source_types': ['news', 'media', 'policy', 'public_statement'],
        'module': 'Module 2.2'
    },
    'Q3': {
        'name': 'Lived Experience',
        'description': 'Survivor testimony, firsthand accounts, community voices',
        'color': 'rgb(34, 197, 94)',
        'source_types': ['survivor_testimony', 'firsthand_account', 'community_input'],
        'module': 'Module 2.3',
        'constitutional_note': 'Article 3: May be weighted higher in survivor-focused queries'
    },
    'Q4': {
        'name': 'Perpetrator Tactics',
        'description': 'TTPs, behavioral patterns, manipulation techniques',
        'color': 'rgb(239, 68, 68)',
        'source_types': ['ttp', 'behavioral_pattern', 'manipulation_technique'],
        'module': 'Module 2.4',
        'dual_use_warning': True
    },
    'Q5': {
        'name': 'System Enablement',
        'description': 'Institutional failures, system gaps, enablement patterns',
        'color': 'rgb(249, 115, 22)',
        'source_types': ['institutional', 'system_failure', 'gap_analysis'],
        'module': 'Module 2.5'
    },
    'Q6': {
        'name': 'Prevention',
        'description': 'Intervention evidence, protective factors, prevention strategies',
        'color': 'rgb(6, 182, 212)',
        'source_types': ['intervention', 'protective_factor', 'prevention_strategy'],
        'module': 'Module 2.6'
    }
}


async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    try:
        return get_default_tenant_id()
    except Exception:
        return "default"


@router.get("")
async def get_all_silos_overview(
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get overview of all 6 silos with counts and status.

    Constitutional Requirements:
    - Article 2: All silos carry equal weight by default
    """
    try:
        with get_cursor() as cursor:
            # Get counts per silo
            cursor.execute("""
                SELECT silo_code, COUNT(*) as count
                FROM silo_classifications
                WHERE tenant_id = %s
                GROUP BY silo_code
                ORDER BY silo_code
            """, (tenant_id,))
            counts = {row['silo_code']: row['count'] for row in cursor.fetchall()}

        silos = []
        for silo_code, info in SILO_INFO.items():
            silos.append({
                "silo_code": silo_code,
                "name": info['name'],
                "description": info['description'],
                "color": info['color'],
                "signal_count": counts.get(silo_code, 0),
                "source_types": info['source_types'],
                "module": info['module'],
                "constitutional_note": info.get('constitutional_note'),
                "dual_use_warning": info.get('dual_use_warning', False)
            })

        return {
            "silos": silos,
            "total_count": sum(counts.values()),
            "constitutional_compliance": {
                "article_1": "Silo independence preserved",
                "article_2": "Equal weight default active"
            }
        }

    except Exception as e:
        logger.error(f"Failed to get silos overview: {e}")
        # Return static info even if DB query fails
        return {
            "silos": [
                {
                    "silo_code": code,
                    "name": info['name'],
                    "description": info['description'],
                    "color": info['color'],
                    "signal_count": 0,
                    "source_types": info['source_types']
                }
                for code, info in SILO_INFO.items()
            ],
            "total_count": 0
        }


@router.get("/{silo_code}")
async def get_silo_data(
    silo_code: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get detailed data for a specific silo (Q1-Q6).

    Constitutional Requirements:
    - Article 1: Silo processes independently
    - Article 3: Q3 survivor voice priority noted
    """
    silo_code = silo_code.upper()

    if silo_code not in SILO_INFO:
        raise HTTPException(status_code=404, detail=f"Invalid silo code. Must be Q1-Q6")

    info = SILO_INFO[silo_code]

    try:
        with get_cursor() as cursor:
            # Get silo stats
            cursor.execute("""
                SELECT COUNT(*) as total_signals,
                       COUNT(DISTINCT signal_id) as unique_signals
                FROM silo_classifications
                WHERE silo_code = %s AND tenant_id = %s
            """, (silo_code, tenant_id))
            stats = cursor.fetchone()

            # Get recent classifications
            cursor.execute("""
                SELECT sc.id, sc.signal_id, sc.classification_data,
                       sc.classified_at, s.original_content
                FROM silo_classifications sc
                LEFT JOIN signals s ON sc.signal_id = s.id
                WHERE sc.silo_code = %s AND sc.tenant_id = %s
                ORDER BY sc.classified_at DESC
                LIMIT 10
            """, (silo_code, tenant_id))
            recent = cursor.fetchall()

        return {
            "silo_code": silo_code,
            "name": info['name'],
            "description": info['description'],
            "color": info['color'],
            "source_types": info['source_types'],
            "module": info['module'],
            "stats": {
                "total_classifications": stats['total_signals'] if stats else 0,
                "unique_signals": stats['unique_signals'] if stats else 0
            },
            "recent_signals": [
                {
                    "signal_id": r.get('signal_id'),
                    "classification": r.get('classification_data'),
                    "classified_at": r['classified_at'].isoformat() + 'Z' if r.get('classified_at') else None,
                    "content_preview": (r.get('original_content') or '')[:150] + '...' if r.get('original_content') else None
                }
                for r in recent
            ],
            "constitutional_compliance": {
                "article_1": "Silo independence preserved",
                "special_notes": info.get('constitutional_note')
            },
            "dual_use_warning": info.get('dual_use_warning', False)
        }

    except Exception as e:
        logger.error(f"Failed to get silo data: {e}")
        return {
            "silo_code": silo_code,
            "name": info['name'],
            "description": info['description'],
            "color": info['color'],
            "stats": {"total_classifications": 0, "unique_signals": 0},
            "recent_signals": []
        }


@router.get("/{silo_code}/signals")
async def get_silo_signals(
    silo_code: str,
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get all signals classified in a specific silo.
    """
    silo_code = silo_code.upper()

    if silo_code not in SILO_INFO:
        raise HTTPException(status_code=404, detail="Invalid silo code")

    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT sc.id, sc.signal_id, sc.classification_data,
                       sc.classified_at, s.external_id, s.original_content,
                       s.source_channel
                FROM silo_classifications sc
                LEFT JOIN signals s ON sc.signal_id = s.id
                WHERE sc.silo_code = %s AND sc.tenant_id = %s
                ORDER BY sc.classified_at DESC
                LIMIT %s OFFSET %s
            """, (silo_code, tenant_id, limit, offset))
            signals = cursor.fetchall()

            # Get total count
            cursor.execute("""
                SELECT COUNT(*) FROM silo_classifications
                WHERE silo_code = %s AND tenant_id = %s
            """, (silo_code, tenant_id))
            total = cursor.fetchone()['count']

        return {
            "silo_code": silo_code,
            "signals": [
                {
                    "signal_id": s.get('external_id') or str(s.get('signal_id')),
                    "classification": s.get('classification_data'),
                    "classified_at": s['classified_at'].isoformat() + 'Z' if s.get('classified_at') else None,
                    "content_preview": (s.get('original_content') or '')[:200] + '...' if s.get('original_content') else None,
                    "source_channel": s.get('source_channel')
                }
                for s in signals
            ],
            "count": len(signals),
            "total": total,
            "limit": limit,
            "offset": offset
        }

    except Exception as e:
        logger.error(f"Failed to get silo signals: {e}")
        return {
            "silo_code": silo_code,
            "signals": [],
            "count": 0,
            "total": 0,
            "limit": limit,
            "offset": offset
        }


@router.get("/{silo_code}/stats")
async def get_silo_stats(
    silo_code: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get statistics for a specific silo.
    """
    silo_code = silo_code.upper()

    if silo_code not in SILO_INFO:
        raise HTTPException(status_code=404, detail="Invalid silo code")

    try:
        with get_cursor() as cursor:
            # Basic counts
            cursor.execute("""
                SELECT COUNT(*) as total,
                       COUNT(DISTINCT signal_id) as unique_signals
                FROM silo_classifications
                WHERE silo_code = %s AND tenant_id = %s
            """, (silo_code, tenant_id))
            basic = cursor.fetchone()

            # Classifications over time (last 7 days)
            cursor.execute("""
                SELECT DATE(classified_at) as date, COUNT(*) as count
                FROM silo_classifications
                WHERE silo_code = %s AND tenant_id = %s
                  AND classified_at > NOW() - INTERVAL '7 days'
                GROUP BY DATE(classified_at)
                ORDER BY date
            """, (silo_code, tenant_id))
            daily = cursor.fetchall()

        return {
            "silo_code": silo_code,
            "name": SILO_INFO[silo_code]['name'],
            "stats": {
                "total_classifications": basic['total'] if basic else 0,
                "unique_signals": basic['unique_signals'] if basic else 0,
                "daily_activity": [
                    {"date": str(d['date']), "count": d['count']}
                    for d in daily
                ]
            },
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }

    except Exception as e:
        logger.error(f"Failed to get silo stats: {e}")
        return {
            "silo_code": silo_code,
            "stats": {
                "total_classifications": 0,
                "unique_signals": 0,
                "daily_activity": []
            }
        }


@router.get("/{silo_code}/contradictions")
async def get_silo_contradictions(
    silo_code: str,
    limit: int = Query(default=50, le=100),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get signals where this silo contradicts others.

    Constitutional Requirements:
    - Article 8: Contradictions preserved, never auto-resolved
    """
    silo_code = silo_code.upper()

    if silo_code not in SILO_INFO:
        raise HTTPException(status_code=404, detail="Invalid silo code")

    try:
        with get_cursor() as cursor:
            # Get contradictions involving this silo
            cursor.execute("""
                SELECT c.id, c.external_id, c.signal_id, c.silo_a, c.silo_b,
                       c.contradiction_type, c.description, c.detected_at
                FROM contradictions c
                WHERE (c.silo_a = %s OR c.silo_b = %s)
                  AND c.tenant_id = %s
                  AND c.resolution_status = 'unresolved'
                ORDER BY c.detected_at DESC
                LIMIT %s
            """, (silo_code, silo_code, tenant_id, limit))
            contradictions = cursor.fetchall()

        return {
            "silo_code": silo_code,
            "contradictions": [
                {
                    "contradiction_id": c['external_id'],
                    "signal_id": c.get('signal_id'),
                    "silo_a": c['silo_a'],
                    "silo_b": c['silo_b'],
                    "type": c.get('contradiction_type'),
                    "description": c.get('description'),
                    "detected_at": c['detected_at'].isoformat() + 'Z' if c.get('detected_at') else None
                }
                for c in contradictions
            ],
            "count": len(contradictions),
            "constitutional_compliance": {
                "article_8": "Contradictions preserved, never auto-resolved"
            }
        }

    except Exception as e:
        logger.error(f"Failed to get contradictions: {e}")
        return {
            "silo_code": silo_code,
            "contradictions": [],
            "count": 0,
            "constitutional_compliance": {
                "article_8": "Contradictions preserved"
            }
        }
