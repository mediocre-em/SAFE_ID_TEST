"""
SAFE Pattern Engine - Production Implementation
Module 5: Pattern Formation & Lifecycle

Creates and manages patterns from fused signals.

Constitutional Requirements:
- Patterns require 3+ silo convergence (Article 4)
- Pattern maturity lifecycle (Module 3 F4)
- Non-predictive: Pattern-level only, NEVER person_id (Module 6)
- Preserve minority/emerging patterns (Article 9)
- Risk geometry at pattern-level only
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime
import json

from ..constitutional import (
    article_4_convergence_requirement,
    module_6_non_predictive,
    audit_trail
)
from ..database import PatternRepository, FusionStateRepository

logger = logging.getLogger(__name__)


# Pattern Granularity Levels
GRANULARITY_LEVELS = {
    'atomic': {
        'description': 'Single TTP or behavior',
        'min_signals': 1
    },
    'cluster': {
        'description': 'Related TTPs forming a behavioral cluster',
        'min_signals': 3
    },
    'composite': {
        'description': 'Multiple clusters forming a composite pattern',
        'min_signals': 5
    },
    'campaign': {
        'description': 'Time-sequenced composite patterns',
        'min_signals': 10
    }
}


class PatternEngine:
    """
    Pattern formation and lifecycle management.

    Constitutional Requirements:
    - Patterns at pattern-level ONLY (Module 6)
    - No person_id in pattern data
    - Maturity lifecycle: Emerging → Provisional → Validated → Settled
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.pattern_repo = PatternRepository(tenant_id)
        self.fusion_repo = FusionStateRepository(tenant_id)

    @article_4_convergence_requirement(min_silos=3)
    def check_pattern_eligibility(self, fusion_packet: Dict) -> bool:
        """
        Check if fusion packet is eligible for pattern formation.

        Article 4: Requires 3+ independent silo classifications.
        """
        return fusion_packet.get('pattern_eligible', False)

    @module_6_non_predictive
    def extract_pattern_features(self, fusion_packet: Dict,
                                classifications: Dict[str, Optional[Dict]]) -> Dict:
        """
        Extract pattern-level features from fusion packet.

        Module 6: Pattern-level only, NEVER person_id
        """
        features = {
            'convergence_level': fusion_packet['convergence']['convergence_level'],
            'silo_count': fusion_packet['convergence']['silo_count'],
            'participating_silos': fusion_packet['convergence']['participating_silos'],
            'maturity': fusion_packet['maturity'],
            'has_lethality_markers': fusion_packet.get('lethality_detected', False),
            'ttps': [],
            'systems_involved': [],
            'interventions': [],
            'themes': []
        }

        # Extract TTPs from Q4
        q4 = classifications.get('Q4')
        if q4:
            features['ttps'] = q4.get('ttps_detected', [])
            features['lethality_markers'] = q4.get('lethality_markers', [])

        # Extract systems from Q5
        q5 = classifications.get('Q5')
        if q5:
            features['systems_involved'] = q5.get('systems_identified', [])

        # Extract interventions from Q6
        q6 = classifications.get('Q6')
        if q6:
            features['interventions'] = q6.get('interventions_identified', [])

        # Extract experience themes from Q3
        q3 = classifications.get('Q3')
        if q3:
            features['themes'] = q3.get('experience_themes', [])
            features['emotional_impacts'] = q3.get('emotional_impacts', [])

        return features

    def determine_granularity(self, features: Dict) -> str:
        """
        Determine pattern granularity based on features.
        """
        ttp_count = len(features.get('ttps', []))
        system_count = len(features.get('systems_involved', []))
        theme_count = len(features.get('themes', []))

        total_features = ttp_count + system_count + theme_count

        if total_features >= 10:
            return 'campaign'
        elif total_features >= 5:
            return 'composite'
        elif total_features >= 3:
            return 'cluster'
        else:
            return 'atomic'

    def generate_pattern_name(self, features: Dict) -> str:
        """Generate descriptive pattern name from features."""
        parts = []

        # Primary TTP modality
        ttps = features.get('ttps', [])
        if ttps:
            modalities = list(set(t.get('modality', '') for t in ttps))
            if modalities:
                parts.append(modalities[0].title())

        # System involvement
        systems = features.get('systems_involved', [])
        if systems:
            # Get first system category
            first_system = systems[0].split('.')[0] if '.' in systems[0] else systems[0]
            parts.append(first_system.title())

        # Lethality indicator
        if features.get('has_lethality_markers'):
            parts.append('Lethal')

        # Convergence level
        conv = features.get('convergence_level', 'UNKNOWN')
        parts.append(f"[{conv}]")

        return ' '.join(parts) if parts else 'Unnamed Pattern'

    @audit_trail("create_pattern", "pattern")
    def create_pattern(self, fusion_packet: Dict,
                      classifications: Dict[str, Optional[Dict]],
                      created_by: str = 'system') -> Dict:
        """
        Create a new pattern from fusion packet.

        Constitutional Requirements:
        - Article 4: 3+ silo convergence verified
        - Module 6: Pattern-level only, no person_id
        """
        # Verify eligibility
        if not self.check_pattern_eligibility(fusion_packet):
            raise ValueError("Fusion packet not pattern-eligible (requires 3+ silos)")

        # Extract features
        features = self.extract_pattern_features(fusion_packet, classifications)

        # Determine granularity
        granularity = self.determine_granularity(features)

        # Generate name
        name = self.generate_pattern_name(features)

        # Determine pattern type from dominant features
        pattern_type = 'behavioral'  # Default
        if features.get('has_lethality_markers'):
            pattern_type = 'lethal_risk'
        elif features.get('systems_involved'):
            pattern_type = 'system_exploitation'

        # Create pattern in database
        result = self.pattern_repo.create(
            name=name,
            pattern_type=pattern_type,
            granularity=granularity,
            created_by=created_by
        )

        # Link signal to pattern
        self.pattern_repo.link_signal(
            pattern_id=result['pattern_id'],
            signal_id=fusion_packet['signal_id'],
            contribution_weight=1.0
        )

        return {
            'pattern_id': result['pattern_id'],
            'external_id': result['external_id'],
            'pattern_code': result['pattern_code'],
            'name': name,
            'pattern_type': pattern_type,
            'granularity': granularity,
            'maturity': result['maturity'],
            'features': features,
            'signal_id': fusion_packet['signal_id'],
            'created_at': result['created_at'],
            'constitutional_compliance': {
                'article_4': f"Convergence verified: {features['silo_count']}/3 silos",
                'module_6': 'Pattern-level only, no person_id',
                'module_5': f"Granularity: {granularity}"
            }
        }

    def elevate_maturity(self, pattern_id: str, new_maturity: str,
                        reason: str, elevated_by: str = 'system') -> Dict:
        """
        Elevate pattern maturity level.

        Maturity Lifecycle: Emerging → Provisional → Validated → Settled
        """
        valid_transitions = {
            'emerging': ['provisional'],
            'provisional': ['validated'],
            'validated': ['settled'],
            'settled': []  # Cannot transition from settled
        }

        # Get current maturity
        pattern = self.pattern_repo.get_by_id(pattern_id)
        if not pattern:
            raise ValueError(f"Pattern {pattern_id} not found")

        current_maturity = pattern['maturity'].lower()

        if new_maturity.lower() not in valid_transitions.get(current_maturity, []):
            raise ValueError(
                f"Invalid maturity transition: {current_maturity} → {new_maturity}"
            )

        # Update maturity
        return self.pattern_repo.update_maturity(
            pattern_id=pattern_id,
            new_maturity=new_maturity,
            reason=reason,
            updated_by=elevated_by
        )


class PatternPipeline:
    """
    Complete pattern formation pipeline.

    Orchestrates:
    1. Loading pattern-eligible fusion states
    2. Creating patterns from eligible signals
    3. Managing pattern lifecycle
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.pattern_engine = PatternEngine(tenant_id)
        self.fusion_repo = FusionStateRepository(tenant_id)

    @audit_trail("run_pattern_formation", "pattern")
    def run_pattern_formation(self, limit: int = 100) -> Dict:
        """
        Run pattern formation on eligible fusion states.

        Returns:
            Summary of patterns created
        """
        # Get pattern-eligible fusion states
        eligible = self.fusion_repo.get_pattern_eligible(limit=limit)

        created_patterns = []
        errors = []

        for fusion_state in eligible:
            try:
                # Load full fusion packet
                fusion_packet = fusion_state.get('fusion_data', {})
                if not fusion_packet:
                    continue

                # Get classifications (would need to load from silo_classifications)
                # For now, use silo summary from fusion packet
                classifications = {
                    silo_id: {'confidence': info.get('confidence'), 'domain': info.get('domain')}
                    for silo_id, info in fusion_packet.get('silo_summary', {}).items()
                    if info.get('status') == 'classified'
                }

                # Create pattern
                pattern = self.pattern_engine.create_pattern(
                    fusion_packet=fusion_packet,
                    classifications=classifications
                )

                created_patterns.append(pattern)

            except Exception as e:
                errors.append({
                    'signal_id': fusion_state.get('signal_id'),
                    'error': str(e)
                })
                logger.error(f"Pattern creation failed: {e}")

        return {
            'patterns_created': len(created_patterns),
            'errors': len(errors),
            'patterns': created_patterns,
            'error_details': errors,
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }

    def get_patterns_by_type(self, pattern_type: str, limit: int = 50) -> List[Dict]:
        """Get patterns filtered by type."""
        return self.pattern_engine.pattern_repo.list_by_type(pattern_type, limit=limit)

    def get_patterns_by_maturity(self, maturity: str, limit: int = 50) -> List[Dict]:
        """Get patterns filtered by maturity level."""
        return self.pattern_engine.pattern_repo.list_by_maturity(maturity, limit=limit)
