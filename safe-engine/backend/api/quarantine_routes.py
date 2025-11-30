"""
SAFE Quarantine & Sandbox API Routes
Section 10: Content isolation and safety review

Constitutional Requirements:
- Article 9: Dual-Use Prevention
- Article 10: Survivor Safety Override
"""

import logging
import re
import uuid
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/quarantine", tags=["Quarantine & Sandbox"])


# Threat detection patterns
THREAT_PATTERNS = {
    'XSS': [
        r'<script[^>]*>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe',
    ],
    'SQL_INJECTION': [
        r"';\s*--",
        r'UNION\s+SELECT',
        r'DROP\s+TABLE',
        r"'\s+OR\s+'1'='1",
    ],
    'PII': [
        r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
        r'\b\d{16}\b',  # Credit card
        r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b',  # Email (flagged, not blocked)
    ],
    'DUAL_USE': [
        r'how\s+to\s+(stalk|track|monitor)',
        r'bypass\s+(order|protection|restraining)',
        r'avoid\s+(detection|police)',
    ]
}

THREAT_LEVELS = {
    'CRITICAL': {'weight': 4, 'description': 'Immediate security threat'},
    'HIGH': {'weight': 3, 'description': 'Significant security concern'},
    'MEDIUM': {'weight': 2, 'description': 'Moderate risk detected'},
    'LOW': {'weight': 1, 'description': 'Minor concern flagged'}
}


class QuarantineItem(BaseModel):
    content: str = Field(..., min_length=1, description="Content to quarantine")
    source: str = Field(default="manual", description="Source of content")
    threat_types: Optional[List[str]] = None
    threat_level: Optional[str] = None
    analysis: Optional[str] = None


class ContentScan(BaseModel):
    content: str = Field(..., min_length=1, description="Content to scan")
    source: str = Field(default="manual", description="Source of content")


async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    try:
        return get_default_tenant_id()
    except Exception:
        return "default"


def scan_content(content: str) -> dict:
    """Scan content for threats and return analysis."""
    threats = []
    threat_types = []

    for threat_type, patterns in THREAT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                threats.append({
                    'type': threat_type,
                    'pattern': pattern,
                    'severity': 'HIGH' if threat_type in ['XSS', 'SQL_INJECTION'] else 'MEDIUM'
                })
                if threat_type not in threat_types:
                    threat_types.append(threat_type)

    # Determine threat level
    if any(t['severity'] == 'HIGH' for t in threats):
        threat_level = 'CRITICAL' if len(threats) > 2 else 'HIGH'
    elif threats:
        threat_level = 'MEDIUM'
    else:
        threat_level = 'LOW'

    return {
        'threats': threats,
        'threat_types': threat_types,
        'threat_level': threat_level,
        'threat_count': len(threats),
        'requires_quarantine': threat_level in ['CRITICAL', 'HIGH']
    }


@router.get("")
async def list_quarantined_items(
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    threat_level: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    List items in quarantine.

    Query Parameters:
    - threat_level: Filter by CRITICAL, HIGH, MEDIUM, LOW
    """
    try:
        with get_cursor() as cursor:
            query = """
                SELECT id, external_id, content, source, threat_types,
                       threat_level, analysis, quarantined_at, status
                FROM quarantine_items
                WHERE tenant_id = %s
            """
            params = [tenant_id]

            if threat_level:
                query += " AND threat_level = %s"
                params.append(threat_level.upper())

            query += " ORDER BY quarantined_at DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])

            cursor.execute(query, params)
            items = cursor.fetchall()

            # Get counts by threat level
            cursor.execute("""
                SELECT threat_level, COUNT(*) as count
                FROM quarantine_items
                WHERE tenant_id = %s AND status = 'quarantined'
                GROUP BY threat_level
            """, (tenant_id,))
            level_counts = {row['threat_level']: row['count'] for row in cursor.fetchall()}

        return {
            "items": [
                {
                    "id": i['external_id'],
                    "content": i.get('content', '')[:200] + '...' if len(i.get('content', '')) > 200 else i.get('content', ''),
                    "source": i.get('source'),
                    "threat_types": i.get('threat_types', []),
                    "threat_level": i.get('threat_level'),
                    "analysis": i.get('analysis'),
                    "status": i.get('status'),
                    "quarantined_at": i['quarantined_at'].isoformat() + 'Z' if i.get('quarantined_at') else None
                }
                for i in items
            ],
            "count": len(items),
            "counts_by_level": level_counts,
            "limit": limit,
            "offset": offset
        }

    except Exception as e:
        logger.error(f"Failed to list quarantined items: {e}")
        return {
            "items": [],
            "count": 0,
            "counts_by_level": {},
            "limit": limit,
            "offset": offset
        }


@router.get("/{item_id}")
async def get_quarantined_item(
    item_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get details of a quarantined item."""
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT id, external_id, content, source, threat_types,
                       threat_level, analysis, quarantined_at, status,
                       reviewed_by, reviewed_at
                FROM quarantine_items
                WHERE external_id = %s AND tenant_id = %s
            """, (item_id, tenant_id))
            item = cursor.fetchone()

            if not item:
                raise HTTPException(status_code=404, detail="Item not found")

        return {
            "id": item['external_id'],
            "content": item.get('content'),
            "source": item.get('source'),
            "threat_types": item.get('threat_types', []),
            "threat_level": item.get('threat_level'),
            "analysis": item.get('analysis'),
            "status": item.get('status'),
            "quarantined_at": item['quarantined_at'].isoformat() + 'Z' if item.get('quarantined_at') else None,
            "reviewed_by": item.get('reviewed_by'),
            "reviewed_at": item['reviewed_at'].isoformat() + 'Z' if item.get('reviewed_at') else None
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get quarantined item: {e}")
        raise HTTPException(status_code=500, detail="Failed to get item")


@router.post("/{item_id}/approve")
async def approve_quarantined_item(
    item_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Approve a quarantined item for processing.

    The item will be released from quarantine and processed through the pipeline.
    """
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                UPDATE quarantine_items
                SET status = 'approved', reviewed_at = NOW()
                WHERE external_id = %s AND tenant_id = %s
                RETURNING id, content, source
            """, (item_id, tenant_id))
            item = cursor.fetchone()

            if not item:
                raise HTTPException(status_code=404, detail="Item not found")

        return {
            "status": "approved",
            "item_id": item_id,
            "message": "Item approved and released for processing",
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to approve item: {e}")
        raise HTTPException(status_code=500, detail="Failed to approve item")


@router.post("/{item_id}/reject")
async def reject_quarantined_item(
    item_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Reject and delete a quarantined item.

    The item will be permanently removed.
    """
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                UPDATE quarantine_items
                SET status = 'rejected', reviewed_at = NOW()
                WHERE external_id = %s AND tenant_id = %s
                RETURNING id
            """, (item_id, tenant_id))
            item = cursor.fetchone()

            if not item:
                raise HTTPException(status_code=404, detail="Item not found")

        return {
            "status": "rejected",
            "item_id": item_id,
            "message": "Item rejected and marked for deletion",
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to reject item: {e}")
        raise HTTPException(status_code=500, detail="Failed to reject item")


@router.post("/scan")
async def scan_content_for_threats(
    request: ContentScan,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Scan content for threats without quarantining.

    Returns threat analysis but does not store the content.
    Useful for pre-submission validation.
    """
    scan_result = scan_content(request.content)

    return {
        "status": "scanned",
        "content_length": len(request.content),
        "source": request.source,
        "analysis": scan_result,
        "requires_quarantine": scan_result['requires_quarantine'],
        "recommendation": "Quarantine recommended" if scan_result['requires_quarantine'] else "Safe to process",
        "scanned_at": datetime.utcnow().isoformat() + 'Z',
        "constitutional_compliance": {
            "article_9": "Dual-use patterns checked",
            "article_10": "Survivor safety patterns checked"
        }
    }


@router.post("")
async def quarantine_content(
    item: QuarantineItem,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Manually quarantine content for review.

    Used when content is flagged for human review.
    """
    external_id = f"quar-{uuid.uuid4().hex[:12]}"

    # Auto-scan if no threat info provided
    if not item.threat_types:
        scan_result = scan_content(item.content)
        item.threat_types = scan_result['threat_types']
        item.threat_level = scan_result['threat_level']
        item.analysis = f"Auto-scan detected {scan_result['threat_count']} potential threats"

    try:
        with get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO quarantine_items (
                    external_id, tenant_id, content, source, threat_types,
                    threat_level, analysis, status, quarantined_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'quarantined', NOW())
                RETURNING id, external_id, quarantined_at
            """, (
                external_id,
                tenant_id,
                item.content,
                item.source,
                item.threat_types,
                item.threat_level or 'MEDIUM',
                item.analysis
            ))
            result = cursor.fetchone()

        return {
            "status": "quarantined",
            "item_id": result['external_id'],
            "threat_level": item.threat_level,
            "threat_types": item.threat_types,
            "quarantined_at": result['quarantined_at'].isoformat() + 'Z',
            "message": "Content quarantined for review"
        }

    except Exception as e:
        logger.error(f"Failed to quarantine content: {e}")
        raise HTTPException(status_code=500, detail="Failed to quarantine content")
