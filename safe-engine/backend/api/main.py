"""
SAFE Constitutional AI - Production API
FastAPI application with constitutional compliance and rate limiting.
"""

import os
import logging
from datetime import datetime
from typing import Optional, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import time

from ..database import check_health, get_cursor
from ..database.connection import init_connection_pool, close_pool, get_default_tenant_id
from ..database.repositories import (
    SignalRepository,
    SiloClassificationRepository,
    PatternRepository,
    FusionStateRepository,
    TTTRepository,
    AuditRepository
)
from ..constitutional import ConstitutionalViolation
from .risk_routes import router as risk_router
from .systems_routes import router as systems_router
from .silo_routes import router as silo_router
from .fusion_routes import router as fusion_router
from .quarantine_routes import router as quarantine_router
from .constitution_routes import router as constitution_router
from .sources_routes import router as sources_router
from .ingest_routes import router as ingest_router
from .search_routes import router as search_router
from .snapshot_routes import router as snapshot_router
from .enrichment_routes import router as enrichment_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Rate limiting (simple in-memory implementation)
RATE_LIMIT_REQUESTS = 100
RATE_LIMIT_WINDOW = 60  # seconds
_rate_limit_store: dict = {}


def check_rate_limit(client_id: str) -> bool:
    """Check if client has exceeded rate limit."""
    now = time.time()
    window_start = now - RATE_LIMIT_WINDOW

    if client_id not in _rate_limit_store:
        _rate_limit_store[client_id] = []

    # Clean old requests
    _rate_limit_store[client_id] = [
        ts for ts in _rate_limit_store[client_id]
        if ts > window_start
    ]

    # Check limit
    if len(_rate_limit_store[client_id]) >= RATE_LIMIT_REQUESTS:
        return False

    _rate_limit_store[client_id].append(now)
    return True


# Lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    # Startup
    logger.info("SAFE Constitutional AI API starting...")
    try:
        init_connection_pool()
        logger.info("Database connection pool initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    yield

    # Shutdown
    logger.info("SAFE Constitutional AI API shutting down...")
    close_pool()


# Create FastAPI app
app = FastAPI(
    title="SAFE Constitutional AI",
    description="Structured Analysis of Family violence Evidence - Production API",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all API routers
app.include_router(risk_router)
app.include_router(systems_router)
app.include_router(silo_router)
app.include_router(fusion_router)
app.include_router(quarantine_router)
app.include_router(constitution_router)
app.include_router(sources_router)
app.include_router(ingest_router)
app.include_router(search_router)
app.include_router(snapshot_router)
app.include_router(enrichment_router)


# Pydantic models
class SignalCreate(BaseModel):
    content: str = Field(..., min_length=1, description="Signal content")
    source_channel: str = Field(..., description="Source of the signal")
    source_metadata: Optional[dict] = Field(None, description="Additional source metadata")


class SignalResponse(BaseModel):
    signal_id: str
    external_id: str
    status: str
    ingested_at: str


class ClassificationRequest(BaseModel):
    signal_id: str
    silo_code: str = Field(..., pattern="^Q[1-6]$")
    classification_data: dict


class PatternCreate(BaseModel):
    name: str
    pattern_type: str
    granularity: str = Field(default="atomic", pattern="^(atomic|cluster|composite|campaign)$")


class TTTPCreate(BaseModel):
    ttp_code: str
    name: str
    description: str
    harm_category: str
    mechanism: str
    medium: Optional[str] = None
    stage: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    version: str
    database: dict
    timestamp: str
    constitutional_compliance: str


# Dependency for tenant extraction
async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    try:
        return get_default_tenant_id()
    except Exception:
        raise HTTPException(status_code=500, detail="Could not determine tenant")


# Dependency for rate limiting
async def rate_limit(x_client_id: Optional[str] = Header(None)) -> str:
    """Check rate limit for client."""
    client_id = x_client_id or "anonymous"
    if not check_rate_limit(client_id):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please try again later."
        )
    return client_id


# Health endpoint
@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint."""
    db_health = check_health()

    return HealthResponse(
        status="operational",
        version="2.0.0",
        database=db_health,
        timestamp=datetime.utcnow().isoformat() + 'Z',
        constitutional_compliance="active"
    )


@app.get("/health")
async def health_check():
    """Detailed health check."""
    db_health = check_health()

    return {
        "status": "healthy" if db_health['status'] == 'healthy' else "degraded",
        "components": {
            "api": "healthy",
            "database": db_health
        },
        "version": "2.0.0",
        "constitutional_enforcement": "active"
    }


# Signal endpoints
@app.post("/api/v1/signals", response_model=SignalResponse)
async def create_signal(
    signal: SignalCreate,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """
    Ingest a new signal into the system.

    Constitutional Requirements:
    - Module 4: Signal Governance applies
    - Article 10: Survivor safety override checked
    """
    try:
        repo = SignalRepository(tenant_id)
        result = repo.create(
            content=signal.content,
            source_channel=signal.source_channel,
            source_metadata=signal.source_metadata
        )

        # Log to audit
        audit = AuditRepository(tenant_id)
        audit.log(
            action_type='signal_created',
            entity_type='signal',
            entity_id=result['signal_id'],
            user_id=client_id,
            after_state=result,
            constitutional_article='Module 4: Signal Governance'
        )

        return SignalResponse(
            signal_id=result['signal_id'],
            external_id=result['external_id'],
            status='operational',
            ingested_at=result['ingested_at']
        )

    except ConstitutionalViolation as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to create signal: {e}")
        raise HTTPException(status_code=500, detail="Failed to create signal")


@app.get("/api/v1/signals/{external_id}")
async def get_signal(
    external_id: str,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """Get signal by external ID."""
    repo = SignalRepository(tenant_id)
    signal = repo.get_by_external_id(external_id)

    if not signal:
        raise HTTPException(status_code=404, detail="Signal not found")

    # Never expose internal IDs
    return {
        "external_id": signal['external_id'],
        "status": signal['status'],
        "ingested_at": signal['ingested_at'].isoformat() + 'Z' if signal['ingested_at'] else None,
        "source_channel": signal['source_channel']
    }


@app.get("/api/v1/signals")
async def list_signals(
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """List active signals (paginated)."""
    repo = SignalRepository(tenant_id)
    signals = repo.list_active(limit=limit, offset=offset)

    return {
        "signals": [
            {
                "external_id": s['external_id'],
                "status": s['status'],
                "ingested_at": s['ingested_at'].isoformat() + 'Z' if s['ingested_at'] else None,
                "source_channel": s['source_channel']
            }
            for s in signals
        ],
        "count": len(signals),
        "limit": limit,
        "offset": offset
    }


# Classification endpoints
@app.post("/api/v1/classifications")
async def store_classification(
    classification: ClassificationRequest,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """
    Store a silo classification for a signal.

    Constitutional Requirements:
    - Article 1: Silo independence enforced
    - Module 2: Silo constitutions apply
    """
    try:
        repo = SiloClassificationRepository(tenant_id)
        result = repo.store(
            signal_id=classification.signal_id,
            silo_code=classification.silo_code,
            classification_data=classification.classification_data
        )

        return {
            "status": "stored",
            "classification_id": result['classification_id'],
            "silo_code": result['silo_code'],
            "classified_at": result['classified_at'],
            "constitutional_compliance": f"Article 1: Silo {result['silo_code']} independence preserved"
        }

    except ConstitutionalViolation as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to store classification: {e}")
        raise HTTPException(status_code=500, detail="Failed to store classification")


@app.get("/api/v1/signals/{signal_id}/classifications")
async def get_signal_classifications(
    signal_id: str,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """Get all silo classifications for a signal."""
    repo = SiloClassificationRepository(tenant_id)
    classifications = repo.get_for_signal(signal_id)

    participating_silos = [k for k, v in classifications.items() if v is not None]

    return {
        "signal_id": signal_id,
        "classifications": classifications,
        "participating_silos": participating_silos,
        "silo_count": len(participating_silos),
        "pattern_eligible": len(participating_silos) >= 3,
        "constitutional_compliance": {
            "article_1": "Silo independence preserved",
            "article_4": f"Convergence: {len(participating_silos)}/6 silos"
        }
    }


@app.get("/api/v1/signals/{signal_id}/provenance")
async def get_signal_provenance(
    signal_id: str,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """Get provenance information for a signal."""
    from .database import get_cursor
    import json

    with get_cursor() as cursor:
        # Get signal_provenance
        cursor.execute(
            """
            SELECT sp.id, sp.signal_id, sp.doc_id, sp.event_unit_id,
                   sp.source_metadata, sp.created_at, sp.created_by
            FROM signal_provenance sp
            WHERE sp.signal_id = %s
            ORDER BY sp.created_at DESC
            LIMIT 1
            """,
            (signal_id,)
        )
        prov = cursor.fetchone()

        if not prov:
            return {
                "signal_id": signal_id,
                "provenance": None,
                "message": "No provenance record found"
            }

        metadata = prov.get('source_metadata', {})
        if isinstance(metadata, str):
            metadata = json.loads(metadata)

        return {
            "signal_id": signal_id,
            "provenance": {
                "id": prov['id'],
                "doc_id": prov['doc_id'],
                "event_unit_id": prov['event_unit_id'],
                "source_metadata": metadata,
                "created_at": prov['created_at'].isoformat() if prov['created_at'] else None,
                "created_by": prov['created_by']
            }
        }


@app.get("/api/v1/signals/{signal_id}/ttp-provenance")
async def get_signal_ttp_provenance(
    signal_id: str,
    client_id: str = Depends(rate_limit)
):
    """Get TTP provenance records for a signal."""
    from .database import get_cursor

    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT tp.id, tp.ttp_id, tp.doc_id, tp.event_unit_id,
                   tp.proof_text, tp.rationale, tp.model_version,
                   tp.hash, tp.created_at,
                   t.ttp_code, t.name as ttp_name
            FROM ttp_provenance tp
            LEFT JOIN ttps t ON tp.ttp_id = t.id
            WHERE tp.signal_id = %s
            ORDER BY tp.created_at DESC
            """,
            (signal_id,)
        )
        provenance = cursor.fetchall()

        return {
            "signal_id": signal_id,
            "ttp_provenance": [
                {
                    "id": p['id'],
                    "ttp_id": p['ttp_id'],
                    "ttp_code": p.get('ttp_code'),
                    "ttp_name": p.get('ttp_name'),
                    "doc_id": p['doc_id'],
                    "event_unit_id": p['event_unit_id'],
                    "proof_text": p['proof_text'],
                    "rationale": p['rationale'],
                    "model_version": p['model_version'],
                    "hash": p['hash'],
                    "created_at": p['created_at'].isoformat() if p['created_at'] else None
                }
                for p in provenance
            ],
            "count": len(provenance)
        }


# Pattern endpoints
@app.post("/api/v1/patterns")
async def create_pattern(
    pattern: PatternCreate,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """
    Create a new pattern.

    Constitutional Requirements:
    - Article 4: Pattern requires 3+ silo convergence (verified at fusion)
    - Module 5: Pattern engine rules apply
    """
    try:
        repo = PatternRepository(tenant_id)
        result = repo.create(
            name=pattern.name,
            pattern_type=pattern.pattern_type,
            granularity=pattern.granularity,
            created_by=client_id
        )

        return {
            "status": "created",
            "pattern_id": result['pattern_id'],
            "external_id": result['external_id'],
            "pattern_code": result['pattern_code'],
            "maturity": result['maturity'],
            "created_at": result['created_at']
        }

    except Exception as e:
        logger.error(f"Failed to create pattern: {e}")
        raise HTTPException(status_code=500, detail="Failed to create pattern")


# TTP endpoints
@app.post("/api/v1/ttps")
async def create_ttp(
    ttp: TTTPCreate,
    client_id: str = Depends(rate_limit)
):
    """
    Create a new TTP entry.

    TTPs are global (not tenant-scoped).
    """
    try:
        repo = TTTRepository()
        result = repo.create(
            ttp_code=ttp.ttp_code,
            name=ttp.name,
            description=ttp.description,
            harm_category=ttp.harm_category,
            mechanism=ttp.mechanism,
            medium=ttp.medium,
            stage=ttp.stage
        )

        return {
            "status": "created",
            "ttp_id": result['ttp_id'],
            "external_id": result['external_id'],
            "ttp_code": result['ttp_code'],
            "created_at": result['created_at']
        }

    except Exception as e:
        logger.error(f"Failed to create TTP: {e}")
        raise HTTPException(status_code=500, detail="Failed to create TTP")


@app.get("/api/v1/ttps")
async def list_ttps(
    harm_category: Optional[str] = None,
    client_id: str = Depends(rate_limit)
):
    """List TTPs, optionally filtered by harm category."""
    repo = TTTRepository()

    if harm_category:
        ttps = repo.list_by_category(harm_category)
    else:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT id, external_id, ttp_code, name, harm_category,
                       mechanism, approval_status
                FROM ttps
                ORDER BY harm_category, ttp_code
                LIMIT 100
            """)
            ttps = cursor.fetchall()

    return {
        "ttps": [
            {
                "external_id": t['external_id'],
                "ttp_code": t['ttp_code'],
                "name": t['name'],
                "harm_category": t.get('harm_category'),
                "mechanism": t.get('mechanism'),
                "approval_status": t['approval_status']
            }
            for t in ttps
        ],
        "count": len(ttps)
    }


# Statistics endpoint
@app.get("/api/v1/stats")
async def get_stats(
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """Get system statistics."""
    with get_cursor() as cursor:
        # Signal counts
        cursor.execute("""
            SELECT
                COUNT(*) as total_signals,
                COUNT(*) FILTER (WHERE status = 'operational') as operational,
                COUNT(*) FILTER (WHERE status = 'emerging') as emerging,
                COUNT(*) FILTER (WHERE status = 'rejected') as rejected
            FROM signals
            WHERE tenant_id = %s
        """, (tenant_id,))
        signal_stats = cursor.fetchone()

        # Classification counts
        cursor.execute("""
            SELECT silo_code, COUNT(*) as count
            FROM silo_classifications
            WHERE tenant_id = %s
            GROUP BY silo_code
            ORDER BY silo_code
        """, (tenant_id,))
        silo_stats = {row['silo_code']: row['count'] for row in cursor.fetchall()}

        # Pattern counts
        cursor.execute("""
            SELECT maturity, COUNT(*) as count
            FROM patterns
            WHERE tenant_id = %s
            GROUP BY maturity
        """, (tenant_id,))
        pattern_stats = {row['maturity']: row['count'] for row in cursor.fetchall()}

        # TTP count (global)
        cursor.execute("SELECT COUNT(*) as count FROM ttps")
        ttp_count = cursor.fetchone()['count']

    return {
        "signals": {
            "total": signal_stats['total_signals'],
            "operational": signal_stats['operational'],
            "emerging": signal_stats['emerging'],
            "rejected": signal_stats['rejected']
        },
        "classifications_by_silo": silo_stats,
        "patterns_by_maturity": pattern_stats,
        "ttps": {
            "total": ttp_count
        },
        "constitutional_compliance": "active",
        "timestamp": datetime.utcnow().isoformat() + 'Z'
    }


# =============================================================================
# PIPELINE ENDPOINTS - Silo Classification, Fusion, Pattern Formation
# =============================================================================

class PipelineProcessRequest(BaseModel):
    """Request to process a signal through the complete pipeline."""
    signal_id: str = Field(..., description="Signal ID to process")
    content: str = Field(..., description="Signal content for processing")


@app.post("/api/v1/pipeline/classify")
async def classify_signal_pipeline(
    request: PipelineProcessRequest,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """
    Run a signal through all 6 silo classifiers.

    Constitutional Requirements:
    - Article 1: Silo independence preserved
    - Article 9: No downweighting marginalized voices
    - Article 16: Survivor testimony is legitimate evidence
    """
    try:
        from ..silos import SiloPipeline

        pipeline = SiloPipeline()
        signal = {'signal_id': request.signal_id, 'content': request.content}

        # Run through all silos
        results = pipeline.classify_signal(signal)

        # Store classifications in database
        repo = SiloClassificationRepository(tenant_id)
        stored_classifications = {}

        for silo_id, classification in results.items():
            if classification:
                stored = repo.store(
                    signal_id=request.signal_id,
                    silo_code=silo_id,
                    classification_data=classification
                )
                stored_classifications[silo_id] = stored

        participating_silos = pipeline.get_participating_silos(results)
        pattern_eligible = pipeline.is_pattern_eligible(results)

        return {
            "status": "classified",
            "signal_id": request.signal_id,
            "classifications": results,
            "stored_classifications": stored_classifications,
            "participating_silos": participating_silos,
            "silo_count": len(participating_silos),
            "pattern_eligible": pattern_eligible,
            "constitutional_compliance": {
                "article_1": "Silo independence preserved",
                "article_4": f"Convergence: {len(participating_silos)}/3 silos required",
                "article_9": "Marginalized voices not downweighted",
                "article_16": "Survivor testimony treated as legitimate evidence"
            }
        }

    except Exception as e:
        logger.error(f"Pipeline classification failed: {e}")
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")


@app.post("/api/v1/pipeline/fuse")
async def fuse_signal_pipeline(
    request: PipelineProcessRequest,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """
    Run fusion on a classified signal.

    Constitutional Requirements:
    - Article 4: Pattern eligible when 3+ silos converge
    - Article 8: Contradictions preserved, never resolved
    - Article 10: Survivor safety override
    """
    try:
        from ..fusion import FusionPipeline

        fusion_pipeline = FusionPipeline(tenant_id)

        # Run fusion
        fusion_result = fusion_pipeline.run_fusion(
            signal_id=request.signal_id,
            signal_content=request.content
        )

        return {
            "status": "fused",
            "signal_id": request.signal_id,
            "fusion": fusion_result,
            "constitutional_compliance": fusion_result.get('constitutional_compliance', {})
        }

    except Exception as e:
        logger.error(f"Pipeline fusion failed: {e}")
        raise HTTPException(status_code=500, detail=f"Fusion failed: {str(e)}")


@app.post("/api/v1/pipeline/process")
async def process_signal_complete(
    request: PipelineProcessRequest,
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """
    Complete pipeline: Classify → Fuse → Pattern Formation (if eligible).

    This is the main entry point for processing signals through the
    complete SAFE Constitutional AI pipeline.

    Constitutional Requirements:
    - Module 2: Silo Constitutions apply
    - Module 3: Cross-silo fusion with contradiction preservation
    - Module 5: Pattern formation with maturity lifecycle
    - Module 6: Non-predictive (pattern-level only, no person_id)
    """
    try:
        from ..silos import SiloPipeline
        from ..fusion import FusionPipeline
        from ..patterns import PatternPipeline

        # Step 1: Classify through all silos
        silo_pipeline = SiloPipeline()
        signal = {'signal_id': request.signal_id, 'content': request.content}
        classifications = silo_pipeline.classify_signal(signal)

        # Store classifications
        classification_repo = SiloClassificationRepository(tenant_id)
        for silo_id, classification in classifications.items():
            if classification:
                classification_repo.store(
                    signal_id=request.signal_id,
                    silo_code=silo_id,
                    classification_data=classification
                )

        # Step 2: Run fusion
        fusion_pipeline = FusionPipeline(tenant_id)
        fusion_result = fusion_pipeline.run_fusion(
            signal_id=request.signal_id,
            signal_content=request.content,
            classifications=classifications
        )

        # Step 3: Pattern formation (if eligible)
        pattern_result = None
        if fusion_result.get('pattern_eligible', False):
            try:
                from ..patterns import PatternEngine
                pattern_engine = PatternEngine(tenant_id)
                pattern_result = pattern_engine.create_pattern(
                    fusion_packet=fusion_result,
                    classifications=classifications,
                    created_by=client_id
                )
            except Exception as pe:
                logger.warning(f"Pattern formation skipped: {pe}")

        participating_silos = silo_pipeline.get_participating_silos(classifications)

        return {
            "status": "processed",
            "signal_id": request.signal_id,
            "pipeline_stages": {
                "classification": {
                    "completed": True,
                    "participating_silos": participating_silos,
                    "silo_count": len(participating_silos)
                },
                "fusion": {
                    "completed": True,
                    "maturity": fusion_result.get('maturity'),
                    "pattern_eligible": fusion_result.get('pattern_eligible'),
                    "contradictions": fusion_result.get('contradiction_count', 0),
                    "lethality_detected": fusion_result.get('lethality_detected', False)
                },
                "pattern_formation": {
                    "completed": pattern_result is not None,
                    "pattern_id": pattern_result.get('pattern_id') if pattern_result else None,
                    "pattern_code": pattern_result.get('pattern_code') if pattern_result else None
                }
            },
            "classifications": {
                silo_id: {
                    'confidence': c.get('confidence') if c else None,
                    'domain': c.get('domain') if c else None
                }
                for silo_id, c in classifications.items()
            },
            "fusion_summary": {
                "convergence_level": fusion_result.get('convergence', {}).get('convergence_level'),
                "maturity": fusion_result.get('maturity'),
                "contradictions_preserved": fusion_result.get('contradiction_count', 0),
                "gaps_detected": fusion_result.get('gap_count', 0)
            },
            "pattern": pattern_result,
            "constitutional_compliance": {
                "module_2": "Silo constitutions enforced",
                "module_3": f"Fusion maturity: {fusion_result.get('maturity')}",
                "module_5": "Pattern lifecycle applied" if pattern_result else "Pattern formation pending",
                "module_6": "Non-predictive: Pattern-level only",
                "article_1": "Silo independence preserved",
                "article_4": f"Convergence: {len(participating_silos)}/3 silos",
                "article_8": f"Contradictions preserved: {fusion_result.get('contradiction_count', 0)}",
                "article_10": f"Lethality: {'DETECTED' if fusion_result.get('lethality_detected') else 'clear'}"
            },
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }

    except Exception as e:
        logger.error(f"Complete pipeline processing failed: {e}")
        raise HTTPException(status_code=500, detail=f"Pipeline processing failed: {str(e)}")


@app.get("/api/v1/pipeline/eligible")
async def get_pattern_eligible_signals(
    limit: int = Query(default=50, le=100),
    tenant_id: str = Depends(get_tenant_id),
    client_id: str = Depends(rate_limit)
):
    """Get all signals that are pattern-eligible (3+ silo convergence)."""
    try:
        fusion_repo = FusionStateRepository(tenant_id)
        eligible = fusion_repo.get_pattern_eligible(limit=limit)

        return {
            "pattern_eligible_signals": [
                {
                    "signal_id": e.get('signal_id'),
                    "convergence_count": e.get('convergence_count'),
                    "participating_silos": e.get('participating_silos'),
                    "fused_at": e.get('fused_at')
                }
                for e in eligible
            ],
            "count": len(eligible),
            "constitutional_compliance": {
                "article_4": f"All signals have 3+ silo convergence"
            }
        }

    except Exception as e:
        logger.error(f"Failed to get pattern-eligible signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Run with: uvicorn safe_engine.backend.api.main:app --reload --port 8000
