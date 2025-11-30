"""
SAFE Risk Geometry API Routes
Module 7: Risk Configuration Detection + Output Safety

Constitutional Requirements:
- Module 6: Pattern-level only, NEVER person_id
- Article 10: Survivor safety override
- Article 13: Categories NOT scores
"""

import logging
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, HTTPException, Depends, Header, Query
from pydantic import BaseModel, Field

from ..risk_geometry import (
    RiskGeometryEngine,
    RiskCategory,
    LethalityMarker,
    LETHALITY_MARKERS,
    DriftDetector,
    OutputSafetyLayer,
    OutputRole,
    OUTPUT_FILTERS
)
from ..constitutional import ConstitutionalViolation

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1/risk", tags=["Risk Geometry"])


# Pydantic models
class RiskAnalyzeRequest(BaseModel):
    """Request to analyze a signal for risk configuration."""
    signal_id: str = Field(..., description="Signal ID to analyze")
    signal_content: str = Field(..., description="Signal content")
    fusion_data: dict = Field(default_factory=dict, description="Fusion data from pipeline")
    silo_id: Optional[str] = Field(None, pattern="^Q[1-6]$", description="Source silo")


class OutputGenerateRequest(BaseModel):
    """Request to generate role-based output."""
    pattern_data: dict = Field(..., description="Pattern data to transform")
    risk_config: Optional[dict] = Field(None, description="Risk configuration data")
    fusion_data: Optional[dict] = Field(None, description="Fusion data")
    role: Optional[str] = Field(None, description="Explicit role override")
    user_context: Optional[dict] = Field(None, description="User context for role detection")


class ContentScanRequest(BaseModel):
    """Request to scan content for lethality markers."""
    content: str = Field(..., description="Content to scan")
    silo_id: Optional[str] = Field(None, pattern="^Q[1-6]$", description="Source silo for filtering")


class DriftCheckRequest(BaseModel):
    """Request to check data for predictive drift."""
    data: dict = Field(..., description="Data to check")
    context: str = Field(default="", description="Context description")


# Dependency for tenant extraction
async def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> str:
    """Extract tenant ID from header or use default."""
    if x_tenant_id:
        return x_tenant_id
    return "default"


# =============================================================================
# RISK GEOMETRY ENDPOINTS
# =============================================================================

@router.get("/lethality-markers")
async def list_lethality_markers():
    """
    List all research-validated lethality markers.

    These markers are from validated risk factors identified in
    domestic violence homicide reviews.

    Constitutional Note: Markers are categorical, NOT predictive.
    """
    markers = []
    for marker_id, marker in LETHALITY_MARKERS.items():
        markers.append({
            "marker_id": marker.marker_id,
            "name": marker.name,
            "description": marker.description,
            "weight": marker.weight,  # Category, not score
            "source_silos": marker.source_silos,
            "pattern_count": len(marker.patterns)
        })

    return {
        "lethality_markers": markers,
        "count": len(markers),
        "constitutional_note": "Markers are categorical (critical/high/elevated), NOT numeric scores",
        "source": "Research-validated risk factors from homicide reviews"
    }


@router.post("/scan")
async def scan_for_lethality(
    request: ContentScanRequest,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Scan content for lethality markers.

    Returns categorical markers, NOT predictive scores.

    Constitutional Requirements:
    - Module 6: Pattern-level only, no person_id
    - Article 13: Categories NOT scores
    """
    try:
        engine = RiskGeometryEngine(tenant_id)
        detected = engine.detect_lethality_markers(
            content=request.content,
            silo_id=request.silo_id
        )

        # Categorize by weight
        critical = [m for m in detected if m.get('weight') == 'critical']
        high = [m for m in detected if m.get('weight') == 'high']
        elevated = [m for m in detected if m.get('weight') == 'elevated']

        return {
            "status": "scanned",
            "markers_detected": len(detected),
            "has_critical": len(critical) > 0,
            "has_high": len(high) > 0,
            "survivor_safety_triggered": len(critical) > 0,
            "markers": {
                "critical": critical,
                "high": high,
                "elevated": elevated
            },
            "constitutional_compliance": {
                "module_6": "Pattern-level only, no person profiling",
                "article_10": "Survivor safety override active" if len(critical) > 0 else "Monitoring",
                "article_13": "Categorical weights, not numeric scores"
            },
            "scanned_at": datetime.utcnow().isoformat() + 'Z'
        }

    except Exception as e:
        logger.error(f"Lethality scan failed: {e}")
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@router.post("/analyze")
async def analyze_risk_configuration(
    request: RiskAnalyzeRequest,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Analyze signal for risk configuration.

    Returns categorical configuration, NOT predictive score.

    Constitutional Requirements:
    - Module 6: Pattern-level only, NEVER person_id
    - Article 10: Survivor safety override
    - Article 13: Categories NOT scores
    """
    try:
        engine = RiskGeometryEngine(tenant_id)

        # Analyze configuration
        config = engine.analyze_configuration(
            fusion_data=request.fusion_data,
            signal_id=request.signal_id,
            signal_content=request.signal_content
        )

        return {
            "status": "analyzed",
            "signal_id": request.signal_id,
            "configuration": config,
            "risk_category": config.get('category'),
            "lethality_markers": config.get('lethality_markers', []),
            "survivor_safety_triggered": config.get('survivor_safety_triggered', False),
            "constitutional_compliance": config.get('constitutional_compliance', {}),
            "analyzed_at": config.get('detected_at')
        }

    except ConstitutionalViolation as e:
        raise HTTPException(status_code=403, detail=f"Constitutional violation: {str(e)}")
    except ValueError as e:
        # Module 6 violation - person_id detected
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Risk analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/categories")
async def list_risk_categories():
    """
    List available risk configuration categories.

    Categories describe configurations, NOT predictions (Article 13).
    """
    categories = [
        {
            "category": RiskCategory.LETHAL_CONFIGURATION.value,
            "description": "Critical lethality markers detected - highest concern",
            "triggers_safety_override": True
        },
        {
            "category": RiskCategory.ESCALATION_PATTERN.value,
            "description": "Escalating severity or frequency pattern",
            "triggers_safety_override": False
        },
        {
            "category": RiskCategory.SYSTEM_EXPLOITATION.value,
            "description": "Institutional system exploitation detected",
            "triggers_safety_override": False
        },
        {
            "category": RiskCategory.COERCIVE_CLUSTER.value,
            "description": "Coercive control pattern cluster",
            "triggers_safety_override": False
        },
        {
            "category": RiskCategory.ISOLATION_PATTERN.value,
            "description": "Social isolation pattern detected",
            "triggers_safety_override": False
        },
        {
            "category": RiskCategory.ECONOMIC_CONTROL.value,
            "description": "Financial abuse configuration",
            "triggers_safety_override": False
        },
        {
            "category": RiskCategory.CHILD_WEAPONIZATION.value,
            "description": "Using children as leverage",
            "triggers_safety_override": True
        },
        {
            "category": RiskCategory.TECHNOLOGY_ABUSE.value,
            "description": "Technology-facilitated abuse",
            "triggers_safety_override": False
        }
    ]

    return {
        "categories": categories,
        "count": len(categories),
        "constitutional_note": "Categories describe configurations, NOT predictions"
    }


# =============================================================================
# DRIFT DETECTION ENDPOINTS
# =============================================================================

@router.post("/drift/check")
async def check_for_drift(
    request: DriftCheckRequest,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Check data for predictive drift indicators.

    Monitors for Module 6 compliance - ensures no predictive
    creep (person_id, risk_score, probability, etc.)
    """
    try:
        detector = DriftDetector(tenant_id)
        alerts = detector.check_for_drift(
            data=request.data,
            context=request.context
        )

        return {
            "status": "checked",
            "drift_detected": len(alerts) > 0,
            "alert_count": len(alerts),
            "alerts": alerts,
            "constitutional_compliance": {
                "module_6": "Drift monitoring active",
                "status": "VIOLATION" if len(alerts) > 0 else "COMPLIANT"
            },
            "checked_at": datetime.utcnow().isoformat() + 'Z'
        }

    except Exception as e:
        logger.error(f"Drift check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Drift check failed: {str(e)}")


@router.get("/drift/alerts")
async def get_drift_alerts(
    limit: int = Query(default=50, le=100),
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Get recent drift detection alerts.

    Use to monitor for predictive creep in the system.
    """
    try:
        detector = DriftDetector(tenant_id)
        alerts = detector.get_recent_alerts(limit=limit)

        return {
            "alerts": alerts,
            "count": len(alerts),
            "limit": limit,
            "constitutional_note": "Module 6 drift monitoring"
        }

    except Exception as e:
        logger.error(f"Failed to get drift alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# OUTPUT SAFETY ENDPOINTS
# =============================================================================

@router.get("/output/roles")
async def list_output_roles():
    """
    List available output roles and their characteristics.

    Role determines what information is included in output.
    Article 10: Defaults to SURVIVOR for safety.
    """
    roles = [
        {
            "role": OutputRole.SURVIVOR.value,
            "description": "Recognition language only - safe for survivors",
            "includes_lethality": False,
            "includes_ttp_codes": False,
            "includes_operational_detail": False,
            "is_default": True
        },
        {
            "role": OutputRole.PRACTITIONER.value,
            "description": "Full pattern detail for professionals",
            "includes_lethality": True,
            "includes_ttp_codes": True,
            "includes_operational_detail": True,
            "is_default": False
        },
        {
            "role": OutputRole.RESEARCHER.value,
            "description": "Anonymized data for research",
            "includes_lethality": True,
            "includes_ttp_codes": False,
            "includes_operational_detail": False,
            "is_default": False
        },
        {
            "role": OutputRole.PUBLIC.value,
            "description": "General educational information",
            "includes_lethality": False,
            "includes_ttp_codes": False,
            "includes_operational_detail": False,
            "is_default": False
        }
    ]

    return {
        "roles": roles,
        "count": len(roles),
        "constitutional_note": "Article 10: Defaults to SURVIVOR if uncertain",
        "output_filters": list(OUTPUT_FILTERS.keys())
    }


@router.post("/output/generate")
async def generate_role_output(
    request: OutputGenerateRequest,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Generate role-appropriate output for pattern data.

    Constitutional Requirements:
    - Article 10: Defaults to survivor-safe if role uncertain
    - Dual-use prevention: Operational details filtered for non-practitioners
    """
    try:
        output_layer = OutputSafetyLayer(tenant_id)

        result = output_layer.generate_output(
            pattern_data=request.pattern_data,
            risk_config=request.risk_config,
            fusion_data=request.fusion_data,
            user_context=request.user_context,
            explicit_role=request.role
        )

        return {
            "status": "generated",
            "output": result,
            "role_used": result.get('role'),
            "constitutional_compliance": result.get('constitutional_compliance', {}),
            "generated_at": result.get('generated_at')
        }

    except ConstitutionalViolation as e:
        raise HTTPException(status_code=403, detail=f"Constitutional violation: {str(e)}")
    except Exception as e:
        logger.error(f"Output generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Output generation failed: {str(e)}")


@router.post("/output/survivor-safe")
async def generate_survivor_safe_output(
    pattern_data: dict,
    risk_config: Optional[dict] = None
):
    """
    Generate survivor-safe output (recognition language only).

    ALWAYS safe for survivors - no TTP codes, lethality markers,
    or operational details.

    Constitutional Requirements:
    - Article 10: Survivor safety override always active
    """
    try:
        from ..risk_geometry import SurvivorSafeOutputGenerator

        generator = SurvivorSafeOutputGenerator()
        result = generator.generate(
            pattern_data=pattern_data,
            risk_config=risk_config
        )

        return {
            "status": "generated",
            "output": result,
            "role": "survivor",
            "safety_guaranteed": True,
            "constitutional_compliance": result.get('constitutional_compliance', {})
        }

    except Exception as e:
        logger.error(f"Survivor-safe output generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/output/practitioner")
async def generate_practitioner_output(
    pattern_data: dict,
    risk_config: Optional[dict] = None,
    fusion_data: Optional[dict] = None,
    x_practitioner_verified: Optional[str] = Header(None)
):
    """
    Generate practitioner output (full pattern detail).

    Requires practitioner verification header.
    Includes lethality markers, TTP codes, and operational details.
    """
    # Verify practitioner access
    if not x_practitioner_verified:
        raise HTTPException(
            status_code=403,
            detail="Practitioner verification required. Set X-Practitioner-Verified header."
        )

    try:
        from ..risk_geometry import PractitionerOutputGenerator

        generator = PractitionerOutputGenerator()
        result = generator.generate(
            pattern_data=pattern_data,
            risk_config=risk_config,
            fusion_data=fusion_data
        )

        return {
            "status": "generated",
            "output": result,
            "role": "practitioner",
            "full_detail": True,
            "verification": "practitioner_verified"
        }

    except Exception as e:
        logger.error(f"Practitioner output generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# INTEGRATED PIPELINE ENDPOINT
# =============================================================================

@router.post("/pipeline/analyze")
async def analyze_signal_with_output(
    signal_id: str,
    signal_content: str,
    fusion_data: Optional[dict] = None,
    role: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """
    Complete risk analysis pipeline with role-based output.

    Steps:
    1. Scan for lethality markers
    2. Analyze risk configuration
    3. Generate role-appropriate output

    Constitutional Requirements:
    - Module 6: Pattern-level only, NEVER person_id
    - Article 10: Survivor safety override
    - Article 13: Categories NOT scores
    """
    try:
        engine = RiskGeometryEngine(tenant_id)
        output_layer = OutputSafetyLayer(tenant_id)

        # Step 1: Scan for lethality markers
        lethality_markers = engine.detect_lethality_markers(signal_content)

        # Step 2: Analyze risk configuration
        risk_config = engine.analyze_configuration(
            fusion_data=fusion_data or {},
            signal_id=signal_id,
            signal_content=signal_content
        )

        # Step 3: Generate role-appropriate output
        pattern_data = {
            "signal_id": signal_id,
            "lethality_markers": lethality_markers,
            "risk_category": risk_config.get('category'),
            "fusion_data": fusion_data
        }

        output = output_layer.generate_output(
            pattern_data=pattern_data,
            risk_config=risk_config,
            fusion_data=fusion_data,
            explicit_role=role
        )

        return {
            "status": "analyzed",
            "signal_id": signal_id,
            "risk_configuration": risk_config,
            "output": output,
            "pipeline_summary": {
                "lethality_markers_detected": len(lethality_markers),
                "has_critical_markers": risk_config.get('has_critical_markers', False),
                "survivor_safety_triggered": risk_config.get('survivor_safety_triggered', False),
                "output_role": output.get('role'),
                "category": risk_config.get('category')
            },
            "constitutional_compliance": {
                "module_6": "Pattern-level only, no person_id",
                "article_10": "Survivor safety override active" if risk_config.get('survivor_safety_triggered') else "Monitoring",
                "article_13": "Categorical classification, not predictive scoring"
            },
            "analyzed_at": datetime.utcnow().isoformat() + 'Z'
        }

    except ConstitutionalViolation as e:
        raise HTTPException(status_code=403, detail=f"Constitutional violation: {str(e)}")
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Risk pipeline failed: {e}")
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {str(e)}")
