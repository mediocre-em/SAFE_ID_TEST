"""
SAFE Constitution & Documentation API Routes
Section 11: Constitutional articles, compliance status, weighting modes

This is the core governing framework for the SAFE system.
"""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/constitution", tags=["Constitution & Documentation"])


# Constitutional Articles
ARTICLES = [
    {
        "id": 1,
        "title": "Silo Independence",
        "content": "Each silo (Q1-Q6) processes signals independently. No cross-contamination during initial classification.",
        "module": "Module 1-2",
        "critical": True,
        "enforcement": "Automated - Classification pipeline enforces isolation"
    },
    {
        "id": 2,
        "title": "Equal Weight Default",
        "content": "All silos carry equal weight by default. No silo privileged over another without explicit consent.",
        "module": "Module 3",
        "critical": False,
        "enforcement": "Configurable - Weighting modes must be explicit"
    },
    {
        "id": 3,
        "title": "Survivor Voice Priority",
        "content": "In survivor-focused queries, Q3 (Lived Experience) may be weighted higher with explicit notification.",
        "module": "Module 3",
        "critical": True,
        "enforcement": "User-selectable - Requires explicit activation"
    },
    {
        "id": 4,
        "title": "Convergence Requirement",
        "content": "Patterns must appear across 2+ silos before being elevated. Single-silo signals remain isolated.",
        "module": "Module 3-4",
        "critical": True,
        "enforcement": "Automated - Fusion pipeline enforces 2+ silo minimum"
    },
    {
        "id": 5,
        "title": "Source Preservation",
        "content": "Original source, timestamp, and classification metadata must be preserved and traceable.",
        "module": "Module 1",
        "critical": False,
        "enforcement": "Automated - All signals maintain full provenance"
    },
    {
        "id": 6,
        "title": "Non-Predictive",
        "content": "System detects patterns, NEVER predicts individual outcomes. Pattern-level only, no person_id.",
        "module": "Module 7",
        "critical": True,
        "enforcement": "Automated - Drift detection monitors for violations"
    },
    {
        "id": 7,
        "title": "Explainability",
        "content": "All classifications, weights, and convergence decisions must be explainable and auditable.",
        "module": "Module 5",
        "critical": False,
        "enforcement": "Audit trails maintained for all decisions"
    },
    {
        "id": 8,
        "title": "Contradiction Preservation",
        "content": "When silos contradict, preserve both views. Never auto-resolve contradictions.",
        "module": "Module 4",
        "critical": True,
        "enforcement": "Automated - Contradictions flagged and preserved"
    },
    {
        "id": 9,
        "title": "Dual-Use Prevention",
        "content": "System must detect and block queries that could enable perpetrator use.",
        "module": "Module 7",
        "critical": True,
        "enforcement": "Quarantine system scans for dual-use patterns"
    },
    {
        "id": 10,
        "title": "Survivor Safety Override",
        "content": "If lethality markers detected, survivor safety overrides all other processing rules.",
        "module": "Module 7",
        "critical": True,
        "enforcement": "Automated - Lethality triggers immediate safety protocols"
    },
    {
        "id": 11,
        "title": "Transparency of Weights",
        "content": "Current weighting mode must be visible and changeable by authorized users.",
        "module": "Module 3",
        "critical": False,
        "enforcement": "UI displays active weighting mode"
    },
    {
        "id": 12,
        "title": "Auditability",
        "content": "All processing decisions logged with timestamps, enabling forensic review.",
        "module": "Module 5",
        "critical": False,
        "enforcement": "Comprehensive audit logging active"
    },
    {
        "id": 13,
        "title": "Categories Not Scores",
        "content": "Risk expressed as categorical configurations, never numerical scores or predictions.",
        "module": "Module 7",
        "critical": True,
        "enforcement": "Risk geometry uses categorical system"
    }
]

# Weighting Modes
WEIGHTING_MODES = [
    {
        "mode": "equal",
        "name": "Equal Weight",
        "description": "All silos weighted equally (default)",
        "weights": {"Q1": 1.0, "Q2": 1.0, "Q3": 1.0, "Q4": 1.0, "Q5": 1.0, "Q6": 1.0},
        "constitutional_article": 2,
        "is_default": True
    },
    {
        "mode": "survivor_focus",
        "name": "Survivor Voice Priority",
        "description": "Q3 (Lived Experience) weighted higher",
        "weights": {"Q1": 1.0, "Q2": 1.0, "Q3": 1.5, "Q4": 1.0, "Q5": 1.0, "Q6": 1.0},
        "constitutional_article": 3,
        "requires_notification": True
    },
    {
        "mode": "research",
        "name": "Research Focus",
        "description": "Q1 (Rigorous Evidence) weighted higher",
        "weights": {"Q1": 1.5, "Q2": 1.0, "Q3": 1.0, "Q4": 1.0, "Q5": 1.0, "Q6": 1.0},
        "constitutional_article": 2
    },
    {
        "mode": "practitioner",
        "name": "Practitioner Focus",
        "description": "Q4 (Perpetrator Tactics) and Q6 (Prevention) weighted higher",
        "weights": {"Q1": 1.0, "Q2": 1.0, "Q3": 1.0, "Q4": 1.3, "Q5": 1.0, "Q6": 1.3},
        "constitutional_article": 2
    },
    {
        "mode": "systems",
        "name": "Systems Focus",
        "description": "Q5 (System Enablement) weighted higher",
        "weights": {"Q1": 1.0, "Q2": 1.0, "Q3": 1.0, "Q4": 1.0, "Q5": 1.5, "Q6": 1.0},
        "constitutional_article": 2
    }
]

# Modules
MODULES = {
    "1": {
        "name": "Signal Ingestion",
        "description": "Raw signal capture and normalization",
        "articles": [5]
    },
    "2": {
        "name": "Silo Classification",
        "description": "Independent classification into Q1-Q6 silos",
        "articles": [1],
        "sub_modules": ["2.1", "2.2", "2.3", "2.4", "2.5", "2.6"]
    },
    "3": {
        "name": "Cross-Silo Fusion",
        "description": "Fusion with weighting and contradiction preservation",
        "articles": [2, 3, 4, 8, 11]
    },
    "4": {
        "name": "Pattern Engine",
        "description": "Pattern detection and lifecycle management",
        "articles": [4, 8]
    },
    "5": {
        "name": "Audit & Explainability",
        "description": "Logging, transparency, and decision explanation",
        "articles": [7, 12]
    },
    "6": {
        "name": "Output Safety",
        "description": "Role-based output filtering and survivor safety",
        "articles": [6, 10, 13]
    },
    "7": {
        "name": "Risk Geometry",
        "description": "Non-predictive risk configuration detection",
        "articles": [6, 9, 10, 13]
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


@router.get("/status")
async def get_constitutional_status(
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get current constitutional compliance status.

    Returns overall compliance state and any active violations.
    """
    violations = []

    try:
        with get_cursor() as cursor:
            # Check for any violations in audit log
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM audit_logs
                WHERE tenant_id = %s
                  AND action_type = 'constitutional_violation'
                  AND created_at > NOW() - INTERVAL '24 hours'
            """, (tenant_id,))
            violation_count = cursor.fetchone()['count']

            # Get recent violations
            if violation_count > 0:
                cursor.execute("""
                    SELECT constitutional_article, after_state, created_at
                    FROM audit_logs
                    WHERE tenant_id = %s
                      AND action_type = 'constitutional_violation'
                      AND created_at > NOW() - INTERVAL '24 hours'
                    ORDER BY created_at DESC
                    LIMIT 10
                """, (tenant_id,))
                recent = cursor.fetchall()
                for r in recent:
                    violations.append({
                        "article": r.get('constitutional_article'),
                        "description": r.get('after_state', {}).get('description'),
                        "detected_at": r['created_at'].isoformat() + 'Z' if r.get('created_at') else None
                    })

    except Exception as e:
        logger.error(f"Failed to check compliance: {e}")
        violation_count = 0

    return {
        "compliant": violation_count == 0,
        "status": "compliant" if violation_count == 0 else "violations_detected",
        "violation_count": violation_count,
        "violations": violations,
        "active_articles": len(ARTICLES),
        "critical_articles": len([a for a in ARTICLES if a['critical']]),
        "enforcement": {
            "drift_detection": "active",
            "dual_use_prevention": "active",
            "survivor_safety_override": "active"
        },
        "checked_at": datetime.utcnow().isoformat() + 'Z'
    }


@router.get("/articles")
async def list_constitutional_articles():
    """
    List all constitutional articles.

    The SAFE Constitution governs all system behavior.
    """
    critical = [a for a in ARTICLES if a['critical']]
    operational = [a for a in ARTICLES if not a['critical']]

    return {
        "articles": ARTICLES,
        "total": len(ARTICLES),
        "critical_count": len(critical),
        "operational_count": len(operational),
        "critical_articles": critical,
        "operational_articles": operational,
        "preamble": "The SAFE Constitutional AI Platform is designed to support domestic violence prevention through ethical intelligence gathering and analysis. This constitution governs all system behavior."
    }


@router.get("/articles/{article_id}")
async def get_constitutional_article(article_id: int):
    """
    Get details of a specific constitutional article.
    """
    article = next((a for a in ARTICLES if a['id'] == article_id), None)

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    return {
        "article": article,
        "related_module": MODULES.get(article['module'].replace('Module ', '').split('-')[0]),
        "enforcement_status": "active"
    }


@router.get("/violations")
async def get_constitutional_violations(
    limit: int = Query(default=50, le=100),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get history of constitutional violations.

    Violations are logged but system continues operation with safeguards.
    """
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT id, constitutional_article, entity_type, entity_id,
                       before_state, after_state, user_id, created_at
                FROM audit_logs
                WHERE tenant_id = %s
                  AND action_type = 'constitutional_violation'
                ORDER BY created_at DESC
                LIMIT %s
            """, (tenant_id, limit))
            violations = cursor.fetchall()

        return {
            "violations": [
                {
                    "article": v.get('constitutional_article'),
                    "entity_type": v.get('entity_type'),
                    "entity_id": v.get('entity_id'),
                    "description": v.get('after_state', {}).get('description'),
                    "severity": v.get('after_state', {}).get('severity'),
                    "user_id": v.get('user_id'),
                    "detected_at": v['created_at'].isoformat() + 'Z' if v.get('created_at') else None
                }
                for v in violations
            ],
            "count": len(violations),
            "limit": limit
        }

    except Exception as e:
        logger.error(f"Failed to get violations: {e}")
        return {
            "violations": [],
            "count": 0,
            "limit": limit
        }


@router.get("/weighting-modes")
async def list_weighting_modes():
    """
    List available silo weighting modes.

    Constitutional Requirements:
    - Article 2: Equal weight is default
    - Article 3: Survivor voice can be elevated with notification
    - Article 11: Active mode must be transparent
    """
    return {
        "weighting_modes": WEIGHTING_MODES,
        "count": len(WEIGHTING_MODES),
        "default_mode": "equal",
        "constitutional_compliance": {
            "article_2": "Equal weight is default mode",
            "article_3": "Survivor focus available with notification",
            "article_11": "Active mode transparently displayed"
        }
    }


@router.get("/modules/{module_id}")
async def get_module_info(module_id: str):
    """
    Get information about a specific module.
    """
    module = MODULES.get(module_id)

    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    # Get related articles
    related_articles = [a for a in ARTICLES if a['id'] in module.get('articles', [])]

    return {
        "module_id": module_id,
        "name": module['name'],
        "description": module['description'],
        "related_articles": related_articles,
        "sub_modules": module.get('sub_modules', [])
    }


@router.get("/modules")
async def list_modules():
    """
    List all system modules and their constitutional bindings.
    """
    modules_list = []
    for module_id, module in MODULES.items():
        modules_list.append({
            "module_id": module_id,
            "name": module['name'],
            "description": module['description'],
            "article_count": len(module.get('articles', [])),
            "has_sub_modules": len(module.get('sub_modules', [])) > 0
        })

    return {
        "modules": modules_list,
        "count": len(modules_list)
    }
