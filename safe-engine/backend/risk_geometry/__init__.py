"""
SAFE Risk Geometry Module
Module 7: Risk Configuration Detection + Output Safety

Provides:
- RiskGeometryEngine: Non-predictive risk configuration detection
- LethalityMarker detection (strangulation, weapons, threats)
- DriftDetector: Monitors for predictive creep
- OutputSafetyLayer: Role-based output generation
- SurvivorSafeOutputGenerator: Recognition language only
- PractitionerOutputGenerator: Full detail for professionals
- DualUsePreventionFilter: Blocks operational details

Constitutional Compliance:
- Module 6: Pattern-level only, NEVER person_id
- Article 10: Survivor safety override
- Article 13: Categories NOT scores
"""

from .engine import (
    RiskGeometryEngine,
    RiskCategory,
    LethalityMarker,
    RiskConfiguration,
    DriftDetector,
    LETHALITY_MARKERS
)

from .output_safety import (
    OutputSafetyLayer,
    OutputRole,
    OutputFilter,
    RoleDetector,
    SurvivorSafeOutputGenerator,
    PractitionerOutputGenerator,
    DualUsePreventionFilter,
    OUTPUT_FILTERS
)

__all__ = [
    # Risk Geometry
    'RiskGeometryEngine',
    'RiskCategory',
    'LethalityMarker',
    'RiskConfiguration',
    'DriftDetector',
    'LETHALITY_MARKERS',
    # Output Safety
    'OutputSafetyLayer',
    'OutputRole',
    'OutputFilter',
    'RoleDetector',
    'SurvivorSafeOutputGenerator',
    'PractitionerOutputGenerator',
    'DualUsePreventionFilter',
    'OUTPUT_FILTERS'
]
