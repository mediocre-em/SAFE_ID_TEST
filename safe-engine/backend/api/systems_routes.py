"""
SAFE Systems Inventory API Routes
Section 2: Tracks institutional systems involved in harm (Q5 Silo)

Constitutional Requirements:
- Article 5: Source preservation - system interactions must be traceable
- Module 5: Pattern engine integration
"""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/systems", tags=["Systems Inventory"])


# Pydantic models
class SystemCreate(BaseModel):
    name: str = Field(..., min_length=1, description="System name")
    system_type: str = Field(..., description="Type of system (LEGAL, MEDICAL, FINANCIAL, etc.)")
    jurisdiction: Optional[str] = Field(None, description="Jurisdiction/location")
    contact_info: Optional[dict] = Field(None, description="Contact information")
    metadata: Optional[dict] = Field(None, description="Additional metadata")


class SystemInteraction(BaseModel):
    interaction_type: str = Field(..., description="Type of interaction")
    signal_id: Optional[str] = Field(None, description="Related signal")
    outcome: Optional[str] = Field(None, description="Interaction outcome")
    notes: Optional[str] = Field(None, description="Interaction notes")


# System type definitions matching the spec
SYSTEM_TYPES = {
    'LEGAL': {'label': 'Legal System', 'color': 'rgb(59, 130, 246)', 'description': 'Courts, police, legal services'},
    'MEDICAL': {'label': 'Medical', 'color': 'rgb(34, 197, 94)', 'description': 'Healthcare providers, hospitals'},
    'FINANCIAL': {'label': 'Financial', 'color': 'rgb(251, 191, 36)', 'description': 'Banks, Centrelink, financial institutions'},
    'HOUSING': {'label': 'Housing', 'color': 'rgb(139, 92, 246)', 'description': 'Housing services, landlords'},
    'EMPLOYMENT': {'label': 'Employment', 'color': 'rgb(249, 115, 22)', 'description': 'Employers, workplace services'},
    'EDUCATION': {'label': 'Education', 'color': 'rgb(6, 182, 212)', 'description': 'Schools, educational institutions'},
    'CHILD_PROTECTION': {'label': 'Child Protection', 'color': 'rgb(239, 68, 68)', 'description': 'Child welfare services'},
    'IMMIGRATION': {'label': 'Immigration', 'color': 'rgb(107, 114, 128)', 'description': 'Immigration, visa services'},
    'OTHER': {'label': 'Other', 'color': 'rgb(75, 85, 99)', 'description': 'Other institutional systems'},
}


async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    try:
        return get_default_tenant_id()
    except Exception:
        return "default"


@router.get("/types")
async def list_system_types():
    """
    List available system types.

    Q5 Silo focuses on tracking how institutional systems enable or fail to prevent harm.
    """
    return {
        "system_types": [
            {
                "type": key,
                "label": val['label'],
                "color": val['color'],
                "description": val['description']
            }
            for key, val in SYSTEM_TYPES.items()
        ],
        "count": len(SYSTEM_TYPES),
        "silo": "Q5",
        "constitutional_note": "Article 5: All system interactions must be traceable"
    }


@router.get("")
async def list_systems(
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    system_type: Optional[str] = None,
    jurisdiction: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    List all tracked systems.

    Query Parameters:
    - limit: Maximum results (default 50, max 100)
    - offset: Pagination offset
    - system_type: Filter by system type (LEGAL, MEDICAL, etc.)
    - jurisdiction: Filter by jurisdiction
    """
    try:
        with get_cursor() as cursor:
            # Build query
            query = """
                SELECT id, external_id, name, system_type, jurisdiction,
                       status, contact_info, metadata, created_at
                FROM systems
                WHERE tenant_id = %s
            """
            params = [tenant_id]

            if system_type:
                query += " AND system_type = %s"
                params.append(system_type)

            if jurisdiction:
                query += " AND jurisdiction ILIKE %s"
                params.append(f"%{jurisdiction}%")

            query += " ORDER BY name ASC LIMIT %s OFFSET %s"
            params.extend([limit, offset])

            cursor.execute(query, params)
            systems = cursor.fetchall()

            # Get total count
            count_query = "SELECT COUNT(*) FROM systems WHERE tenant_id = %s"
            cursor.execute(count_query, (tenant_id,))
            total = cursor.fetchone()['count']

        return {
            "systems": [
                {
                    "system_id": s['external_id'],
                    "name": s['name'],
                    "system_type": s['system_type'],
                    "jurisdiction": s['jurisdiction'],
                    "status": s['status'],
                    "contact_info": s.get('contact_info'),
                    "created_at": s['created_at'].isoformat() + 'Z' if s['created_at'] else None
                }
                for s in systems
            ],
            "count": len(systems),
            "total": total,
            "limit": limit,
            "offset": offset,
            "silo": "Q5"
        }

    except Exception as e:
        logger.error(f"Failed to list systems: {e}")
        # Return empty list if table doesn't exist yet
        return {
            "systems": [],
            "count": 0,
            "total": 0,
            "limit": limit,
            "offset": offset,
            "silo": "Q5"
        }


@router.get("/{system_id}")
async def get_system(
    system_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get system details by ID.

    Returns full system information including interaction history.
    """
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT id, external_id, name, system_type, jurisdiction,
                       status, contact_info, metadata, created_at, updated_at
                FROM systems
                WHERE external_id = %s AND tenant_id = %s
            """, (system_id, tenant_id))
            system = cursor.fetchone()

            if not system:
                raise HTTPException(status_code=404, detail="System not found")

            # Get interaction count
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM system_interactions
                WHERE system_id = %s AND tenant_id = %s
            """, (system['id'], tenant_id))
            interaction_count = cursor.fetchone()['count']

        return {
            "system_id": system['external_id'],
            "name": system['name'],
            "system_type": system['system_type'],
            "jurisdiction": system['jurisdiction'],
            "status": system['status'],
            "contact_info": system.get('contact_info'),
            "metadata": system.get('metadata'),
            "interaction_count": interaction_count,
            "created_at": system['created_at'].isoformat() + 'Z' if system['created_at'] else None,
            "updated_at": system['updated_at'].isoformat() + 'Z' if system['updated_at'] else None,
            "silo": "Q5"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get system: {e}")
        raise HTTPException(status_code=500, detail="Failed to get system")


@router.get("/{system_id}/interactions")
async def get_system_interactions(
    system_id: str,
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get all interactions with a specific system.

    Constitutional Requirements:
    - Article 5: Source preservation - all interactions traceable
    """
    try:
        with get_cursor() as cursor:
            # First get the system internal ID
            cursor.execute("""
                SELECT id FROM systems
                WHERE external_id = %s AND tenant_id = %s
            """, (system_id, tenant_id))
            system = cursor.fetchone()

            if not system:
                raise HTTPException(status_code=404, detail="System not found")

            # Get interactions
            cursor.execute("""
                SELECT id, external_id, interaction_type, signal_id,
                       outcome, notes, interaction_date, created_at
                FROM system_interactions
                WHERE system_id = %s AND tenant_id = %s
                ORDER BY interaction_date DESC
                LIMIT %s OFFSET %s
            """, (system['id'], tenant_id, limit, offset))
            interactions = cursor.fetchall()

        return {
            "system_id": system_id,
            "interactions": [
                {
                    "interaction_id": i['external_id'],
                    "interaction_type": i['interaction_type'],
                    "signal_id": i.get('signal_id'),
                    "outcome": i.get('outcome'),
                    "notes": i.get('notes'),
                    "interaction_date": i['interaction_date'].isoformat() + 'Z' if i.get('interaction_date') else None,
                    "created_at": i['created_at'].isoformat() + 'Z' if i['created_at'] else None
                }
                for i in interactions
            ],
            "count": len(interactions),
            "limit": limit,
            "offset": offset,
            "constitutional_compliance": {
                "article_5": "All interactions traceable to source"
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get interactions: {e}")
        return {
            "system_id": system_id,
            "interactions": [],
            "count": 0,
            "limit": limit,
            "offset": offset
        }


@router.post("")
async def create_system(
    system: SystemCreate,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Create a new system entry.

    Systems are tracked in Q5 Silo (System Enablement).
    """
    import uuid

    try:
        external_id = f"sys-{uuid.uuid4().hex[:12]}"

        with get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO systems (
                    external_id, tenant_id, name, system_type,
                    jurisdiction, contact_info, metadata, status, created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', NOW())
                RETURNING id, external_id, created_at
            """, (
                external_id,
                tenant_id,
                system.name,
                system.system_type,
                system.jurisdiction,
                system.contact_info,
                system.metadata
            ))
            result = cursor.fetchone()

        return {
            "status": "created",
            "system_id": result['external_id'],
            "name": system.name,
            "system_type": system.system_type,
            "created_at": result['created_at'].isoformat() + 'Z',
            "silo": "Q5"
        }

    except Exception as e:
        logger.error(f"Failed to create system: {e}")
        raise HTTPException(status_code=500, detail="Failed to create system")
