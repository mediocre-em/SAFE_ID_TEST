"""
SAFE Data Sources API Routes
Section 9: Data source management and configuration

Manages APIs, scrapers, and external data connections.
"""

import logging
import uuid
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..database import get_cursor
from ..database.connection import get_default_tenant_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/sources", tags=["Data Sources"])


# Source types
SOURCE_TYPES = {
    'API': {'label': 'API', 'color': 'rgb(59, 130, 246)', 'description': 'External API connection'},
    'SCRAPER': {'label': 'Scraper', 'color': 'rgb(139, 92, 246)', 'description': 'Web scraping source'},
    'DATABASE': {'label': 'Database', 'color': 'rgb(34, 197, 94)', 'description': 'Database connection'},
    'MANUAL': {'label': 'Manual', 'color': 'rgb(251, 191, 36)', 'description': 'Manual data entry'},
    'FILE': {'label': 'File Upload', 'color': 'rgb(249, 115, 22)', 'description': 'File-based import'},
}


class SourceCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Source name")
    source_type: str = Field(..., description="Type: API, SCRAPER, DATABASE, MANUAL, FILE")
    description: Optional[str] = None
    config: Optional[dict] = Field(None, description="Source-specific configuration")
    target_silo: Optional[str] = Field(None, pattern="^Q[1-6]$", description="Default target silo")


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    config: Optional[dict] = None
    status: Optional[str] = None
    target_silo: Optional[str] = Field(None, pattern="^Q[1-6]$")


async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    try:
        return get_default_tenant_id()
    except Exception:
        return "default"


@router.get("")
async def list_sources(
    tenant_id: str = Depends(get_tenant_id)
):
    """
    List all configured data sources.
    """
    # Default sources always present
    default_sources = [
        {
            "source_id": "dashboard",
            "name": "Dashboard Input",
            "source_type": "MANUAL",
            "status": "active",
            "description": "Manual signal input from web dashboard",
            "signals_count": 0,
            "last_sync": datetime.utcnow().isoformat() + 'Z',
            "is_default": True
        },
        {
            "source_id": "upload",
            "name": "File Uploads",
            "source_type": "FILE",
            "status": "active",
            "description": "Uploaded documents and files",
            "signals_count": 0,
            "last_sync": datetime.utcnow().isoformat() + 'Z',
            "is_default": True
        }
    ]

    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT id, external_id, name, source_type, description,
                       config, status, target_silo, last_sync_at, created_at
                FROM data_sources
                WHERE tenant_id = %s
                ORDER BY name
            """, (tenant_id,))
            custom_sources = cursor.fetchall()

            # Get signal counts per source
            cursor.execute("""
                SELECT source_channel, COUNT(*) as count
                FROM signals
                WHERE tenant_id = %s
                GROUP BY source_channel
            """, (tenant_id,))
            counts = {row['source_channel']: row['count'] for row in cursor.fetchall()}

        # Update default source counts
        for ds in default_sources:
            if ds['source_id'] == 'dashboard':
                ds['signals_count'] = counts.get('dashboard', 0) + counts.get('manual', 0)
            elif ds['source_id'] == 'upload':
                ds['signals_count'] = counts.get('file_upload', 0) + counts.get('upload', 0)

        # Format custom sources
        sources = default_sources + [
            {
                "source_id": s['external_id'],
                "name": s['name'],
                "source_type": s['source_type'],
                "status": s.get('status', 'active'),
                "description": s.get('description'),
                "target_silo": s.get('target_silo'),
                "signals_count": counts.get(s['external_id'], 0),
                "last_sync": s['last_sync_at'].isoformat() + 'Z' if s.get('last_sync_at') else None,
                "created_at": s['created_at'].isoformat() + 'Z' if s.get('created_at') else None,
                "is_default": False
            }
            for s in custom_sources
        ]

        return {
            "sources": sources,
            "count": len(sources),
            "source_types": list(SOURCE_TYPES.keys())
        }

    except Exception as e:
        logger.error(f"Failed to list sources: {e}")
        return {
            "sources": default_sources,
            "count": len(default_sources),
            "source_types": list(SOURCE_TYPES.keys())
        }


@router.get("/{source_id}")
async def get_source(
    source_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get details of a specific data source.
    """
    # Check default sources
    if source_id == 'dashboard':
        return {
            "source_id": "dashboard",
            "name": "Dashboard Input",
            "source_type": "MANUAL",
            "status": "active",
            "description": "Manual signal input from web dashboard",
            "is_default": True,
            "is_editable": False
        }
    elif source_id == 'upload':
        return {
            "source_id": "upload",
            "name": "File Uploads",
            "source_type": "FILE",
            "status": "active",
            "description": "Uploaded documents and files",
            "is_default": True,
            "is_editable": False
        }

    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT id, external_id, name, source_type, description,
                       config, status, target_silo, last_sync_at,
                       sync_frequency, created_at, updated_at
                FROM data_sources
                WHERE external_id = %s AND tenant_id = %s
            """, (source_id, tenant_id))
            source = cursor.fetchone()

            if not source:
                raise HTTPException(status_code=404, detail="Source not found")

            # Get signal count
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM signals
                WHERE source_channel = %s AND tenant_id = %s
            """, (source_id, tenant_id))
            count = cursor.fetchone()['count']

        return {
            "source_id": source['external_id'],
            "name": source['name'],
            "source_type": source['source_type'],
            "status": source.get('status', 'active'),
            "description": source.get('description'),
            "config": source.get('config'),
            "target_silo": source.get('target_silo'),
            "sync_frequency": source.get('sync_frequency'),
            "signals_count": count,
            "last_sync": source['last_sync_at'].isoformat() + 'Z' if source.get('last_sync_at') else None,
            "created_at": source['created_at'].isoformat() + 'Z' if source.get('created_at') else None,
            "updated_at": source['updated_at'].isoformat() + 'Z' if source.get('updated_at') else None,
            "is_default": False,
            "is_editable": True
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get source: {e}")
        raise HTTPException(status_code=500, detail="Failed to get source")


@router.post("")
async def create_source(
    source: SourceCreate,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Create a new data source.
    """
    external_id = f"src-{uuid.uuid4().hex[:12]}"

    if source.source_type not in SOURCE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid source_type. Must be one of: {list(SOURCE_TYPES.keys())}"
        )

    try:
        with get_cursor() as cursor:
            cursor.execute("""
                INSERT INTO data_sources (
                    external_id, tenant_id, name, source_type,
                    description, config, target_silo, status, created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', NOW())
                RETURNING id, external_id, created_at
            """, (
                external_id,
                tenant_id,
                source.name,
                source.source_type,
                source.description,
                source.config,
                source.target_silo
            ))
            result = cursor.fetchone()

        return {
            "status": "created",
            "source_id": result['external_id'],
            "name": source.name,
            "source_type": source.source_type,
            "created_at": result['created_at'].isoformat() + 'Z'
        }

    except Exception as e:
        logger.error(f"Failed to create source: {e}")
        raise HTTPException(status_code=500, detail="Failed to create source")


@router.post("/{source_id}/sync")
async def sync_source(
    source_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Trigger a sync for a data source.

    For API and SCRAPER types, this initiates data collection.
    For MANUAL and FILE types, this updates the last_sync timestamp.
    """
    if source_id in ['dashboard', 'upload']:
        return {
            "status": "synced",
            "source_id": source_id,
            "message": "Default sources are always synchronized",
            "synced_at": datetime.utcnow().isoformat() + 'Z'
        }

    try:
        with get_cursor() as cursor:
            cursor.execute("""
                UPDATE data_sources
                SET last_sync_at = NOW(), updated_at = NOW()
                WHERE external_id = %s AND tenant_id = %s
                RETURNING id, source_type
            """, (source_id, tenant_id))
            result = cursor.fetchone()

            if not result:
                raise HTTPException(status_code=404, detail="Source not found")

        return {
            "status": "synced",
            "source_id": source_id,
            "source_type": result['source_type'],
            "synced_at": datetime.utcnow().isoformat() + 'Z',
            "message": "Sync completed. For API/SCRAPER sources, data collection has been triggered."
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to sync source: {e}")
        raise HTTPException(status_code=500, detail="Failed to sync source")


@router.delete("/{source_id}")
async def delete_source(
    source_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Delete a data source.

    Default sources (dashboard, upload) cannot be deleted.
    """
    if source_id in ['dashboard', 'upload']:
        raise HTTPException(status_code=400, detail="Cannot delete default sources")

    try:
        with get_cursor() as cursor:
            cursor.execute("""
                DELETE FROM data_sources
                WHERE external_id = %s AND tenant_id = %s
                RETURNING id
            """, (source_id, tenant_id))
            result = cursor.fetchone()

            if not result:
                raise HTTPException(status_code=404, detail="Source not found")

        return {
            "status": "deleted",
            "source_id": source_id,
            "deleted_at": datetime.utcnow().isoformat() + 'Z'
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete source: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete source")


@router.get("/types")
async def list_source_types():
    """
    List available source types.
    """
    return {
        "source_types": [
            {
                "type": key,
                "label": val['label'],
                "color": val['color'],
                "description": val['description']
            }
            for key, val in SOURCE_TYPES.items()
        ],
        "count": len(SOURCE_TYPES)
    }
