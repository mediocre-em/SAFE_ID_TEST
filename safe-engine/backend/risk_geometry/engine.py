"""
SAFE Risk Geometry Engine
Module 7: Risk Configuration Detection

Constitutional Requirements:
- NON-PREDICTIVE: Pattern-level only, NEVER person_id (Module 6)
- Configurations describe co-occurring patterns, NOT predictions
- Categories NOT scores (Article 13)
- Survivor safety override takes precedence (Article 10)
- No individual risk scoring or profiling

Risk Geometry Concepts:
- Configuration: A spatial arrangement of co-occurring patterns
- Lethality Markers: Patterns strongly associated with fatal outcomes
- Escalation Sequences: Temporal progressions indicating increasing danger
- System Exploitation: Patterns of institutional gap exploitation
"""

import logging
import re
from typing import Dict, List, Optional, Set
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum

from ..constitutional import (
    module_6_non_predictive,
    article_10_survivor_safety_override,
    audit_trail
)

logger = logging.getLogger(__name__)


class RiskCategory(Enum):
    """
    Risk configuration categories (NOT scores).
    Per Article 13: Categories describe configurations, not predictions.
    """
    LETHAL_CONFIGURATION = "lethal_configuration"
    ESCALATION_PATTERN = "escalation_pattern"
    SYSTEM_EXPLOITATION = "system_exploitation"
    COERCIVE_CLUSTER = "coercive_cluster"
    ISOLATION_PATTERN = "isolation_pattern"
    ECONOMIC_CONTROL = "economic_control"
    CHILD_WEAPONIZATION = "child_weaponization"
    TECHNOLOGY_ABUSE = "technology_abuse"


@dataclass
class LethalityMarker:
    """
    Lethality markers from research evidence.
    Based on validated risk factors from homicide reviews.
    """
    marker_id: str
    name: str
    description: str
    source_silos: List[str]  # Which silos can detect this
    weight: str  # 'critical', 'high', 'elevated' - categorical only
    patterns: List[str] = field(default_factory=list)


# Research-validated lethality markers
LETHALITY_MARKERS = {
    'strangulation': LethalityMarker(
        marker_id='LM001',
        name='Non-Fatal Strangulation',
        description='History of strangulation/choking - 7x increased homicide risk',
        source_silos=['Q1', 'Q3', 'Q4'],
        weight='critical',
        patterns=['choking', 'strangling', 'choked', 'couldn\'t breathe', 'grabbed throat',
                 'hands around neck', 'pressure on neck', 'cut off air']
    ),
    'weapons': LethalityMarker(
        marker_id='LM002',
        name='Weapon Access/Threats',
        description='Access to weapons or threats with weapons',
        source_silos=['Q1', 'Q3', 'Q4'],
        weight='critical',
        patterns=['gun', 'knife', 'weapon', 'threatened to kill', 'will kill you',
                 'firearm', 'shoot', 'stab', 'armed']
    ),
    'threats_to_kill': LethalityMarker(
        marker_id='LM003',
        name='Death Threats',
        description='Explicit threats to kill victim or self',
        source_silos=['Q3', 'Q4'],
        weight='critical',
        patterns=['kill you', 'kill myself', 'murder', 'death threat', 'end your life',
                 'won\'t survive', 'you\'re dead', 'kill us both']
    ),
    'separation_danger': LethalityMarker(
        marker_id='LM004',
        name='Separation/Leaving',
        description='Recent or attempted separation - highest danger period',
        source_silos=['Q1', 'Q3', 'Q4'],
        weight='critical',
        patterns=['left him', 'leaving', 'separation', 'divorce', 'moved out',
                 'restraining order', 'protection order', 'fled', 'escaped']
    ),
    'obsessive_jealousy': LethalityMarker(
        marker_id='LM005',
        name='Obsessive Jealousy/Stalking',
        description='Extreme jealousy, stalking, or surveillance behaviors',
        source_silos=['Q3', 'Q4'],
        weight='high',
        patterns=['stalking', 'following', 'tracking', 'jealous', 'obsessed',
                 'checking phone', 'GPS tracker', 'monitoring', 'watching']
    ),
    'forced_sex': LethalityMarker(
        marker_id='LM006',
        name='Sexual Violence',
        description='Forced sex or sexual coercion',
        source_silos=['Q3', 'Q4'],
        weight='high',
        patterns=['forced sex', 'rape', 'sexual assault', 'made me have sex',
                 'wouldn\'t take no', 'coerced', 'pressured into sex']
    ),
    'child_threats': LethalityMarker(
        marker_id='LM007',
        name='Threats Involving Children',
        description='Threats to harm, take, or use children',
        source_silos=['Q3', 'Q4', 'Q5'],
        weight='critical',
        patterns=['take the kids', 'never see children', 'hurt the kids',
                 'harm children', 'custody threats', 'using children']
    ),
    'escalating_violence': LethalityMarker(
        marker_id='LM008',
        name='Escalating Physical Violence',
        description='Increasing severity or frequency of violence',
        source_silos=['Q3', 'Q4'],
        weight='high',
        patterns=['getting worse', 'more violent', 'escalating', 'more frequent',
                 'hospitalized', 'broke bones', 'severe injuries']
    ),
    'controlling_daily': LethalityMarker(
        marker_id='LM009',
        name='Extreme Control',
        description='Controls most or all daily activities',
        source_silos=['Q3', 'Q4'],
        weight='elevated',
        patterns=['controls everything', 'can\'t leave house', 'no access to money',
                 'isolated from family', 'monitors all activities', 'permission for everything']
    ),
    'prior_dv': LethalityMarker(
        marker_id='LM010',
        name='Prior DV History',
        description='History of domestic violence with others',
        source_silos=['Q1', 'Q4'],
        weight='high',
        patterns=['previous partner', 'ex wife', 'past violence', 'history of abuse',
                 'prior restraining order', 'previous charges']
    ),
}


@dataclass
class RiskConfiguration:
    """
    A non-predictive risk configuration.
    Describes the spatial arrangement of co-occurring patterns.
    NEVER tied to person_id - pattern-level only.
    """
    configuration_id: str
    category: RiskCategory
    detected_markers: List[str]
    pattern_ids: List[str]  # Pattern-level only
    signal_ids: List[str]   # For traceability
    silo_sources: List[str]
    description: str
    detected_at: str
    constitutional_compliance: Dict


class RiskGeometryEngine:
    """
    Non-predictive risk configuration detection.

    Constitutional Guarantees:
    - NEVER uses person_id in calculations
    - Pattern-level analysis only
    - Categories not scores
    - Survivor safety override always active
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.lethality_markers = LETHALITY_MARKERS
        self._blocked_fields = {'person_id', 'individual_id', 'victim_id', 'perpetrator_id'}

    @module_6_non_predictive
    def _validate_non_predictive(self, data: Dict) -> bool:
        """
        Module 6: Ensure no person-level data enters risk calculations.
        Raises exception if person_id detected.
        """
        def check_recursive(obj, path=""):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if key.lower() in self._blocked_fields:
                        raise ValueError(
                            f"CONSTITUTIONAL VIOLATION: person_id detected at {path}.{key}. "
                            "Module 6 prohibits person-level risk calculations."
                        )
                    check_recursive(value, f"{path}.{key}")
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    check_recursive(item, f"{path}[{i}]")

        check_recursive(data)
        return True

    def detect_lethality_markers(self, content: str,
                                  silo_id: Optional[str] = None) -> List[Dict]:
        """
        Detect lethality markers in content.
        Returns categorical markers, NOT scores.
        """
        content_lower = content.lower()
        detected = []

        for marker_id, marker in self.lethality_markers.items():
            # Check if this silo can detect this marker
            if silo_id and silo_id not in marker.source_silos:
                continue

            # Check for pattern matches
            matches = []
            for pattern in marker.patterns:
                if pattern.lower() in content_lower:
                    matches.append(pattern)

            if matches:
                detected.append({
                    'marker_id': marker.marker_id,
                    'marker_name': marker.name,
                    'description': marker.description,
                    'weight': marker.weight,  # Category, not score
                    'matched_patterns': matches,
                    'source_silo': silo_id,
                    'constitutional_note': 'Pattern-level detection only, no individual profiling'
                })

        return detected

    def detect_escalation_sequence(self, signals: List[Dict]) -> Optional[Dict]:
        """
        Detect temporal escalation patterns across signals.
        Returns configuration, NOT prediction.
        """
        if len(signals) < 2:
            return None

        # Sort by timestamp
        sorted_signals = sorted(signals, key=lambda s: s.get('created_at', ''))

        # Analyze severity progression
        severity_progression = []
        for signal in sorted_signals:
            lethality = signal.get('fusion_data', {}).get('lethality_markers', [])
            marker_count = len(lethality)
            has_critical = any(m.get('weight') == 'critical' for m in lethality)
            severity_progression.append({
                'signal_id': signal.get('external_id'),
                'marker_count': marker_count,
                'has_critical': has_critical,
                'timestamp': signal.get('created_at')
            })

        # Check for escalation pattern
        is_escalating = False
        if len(severity_progression) >= 2:
            # Simple check: is marker count or severity increasing?
            for i in range(1, len(severity_progression)):
                prev = severity_progression[i-1]
                curr = severity_progression[i]
                if curr['marker_count'] > prev['marker_count']:
                    is_escalating = True
                if curr['has_critical'] and not prev['has_critical']:
                    is_escalating = True

        if is_escalating:
            return {
                'escalation_detected': True,
                'progression': severity_progression,
                'pattern_description': 'Increasing severity or frequency of lethality markers',
                'constitutional_note': 'Configuration description, not prediction',
                'category': RiskCategory.ESCALATION_PATTERN.value
            }

        return None

    def detect_system_exploitation(self, patterns: List[Dict]) -> List[Dict]:
        """
        Detect patterns of institutional system exploitation.
        """
        exploitation_patterns = []

        system_keywords = {
            'court': ['court', 'judge', 'custody', 'family court', 'legal'],
            'police': ['police', 'law enforcement', 'arrest', 'charges', 'report'],
            'financial': ['bank', 'credit', 'money', 'accounts', 'financial'],
            'medical': ['doctor', 'hospital', 'medical', 'health', 'medication'],
            'immigration': ['visa', 'immigration', 'deportation', 'status'],
            'child_services': ['cps', 'child services', 'dcfs', 'child welfare']
        }

        for pattern in patterns:
            q5_data = pattern.get('q5_classification', {})
            systems_involved = q5_data.get('systems_identified', [])

            if systems_involved:
                exploitation_patterns.append({
                    'pattern_id': pattern.get('pattern_id'),
                    'systems_exploited': systems_involved,
                    'category': RiskCategory.SYSTEM_EXPLOITATION.value,
                    'constitutional_note': 'Pattern-level only'
                })

        return exploitation_patterns

    @article_10_survivor_safety_override
    @audit_trail("analyze_configuration", "risk")
    def analyze_configuration(self,
                             fusion_data: Dict,
                             signal_id: str,
                             signal_content: str) -> Dict:
        """
        Analyze signal for risk configuration.

        Returns categorical configuration, NOT predictive score.
        Article 10: Survivor safety override active.
        """
        # Validate non-predictive compliance
        self._validate_non_predictive(fusion_data)

        # Detect lethality markers from content
        lethality_markers = self.detect_lethality_markers(signal_content)

        # Get markers from fusion data
        fusion_markers = fusion_data.get('lethality_markers', [])

        # Combine and deduplicate
        all_markers = lethality_markers + [
            {'marker_name': m, 'source': 'fusion'} for m in fusion_markers
        ]

        # Determine configuration category
        has_critical = any(
            m.get('weight') == 'critical' for m in lethality_markers
        )
        has_high = any(
            m.get('weight') == 'high' for m in lethality_markers
        )

        if has_critical:
            category = RiskCategory.LETHAL_CONFIGURATION
        elif has_high:
            category = RiskCategory.ESCALATION_PATTERN
        elif fusion_data.get('q5_classification'):
            category = RiskCategory.SYSTEM_EXPLOITATION
        else:
            category = RiskCategory.COERCIVE_CLUSTER

        configuration = RiskConfiguration(
            configuration_id=f"cfg_{signal_id[:8]}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            category=category,
            detected_markers=[m.get('marker_id', m.get('marker_name', 'unknown'))
                             for m in all_markers],
            pattern_ids=[],  # Will be linked after pattern formation
            signal_ids=[signal_id],
            silo_sources=fusion_data.get('convergence', {}).get('participating_silos', []),
            description=self._generate_configuration_description(category, all_markers),
            detected_at=datetime.utcnow().isoformat() + 'Z',
            constitutional_compliance={
                'module_6': 'Pattern-level only, no person_id',
                'article_10': 'Survivor safety override active' if has_critical else 'Monitoring',
                'article_13': 'Category-based, no numeric scores'
            }
        )

        return {
            'configuration_id': configuration.configuration_id,
            'category': configuration.category.value,
            'lethality_markers': lethality_markers,
            'marker_count': len(all_markers),
            'has_critical_markers': has_critical,
            'has_high_markers': has_high,
            'survivor_safety_triggered': has_critical,
            'description': configuration.description,
            'silo_sources': configuration.silo_sources,
            'detected_at': configuration.detected_at,
            'constitutional_compliance': configuration.constitutional_compliance
        }

    def _generate_configuration_description(self,
                                           category: RiskCategory,
                                           markers: List[Dict]) -> str:
        """Generate human-readable configuration description."""
        marker_names = [m.get('marker_name', 'Unknown') for m in markers[:3]]

        descriptions = {
            RiskCategory.LETHAL_CONFIGURATION:
                f"Critical lethality configuration detected: {', '.join(marker_names)}",
            RiskCategory.ESCALATION_PATTERN:
                f"Escalation pattern identified involving: {', '.join(marker_names)}",
            RiskCategory.SYSTEM_EXPLOITATION:
                "System exploitation pattern detected across institutional boundaries",
            RiskCategory.COERCIVE_CLUSTER:
                f"Coercive control cluster detected: {', '.join(marker_names)}",
            RiskCategory.ISOLATION_PATTERN:
                "Isolation pattern detected - restricting social connections",
            RiskCategory.ECONOMIC_CONTROL:
                "Economic control configuration - financial abuse patterns",
            RiskCategory.CHILD_WEAPONIZATION:
                "Child weaponization pattern - using children as leverage",
            RiskCategory.TECHNOLOGY_ABUSE:
                "Technology-facilitated abuse configuration detected"
        }

        return descriptions.get(category, "Risk configuration detected")


class DriftDetector:
    """
    Monitor for predictive creep in risk calculations.
    Ensures Module 6 compliance over time.
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.alerts = []
        self.blocked_patterns = [
            r'person_id',
            r'individual_id',
            r'victim_\d+',
            r'perpetrator_\d+',
            r'risk_score',
            r'prediction',
            r'likelihood',
            r'probability',
            r'forecast'
        ]

    def check_for_drift(self, data: Dict, context: str = "") -> List[Dict]:
        """
        Check data for predictive drift indicators.
        Returns list of alerts if violations detected.
        """
        alerts = []
        data_str = str(data).lower()

        for pattern in self.blocked_patterns:
            if re.search(pattern, data_str):
                alerts.append({
                    'type': 'predictive_drift',
                    'pattern_detected': pattern,
                    'context': context,
                    'severity': 'HIGH',
                    'timestamp': datetime.utcnow().isoformat() + 'Z',
                    'message': f"Module 6 violation: Predictive pattern '{pattern}' detected in {context}"
                })

        # Check for numeric risk scores
        if 'score' in data_str and any(char.isdigit() for char in data_str):
            # Allow categorical weights, block numeric scores
            alerts.append({
                'type': 'numeric_scoring',
                'context': context,
                'severity': 'MEDIUM',
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'message': "Potential numeric risk scoring detected - review for Article 13 compliance"
            })

        self.alerts.extend(alerts)
        return alerts

    def get_recent_alerts(self, limit: int = 50) -> List[Dict]:
        """Get recent drift detection alerts."""
        return self.alerts[-limit:]

    def clear_alerts(self):
        """Clear processed alerts."""
        self.alerts = []
