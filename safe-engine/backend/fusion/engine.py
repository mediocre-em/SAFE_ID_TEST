"""
SAFE Fusion Engine - Production Implementation
Module 3: Cross-Silo Intelligence & Pattern Maturity

Reconciles multi-silo classifications and elevates pattern maturity.

Constitutional Requirements:
- Never averages or collapses contradictions (Article 8)
- Preserves all silo outputs independently (Article 1)
- Pattern maturity: Emerging → Provisional → Validated → Settled (F4)
- Absence of one silo ≠ veto (Article 4)
- Survivor safety overrides all (Article 10)
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from ..constitutional import (
    article_4_convergence_requirement,
    article_8_preserve_contradictions,
    article_10_survivor_safety_override,
    audit_trail
)
from ..database import FusionStateRepository, SiloClassificationRepository

logger = logging.getLogger(__name__)


# Pattern Maturity Levels (Module 3 F4)
MATURITY_LEVELS = {
    'EMERGING': {
        'min_silos': 1,
        'max_silos': 2,
        'description': 'Initial pattern detection, insufficient convergence'
    },
    'PROVISIONAL': {
        'min_silos': 3,
        'max_silos': 3,
        'description': 'Pattern eligible, meets minimum convergence'
    },
    'VALIDATED': {
        'min_silos': 4,
        'max_silos': 5,
        'description': 'Strong multi-silo convergence'
    },
    'SETTLED': {
        'min_silos': 5,
        'max_silos': 6,
        'description': 'Maximum convergence with temporal stability'
    }
}


class FusionEngine:
    """
    Cross-silo fusion and pattern maturity engine.

    Takes multi-silo classifications and:
    1. Detects convergence across silos
    2. Preserves contradictions (Article 8)
    3. Assigns pattern maturity (F4)
    4. Detects gaps (missing expected silos)
    5. Prepares for pattern formation
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.classification_repo = SiloClassificationRepository(tenant_id)
        self.fusion_repo = FusionStateRepository(tenant_id)

    @article_8_preserve_contradictions
    def detect_contradictions(self, classifications: Dict[str, Optional[Dict]]) -> List[Dict]:
        """
        Detect contradictions between silos.

        Module 1 Article 8: Contradictions must be preserved, not resolved.

        Types of contradictions:
        - Confidence disagreements (HIGH vs LOW)
        - Theme conflicts
        - Temporal inconsistencies
        """
        contradictions = []

        # Extract confidence levels
        confidences = {}
        for silo_id, classification in classifications.items():
            if classification:
                conf = classification.get('confidence')
                if conf:
                    confidences[silo_id] = conf

        # Check for HIGH/LOW disagreements
        if 'HIGH' in confidences.values() and 'LOW' in confidences.values():
            high_silos = [s for s, c in confidences.items() if c == 'HIGH']
            low_silos = [s for s, c in confidences.items() if c == 'LOW']

            contradictions.append({
                'contradiction_id': f"conf_disagree_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                'type': 'confidence_disagreement',
                'high_confidence_silos': high_silos,
                'low_confidence_silos': low_silos,
                'severity': 'MEDIUM',  # Database accepts: LOW, MEDIUM, HIGH
                'resolution_status': 'preserved',  # Article 8: Never resolve
                'constitutional_note': 'Article 8: Contradiction preserved, not collapsed'
            })

        # Check for Q3 (lived experience) vs Q1 (rigorous evidence) tension
        q3 = classifications.get('Q3')
        q1 = classifications.get('Q1')
        if q3 and q1:
            q3_conf = q3.get('confidence', '')
            q1_conf = q1.get('confidence', '')
            if q3_conf == 'HIGH' and q1_conf == 'LOW':
                contradictions.append({
                    'contradiction_id': f"evidence_tension_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                    'type': 'evidence_source_tension',
                    'description': 'High lived experience confidence vs low rigorous evidence confidence',
                    'silos_involved': ['Q1', 'Q3'],
                    'severity': 'LOW',
                    'resolution_status': 'preserved',
                    'constitutional_note': 'Article 16: Survivor testimony is legitimate evidence'
                })

        return contradictions

    @article_4_convergence_requirement(min_silos=3)
    def detect_convergence(self, classifications: Dict[str, Optional[Dict]]) -> Dict:
        """
        Detect cross-silo convergence.

        Module 1 Article 4: Pattern eligible when 3+ silos independently classify.
        """
        participating_silos = [sid for sid, c in classifications.items() if c is not None]
        silo_count = len(participating_silos)

        # Convergence levels
        if silo_count >= 5:
            convergence_level = "STRONG"
        elif silo_count >= 4:
            convergence_level = "GOOD"
        elif silo_count >= 3:
            convergence_level = "MODERATE"
        elif silo_count >= 2:
            convergence_level = "WEAK"
        else:
            convergence_level = "NONE"

        return {
            'convergence_level': convergence_level,
            'silo_count': silo_count,
            'participating_silos': participating_silos,
            'pattern_eligible': silo_count >= 3,
            'constitutional_compliance': {
                'article_4': f'Convergence requirement: {silo_count}/3 silos'
            }
        }

    def detect_gaps(self, classifications: Dict[str, Optional[Dict]],
                   signal_content: str) -> List[Dict]:
        """
        Detect expected silos that didn't classify.

        Module 3 F9: Missing silo ≠ absence of evidence.
        """
        gaps = []
        content_lower = signal_content.lower()

        # Q1 expected if research markers present
        if any(word in content_lower for word in ['study', 'research', 'published', 'journal']):
            if classifications.get('Q1') is None:
                gaps.append({
                    'expected_silo': 'Q1',
                    'reason': 'Research markers present but Q1 did not classify',
                    'markers_found': ['study', 'research', 'published', 'journal']
                })

        # Q2 expected if media/public markers
        if any(word in content_lower for word in ['news', 'media', 'social media', 'public']):
            if classifications.get('Q2') is None:
                gaps.append({
                    'expected_silo': 'Q2',
                    'reason': 'Media markers present but Q2 did not classify',
                    'markers_found': ['news', 'media', 'social media']
                })

        # Q3 expected if first-person markers
        if any(marker in content_lower for marker in ['i ', 'my ', 'me ', 'myself']):
            if classifications.get('Q3') is None:
                gaps.append({
                    'expected_silo': 'Q3',
                    'reason': 'First-person markers present but Q3 did not classify',
                    'markers_found': ['i', 'my', 'me']
                })

        # Q4 expected if behavior markers
        if any(word in content_lower for word in ['he ', 'she ', 'threatened', 'controlled', 'hit']):
            if classifications.get('Q4') is None:
                gaps.append({
                    'expected_silo': 'Q4',
                    'reason': 'Behavior markers present but Q4 did not classify',
                    'markers_found': ['threatened', 'controlled']
                })

        # Q5 expected if system markers
        if any(word in content_lower for word in ['court', 'police', 'bank', 'cps']):
            if classifications.get('Q5') is None:
                gaps.append({
                    'expected_silo': 'Q5',
                    'reason': 'System markers present but Q5 did not classify',
                    'markers_found': ['court', 'police', 'bank']
                })

        # Q6 expected if intervention markers
        if any(word in content_lower for word in ['help', 'support', 'safety', 'counseling']):
            if classifications.get('Q6') is None:
                gaps.append({
                    'expected_silo': 'Q6',
                    'reason': 'Intervention markers present but Q6 did not classify',
                    'markers_found': ['help', 'support', 'safety']
                })

        return gaps

    def assign_maturity(self, convergence: Dict, contradictions: List) -> str:
        """
        Assign pattern maturity level.

        Module 3 F4: Emerging → Provisional → Validated → Settled
        """
        silo_count = convergence['silo_count']
        has_contradictions = len(contradictions) > 0

        # Emerging: 1-2 silos
        if silo_count <= 2:
            return "EMERGING"

        # Provisional: 3 silos OR 4+ with major contradictions
        if silo_count == 3 or (silo_count >= 3 and has_contradictions):
            return "PROVISIONAL"

        # Validated: 4+ silos, no major contradictions
        if silo_count >= 4 and not has_contradictions:
            return "VALIDATED"

        # Settled: 5+ silos, no contradictions (would also need temporal stability)
        if silo_count >= 5 and not has_contradictions:
            # Note: True SETTLED requires temporal stability checks (future enhancement)
            return "VALIDATED"

        return "EMERGING"

    @article_10_survivor_safety_override
    @audit_trail("fuse_signal", "signal")
    def fuse_signal(self, signal_id: str, signal_content: str,
                   classifications: Dict[str, Optional[Dict]]) -> Dict:
        """
        Fuse all silo classifications for a signal.

        Returns:
            Fusion packet with convergence, contradictions, maturity
        """
        # Detect convergence
        convergence = self.detect_convergence(classifications)

        # Detect contradictions (Article 8: preserved, not resolved)
        contradictions = self.detect_contradictions(classifications)

        # Detect gaps
        gaps = self.detect_gaps(classifications, signal_content)

        # Assign maturity
        maturity = self.assign_maturity(convergence, contradictions)

        # Check for lethality markers (Article 10: survivor safety override)
        lethality_detected = False
        lethality_markers = []
        q4_classification = classifications.get('Q4')
        if q4_classification:
            markers = q4_classification.get('lethality_markers', [])
            if markers:
                lethality_detected = True
                lethality_markers = markers

        # Build fusion packet
        fusion_packet = {
            'signal_id': signal_id,
            'tenant_id': self.tenant_id,
            'fusion_timestamp': datetime.utcnow().isoformat() + 'Z',
            'convergence': convergence,
            'contradictions': contradictions,
            'contradiction_count': len(contradictions),
            'gaps': gaps,
            'gap_count': len(gaps),
            'maturity': maturity,
            'pattern_eligible': convergence['pattern_eligible'],
            'lethality_detected': lethality_detected,
            'lethality_markers': lethality_markers,
            'silo_summary': {
                silo_id: {
                    'status': 'classified' if c is not None else 'not_applicable',
                    'confidence': c.get('confidence') if c else None,
                    'domain': c.get('domain') if c else None
                }
                for silo_id, c in classifications.items()
            },
            'constitutional_compliance': {
                'article_1': 'Silo independence preserved',
                'article_4': f"Convergence: {convergence['silo_count']}/3 silos",
                'article_8': f"Contradictions preserved: {len(contradictions)}",
                'article_10': f"Lethality check: {'TRIGGERED' if lethality_detected else 'clear'}",
                'module_3_f4': f"Maturity: {maturity}"
            }
        }

        return fusion_packet

    def store_fusion_contradictions(self, signal_id: str, fusion_packet: Dict) -> Dict:
        """
        Store contradictions from fusion.

        Note: Fusion state is stored at pattern-level, not signal-level.
        This method stores contradictions detected during signal fusion.
        """
        stored_contradictions = []

        for contradiction in fusion_packet.get('contradictions', []):
            # Extract silos involved
            high_silos = contradiction.get('high_confidence_silos', [])
            low_silos = contradiction.get('low_confidence_silos', [])
            silos_involved = contradiction.get('silos_involved', high_silos + low_silos)

            silo_a = silos_involved[0] if len(silos_involved) > 0 else ''
            silo_b = silos_involved[1] if len(silos_involved) > 1 else ''

            contradiction_id = self.fusion_repo.store_contradiction(
                signal_id=signal_id,
                pattern_id=None,  # Pattern not yet created at fusion stage
                contradiction_data={
                    'type': contradiction.get('type', 'confidence_disagreement'),
                    'silo_a': silo_a,
                    'silo_b': silo_b,
                    'description': contradiction.get('description',
                        f"Confidence disagreement: {contradiction.get('type')}"),
                    'severity': contradiction.get('severity', 'MEDIUM'),  # Database accepts: LOW, MEDIUM, HIGH
                    'detected_by': 'fusion_engine',
                    'metadata': {
                        'high_confidence_silos': high_silos,
                        'low_confidence_silos': low_silos,
                        'constitutional_note': contradiction.get('constitutional_note',
                            'Article 8: Contradiction preserved')
                    }
                }
            )
            stored_contradictions.append(contradiction_id)

        return {
            'contradictions_stored': len(stored_contradictions),
            'contradiction_ids': stored_contradictions
        }


class FusionPipeline:
    """
    Complete fusion pipeline with database integration.

    Orchestrates:
    1. Loading classifications from database
    2. Running fusion engine
    3. Storing fusion state
    4. Returning fusion results
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.fusion_engine = FusionEngine(tenant_id)
        self.classification_repo = SiloClassificationRepository(tenant_id)

    @audit_trail("run_fusion", "signal")
    def run_fusion(self, signal_id: str, signal_content: str,
                  classifications: Optional[Dict[str, Optional[Dict]]] = None) -> Dict:
        """
        Run complete fusion pipeline for a signal.

        Args:
            signal_id: Signal identifier
            signal_content: Signal content text
            classifications: Optional pre-computed classifications

        Returns:
            Complete fusion result
        """
        # Load classifications from database if not provided
        if classifications is None:
            classifications = self.classification_repo.get_for_signal(signal_id)

        # Run fusion
        fusion_packet = self.fusion_engine.fuse_signal(
            signal_id=signal_id,
            signal_content=signal_content,
            classifications=classifications
        )

        # Store contradictions if any detected (Article 8: preserve contradictions)
        if fusion_packet.get('contradictions'):
            stored = self.fusion_engine.store_fusion_contradictions(signal_id, fusion_packet)
            fusion_packet['contradictions_stored'] = stored.get('contradictions_stored', 0)

        return fusion_packet

    def get_pattern_eligible_signals(self, limit: int = 100) -> List[Dict]:
        """Get all signals that are pattern-eligible (3+ silos)."""
        return self.fusion_engine.fusion_repo.get_pattern_eligible(limit=limit)
