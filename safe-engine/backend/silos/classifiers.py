"""
SAFE Silo Classifiers - Production Implementation
Module 2: Silo Constitutions (S1-S15)

All 6 silos with constitutional compliance and database integration.

Constitutional Requirements:
- Each silo asks a specific question (not categorizes by source)
- Silo independence preserved (Article 1)
- No downweighting marginalised voices (Article 9)
- Survivor testimony is legitimate evidence (Article 16)
"""

import logging
import re
from typing import Dict, List, Optional
from datetime import datetime

from ..constitutional import (
    article_1_silo_independence,
    article_9_no_marginalised_downweighting,
    article_16_survivor_testimony_legitimate,
    audit_trail
)

logger = logging.getLogger(__name__)


# =============================================================================
# Q1: RIGOROUS EVIDENCE SILO
# Question: "What IS harm according to rigorous inquiry?"
# =============================================================================

ACADEMIC_RIGOR_INDICATORS = [
    r"peer.?reviewed", r"published\s+in", r"journal\s+of", r"study\s+found",
    r"research\s+(?:shows|demonstrates|indicates)", r"meta.?analysis",
    r"systematic\s+review", r"randomized\s+controlled", r"longitudinal\s+study"
]

JUDICIAL_RIGOR_INDICATORS = [
    r"court\s+(?:found|established|determined)", r"evidence\s+(?:showed|demonstrated|established)",
    r"expert\s+testimony", r"judicial\s+(?:finding|determination)", r"based\s+on\s+evidence",
    r"forensic\s+(?:evidence|analysis)", r"magistrate\s+(?:made|ordered|determined)",
    r"protection\s+order", r"restraining\s+order", r"tribunal\s+(?:determined|found)"
]

RESEARCH_METHODS = {
    "quantitative": [r"(?:n|N)\s*=\s*\d+", r"statistical(?:ly)?\s+significant", r"p\s*[<>=]\s*0?\.\d+"],
    "qualitative": [r"interview(?:s|ed)?", r"thematic\s+analysis", r"grounded\s+theory"],
    "mixed": [r"mixed\s+methods", r"triangulation"],
    "judicial": [r"evidentiary\s+hearing", r"findings\s+of\s+fact"]
}


class Q1RigorousEvidenceSilo:
    """Q1: What IS harm according to rigorous inquiry?"""

    def __init__(self):
        self.silo_id = "Q1"
        self.domain = "rigorous_evidence"
        self.domain_question = "What IS harm according to rigorous inquiry?"

    def _is_rigorous_evidence(self, content: str) -> bool:
        academic_score = sum(1 for p in ACADEMIC_RIGOR_INDICATORS if re.search(p, content, re.IGNORECASE))
        judicial_score = sum(1 for p in JUDICIAL_RIGOR_INDICATORS if re.search(p, content, re.IGNORECASE))
        return (academic_score + judicial_score) >= 1

    def _detect_source_type(self, content: str) -> str:
        academic = sum(1 for p in ACADEMIC_RIGOR_INDICATORS if re.search(p, content, re.IGNORECASE))
        judicial = sum(1 for p in JUDICIAL_RIGOR_INDICATORS if re.search(p, content, re.IGNORECASE))
        if academic >= judicial:
            return "academic_research"
        return "judicial_evidence"

    def _detect_methodology(self, content: str) -> List[str]:
        methods = []
        for method_type, patterns in RESEARCH_METHODS.items():
            if any(re.search(p, content, re.IGNORECASE) for p in patterns):
                methods.append(method_type)
        return methods

    @article_1_silo_independence("Q1")
    def classify_signal(self, signal: Dict) -> Optional[Dict]:
        content = signal.get('content', '')
        if not content or not self._is_rigorous_evidence(content.lower()):
            return None

        source_type = self._detect_source_type(content.lower())
        methods = self._detect_methodology(content.lower())

        # Confidence scoring
        score = 30 if source_type == "academic_research" else 50
        score += len(methods) * 15
        confidence = "HIGH" if score >= 70 else "MEDIUM" if score >= 40 else "LOW"

        return {
            'signal_id': signal.get('signal_id'),
            'silo': self.silo_id,
            'domain': self.domain,
            'domain_question': self.domain_question,
            'confidence': confidence,
            'source_type': source_type,
            'methodologies': methods,
            'classification_timestamp': datetime.utcnow().isoformat() + 'Z',
            'constitutional_compliance': {
                'article_2': 'Rigorous evidence is one valid form, not superior',
                'article_3': "Absence of academic research ≠ harm doesn't exist"
            }
        }


# =============================================================================
# Q2: PUBLIC PERCEPTION SILO
# Question: "What does society BELIEVE is harm?"
# =============================================================================

MEDIA_INDICATORS = [r"(?:news|media)\s+(?:report|coverage)", r"journalist", r"newspaper", r"headline"]
SOCIAL_MEDIA_INDICATORS = [r"twitter", r"facebook", r"instagram", r"social\s+media", r"viral", r"trending"]
JURY_VERDICT_INDICATORS = [r"jury\s+(?:found|verdict)", r"convicted", r"acquitted", r"peers\s+(?:found|determined)"]
COMMUNITY_STANDARDS = [r"community\s+standards?", r"reasonable\s+person", r"public\s+(?:opinion|sentiment)"]


class Q2PublicPerceptionSilo:
    """Q2: What does society BELIEVE is harm?"""

    def __init__(self):
        self.silo_id = "Q2"
        self.domain = "public_perception"
        self.domain_question = "What does society BELIEVE is harm?"

    def _reveals_public_belief(self, content: str) -> bool:
        total = sum(1 for p in MEDIA_INDICATORS + SOCIAL_MEDIA_INDICATORS +
                   JURY_VERDICT_INDICATORS + COMMUNITY_STANDARDS
                   if re.search(p, content, re.IGNORECASE))
        return total >= 1

    def _detect_source_types(self, content: str) -> List[str]:
        sources = []
        if any(re.search(p, content, re.IGNORECASE) for p in MEDIA_INDICATORS):
            sources.append('mainstream_media')
        if any(re.search(p, content, re.IGNORECASE) for p in SOCIAL_MEDIA_INDICATORS):
            sources.append('social_media')
        if any(re.search(p, content, re.IGNORECASE) for p in JURY_VERDICT_INDICATORS):
            sources.append('jury_verdict')
        if any(re.search(p, content, re.IGNORECASE) for p in COMMUNITY_STANDARDS):
            sources.append('community_standards')
        return sources

    def _detect_sensationalism(self, content: str) -> bool:
        markers = [r"shocking", r"horrifying", r"unbelievable", r"monster", r"evil"]
        return sum(1 for m in markers if re.search(m, content, re.IGNORECASE)) >= 2

    @article_1_silo_independence("Q2")
    def classify_signal(self, signal: Dict) -> Optional[Dict]:
        content = signal.get('content', '')
        if not content or not self._reveals_public_belief(content.lower()):
            return None

        source_types = self._detect_source_types(content.lower())
        sensationalism = self._detect_sensationalism(content)

        # Confidence scoring
        score = len(source_types) * 15
        if 'jury_verdict' in source_types:
            score += 25
        if sensationalism:
            score -= 20
        confidence = "HIGH" if score >= 60 else "MEDIUM" if score >= 30 else "LOW"

        return {
            'signal_id': signal.get('signal_id'),
            'silo': self.silo_id,
            'domain': self.domain,
            'domain_question': self.domain_question,
            'confidence': confidence,
            'source_types': source_types,
            'sensationalism_detected': sensationalism,
            'classification_timestamp': datetime.utcnow().isoformat() + 'Z',
            'constitutional_compliance': {
                'article_2': 'Public perception is one valid form, not superior',
                'module_2_s7': 'Media sensationalism bias flagged'
            }
        }


# =============================================================================
# Q3: LIVED EXPERIENCE SILO
# Question: "What did individuals EXPERIENCE?"
# =============================================================================

EXPERIENCE_THEMES = {
    'control': [r'control(?:led|ling)?', r"didn\'?t\s+let\s+me", r"wouldn\'?t\s+(?:let|allow)"],
    'isolation': [r'isolated?', r'kept\s+(?:me\s+)?(?:from|away)', r'cut\s+(?:me\s+)?off'],
    'surveillance': [r'watch(?:ed|ing)?', r'monitor(?:ed|ing)?', r'track(?:ed|ing)?', r'stalk(?:ed|ing)?'],
    'financial_control': [r'money', r'account', r'bank', r'locked?\s+(?:me\s+)?out'],
    'intimidation': [r'threaten(?:ed|s)?', r'scared?', r'made\s+me\s+(?:feel\s+)?afraid'],
    'gaslighting': [r'crazy', r"didn\'?t\s+happen", r'making\s+(?:it|things)\s+up', r'paranoid'],
    'physical_harm': [r'\bhit\b', r'\bpush(?:ed)?\b', r'\bgrab(?:bed)?\b', r'strangle', r'choke']
}

EMOTIONAL_IMPACTS = {
    'fear': ['afraid', 'scared', 'frightened', 'terrified'],
    'helplessness': ['helpless', 'trapped', 'stuck', 'powerless'],
    'shame': ['ashamed', 'embarrassed', 'humiliated'],
    'anxiety': ['anxious', 'worried', 'nervous', 'on edge']
}


class Q3LivedExperienceSilo:
    """Q3: What did individuals EXPERIENCE?"""

    def __init__(self):
        self.silo_id = "Q3"
        self.domain = "lived_experience"
        self.domain_question = "What did individuals EXPERIENCE?"

    def _is_lived_experience(self, content: str) -> bool:
        # First-person markers
        first_person = any([
            re.search(r'\bi\s', content, re.IGNORECASE),
            re.search(r'\bmy\s', content, re.IGNORECASE),
            re.search(r'\bme\s', content, re.IGNORECASE)
        ])
        # Third-person narrative
        third_person = re.search(
            r'\b(?:he|she|they)\s+(?:grabbed|hit|pushed|threatened|controlled|monitored)',
            content, re.IGNORECASE
        )
        return first_person or bool(third_person)

    def _detect_themes(self, content: str) -> List[str]:
        detected = []
        for theme, patterns in EXPERIENCE_THEMES.items():
            if any(re.search(p, content, re.IGNORECASE) for p in patterns):
                detected.append(theme)
        return detected

    def _detect_impacts(self, content: str) -> List[str]:
        detected = []
        content_lower = content.lower()
        for impact, keywords in EMOTIONAL_IMPACTS.items():
            if any(kw in content_lower for kw in keywords):
                detected.append(impact)
        return detected

    @article_1_silo_independence("Q3")
    @article_16_survivor_testimony_legitimate
    @article_9_no_marginalised_downweighting
    def classify_signal(self, signal: Dict) -> Optional[Dict]:
        content = signal.get('content', '')
        if not content or not self._is_lived_experience(content):
            return None

        themes = self._detect_themes(content)
        impacts = self._detect_impacts(content)
        is_first_person = bool(re.search(r'\b(?:i|my|me)\s', content, re.IGNORECASE))

        # Confidence scoring
        score = 25 if is_first_person else 15
        score += len(themes) * 15
        score += len(impacts) * 8
        confidence = "HIGH" if score >= 40 else "MEDIUM" if score >= 20 else "LOW"

        return {
            'signal_id': signal.get('signal_id'),
            'silo': self.silo_id,
            'domain': self.domain,
            'domain_question': self.domain_question,
            'confidence': confidence,
            'narrative_type': 'first_person' if is_first_person else 'third_person',
            'experience_themes': themes,
            'emotional_impacts': impacts,
            'classification_timestamp': datetime.utcnow().isoformat() + 'Z',
            'constitutional_compliance': {
                'article_16': 'Survivor testimony is legitimate, primary evidence',
                'article_9': 'Marginalised voices not downweighted',
                'module_2_s3': 'Temporal ambiguity accepted (trauma affects memory)'
            }
        }


# =============================================================================
# Q4: PERPETRATOR TACTICS SILO
# Question: "What did actors DO to targets?"
# =============================================================================

TTP_TAXONOMY = {
    "FIN.RESTRICT_ACCESS": {"name": "Financial Access Restriction", "modality": "financial", "mechanism": "abuse"},
    "ISOL.RESTRICT_MOVEMENT": {"name": "Movement Restriction", "modality": "physical", "mechanism": "isolation"},
    "ISOL.SOCIAL_SEVERANCE": {"name": "Social Connection Severance", "modality": "psychological", "mechanism": "isolation"},
    "TECH.SURVEILLANCE": {"name": "Digital Surveillance", "modality": "tech", "mechanism": "abuse"},
    "TECH.CREDENTIAL_COMPROMISE": {"name": "Credential Compromise", "modality": "tech", "mechanism": "abuse"},
    "PSYCH.GASLIGHTING": {"name": "Reality Distortion", "modality": "psychological", "mechanism": "manipulation"},
    "PSYCH.INTIMIDATION": {"name": "Intimidation", "modality": "psychological", "mechanism": "abuse"},
    "SYS.LEGAL_WEAPONIZATION": {"name": "Legal System Weaponization", "modality": "institutional", "mechanism": "abuse"},
    "VIOLENCE.STRANGULATION": {"name": "Strangulation", "modality": "physical", "mechanism": "violence", "lethality_marker": True},
    "VIOLENCE.PHYSICAL_ASSAULT": {"name": "Physical Assault", "modality": "physical", "mechanism": "violence"},
    "VIOLENCE.WEAPON_THREAT": {"name": "Weapon Threat/Use", "modality": "physical", "mechanism": "violence", "lethality_marker": True}
}

TTP_PATTERNS = {
    "FIN.RESTRICT_ACCESS": [r'password', r'locked\s+(?:me\s+)?out', r'account', r'bank'],
    "ISOL.RESTRICT_MOVEMENT": [r'took\s+(?:my\s+)?keys', r'car', r'trapped', r'locked\s+in'],
    "ISOL.SOCIAL_SEVERANCE": [r'friends', r'family', r'isolated', r'cut\s+off'],
    "TECH.SURVEILLANCE": [r'tracking', r'spyware', r'monitoring', r'gps', r'location'],
    "TECH.CREDENTIAL_COMPROMISE": [r'logged\s+in', r'hacked', r'access(?:ed)?\s+my'],
    "PSYCH.GASLIGHTING": [r'crazy', r"didn\'t\s+happen", r'lying', r'paranoid'],
    "PSYCH.INTIMIDATION": [r'threat(?:en)?', r'scared', r'destroy', r'kill'],
    "SYS.LEGAL_WEAPONIZATION": [r'call\s+(?:the\s+)?police', r'child\s+protection', r'take\s+(?:the\s+)?(?:kids|children)'],
    "VIOLENCE.STRANGULATION": [r'neck', r'throat', r'choke', r'strangle'],
    "VIOLENCE.PHYSICAL_ASSAULT": [r'hit', r'punch', r'kick', r'push', r'slap', r'beat'],
    "VIOLENCE.WEAPON_THREAT": [r'gun', r'knife', r'weapon']
}


class Q4PerpetatorTacticsSilo:
    """Q4: What did actors DO to targets?"""

    def __init__(self):
        self.silo_id = "Q4"
        self.domain = "perpetrator_tactics"
        self.domain_question = "What did actors DO to targets?"
        self.taxonomy = TTP_TAXONOMY

    def _describes_behaviors(self, content: str) -> bool:
        patterns = [
            r'\b(?:he|she|they)\s+\w+ed\b',
            r'\b(?:he|she|they)\s+(?:grabbed|took|made|changed|locked|blocked|threatened|hit)',
            r'\b(?:wouldn\'t|didn\'t)\s+(?:let|allow|give|stop)'
        ]
        return any(re.search(p, content, re.IGNORECASE) for p in patterns)

    def _detect_ttps(self, content: str) -> List[Dict]:
        detected = []
        for ttp_id, patterns in TTP_PATTERNS.items():
            matched = [p for p in patterns if re.search(p, content, re.IGNORECASE)]
            if matched:
                ttp_info = self.taxonomy.get(ttp_id, {})
                detected.append({
                    'ttp_id': ttp_id,
                    'ttp_name': ttp_info.get('name', ttp_id),
                    'modality': ttp_info.get('modality', 'unknown'),
                    'mechanism': ttp_info.get('mechanism', 'unknown'),
                    'is_lethality_marker': ttp_info.get('lethality_marker', False)
                })
        return detected

    @article_1_silo_independence("Q4")
    def classify_signal(self, signal: Dict) -> Optional[Dict]:
        content = signal.get('content', '')
        if not content or not self._describes_behaviors(content):
            return None

        ttps = self._detect_ttps(content)
        lethality_markers = [t['ttp_id'] for t in ttps if t.get('is_lethality_marker')]

        # Confidence scoring
        score = len(ttps) * 20
        if lethality_markers:
            score += 30
        confidence = "HIGH" if score >= 40 else "MEDIUM" if score >= 20 else "LOW"

        return {
            'signal_id': signal.get('signal_id'),
            'silo': self.silo_id,
            'domain': self.domain,
            'domain_question': self.domain_question,
            'confidence': confidence,
            'ttps_detected': ttps,
            'ttp_count': len(ttps),
            'lethality_markers': lethality_markers,
            'classification_timestamp': datetime.utcnow().isoformat() + 'Z',
            'constitutional_compliance': {
                'article_16': 'Behavior-only classification (no intent inference)',
                'article_5': 'TTPs are mechanisms, not moral judgments'
            }
        }


# =============================================================================
# Q5: SYSTEM ENABLEMENT SILO
# Question: "What systems are being exploited or failing?"
# =============================================================================

SYSTEM_CATEGORIES = {
    "LEGAL.FAMILY_COURT": ["court", "judge", "custody", "hearing", "magistrate"],
    "LEGAL.CRIMINAL_JUSTICE": ["police", "arrest", "charges", "criminal"],
    "LEGAL.PROTECTIVE_ORDERS": ["protection order", "restraining order", "avo", "dvo"],
    "FINANCIAL.BANKING": ["bank", "account", "financial"],
    "FINANCIAL.WELFARE": ["centrelink", "welfare", "benefits"],
    "CHILD_PROTECTION.SERVICES": ["cps", "child protection", "dcf", "children services"],
    "TECH.SOCIAL_MEDIA": ["facebook", "instagram", "social media", "platform"],
    "TECH.LOCATION": ["gps", "tracking", "location"],
    "IMMIGRATION.STATUS": ["visa", "immigration", "deportation", "passport"]
}

EXPLOITATION_INDICATORS = [
    r"blocked?\s+(?:from|access)", r"locked?\s+out", r"denied\s+access",
    r"threatened?\s+to\s+(?:call|report)", r"filed?\s+(?:false|fake)\s+(?:report|claim)",
    r"weaponized?\s+(?:the|custody|legal)", r"manipulated?\s+(?:the|court|system)"
]


class Q5SystemEnablementSilo:
    """Q5: What systems are being exploited or failing?"""

    def __init__(self):
        self.silo_id = "Q5"
        self.domain = "system_enablement"
        self.domain_question = "What systems are being exploited or failing?"

    def _involves_systems(self, content: str) -> bool:
        content_lower = content.lower()
        for keywords in SYSTEM_CATEGORIES.values():
            if any(kw in content_lower for kw in keywords):
                return True
        return False

    def _detect_systems(self, content: str) -> List[str]:
        detected = []
        content_lower = content.lower()
        for system_id, keywords in SYSTEM_CATEGORIES.items():
            if any(kw in content_lower for kw in keywords):
                detected.append(system_id)
        return list(set(detected))

    def _detect_exploitation(self, content: str) -> List[str]:
        return [p for p in EXPLOITATION_INDICATORS if re.search(p, content, re.IGNORECASE)]

    @article_1_silo_independence("Q5")
    def classify_signal(self, signal: Dict) -> Optional[Dict]:
        content = signal.get('content', '')
        if not content or not self._involves_systems(content):
            return None

        systems = self._detect_systems(content)
        exploitation = self._detect_exploitation(content)

        # Confidence scoring
        score = len(systems) * 15 + len(exploitation) * 10
        confidence = "HIGH" if score >= 40 else "MEDIUM" if score >= 20 else "LOW"

        return {
            'signal_id': signal.get('signal_id'),
            'silo': self.silo_id,
            'domain': self.domain,
            'domain_question': self.domain_question,
            'confidence': confidence,
            'systems_identified': systems,
            'exploitation_markers': exploitation,
            'multi_system': len(systems) > 1,
            'classification_timestamp': datetime.utcnow().isoformat() + 'Z',
            'constitutional_compliance': {
                'article_11': 'System-level analysis, not individual blame',
                'module_2_s7': 'Institutional bias considered'
            }
        }


# =============================================================================
# Q6: PREVENTION & MITIGATION SILO
# Question: "What prevents or mitigates harm?"
# =============================================================================

INTERVENTION_TYPES = {
    "SAFETY.PLANNING": ["safety plan", "escape plan", "emergency contacts", "go bag"],
    "SAFETY.PHYSICAL": ["locks changed", "alarm system", "safe house", "refuge", "shelter"],
    "SAFETY.DIGITAL": ["password change", "two-factor", "account security", "spyware removal"],
    "LEGAL.PROTECTIVE_ORDER": ["protection order", "restraining order", "avo", "dvo"],
    "LEGAL.DOCUMENTATION": ["document everything", "keep records", "evidence log", "journal"],
    "SUPPORT.COUNSELING": ["counseling", "therapy", "trauma therapy", "therapeutic support"],
    "SUPPORT.HOTLINE": ["hotline", "crisis line", "1800RESPECT", "helpline"],
    "SYSTEM.POLICY": ["policy change", "legislative reform", "system improvement"],
    "SYSTEM.TRAINING": ["training program", "education", "awareness"]
}


class Q6PreventionMitigationSilo:
    """Q6: What prevents or mitigates harm?"""

    def __init__(self):
        self.silo_id = "Q6"
        self.domain = "prevention_mitigation"
        self.domain_question = "What prevents or mitigates harm?"

    def _describes_interventions(self, content: str) -> bool:
        content_lower = content.lower()
        for keywords in INTERVENTION_TYPES.values():
            if any(kw in content_lower for kw in keywords):
                return True
        return False

    def _detect_interventions(self, content: str) -> List[str]:
        detected = []
        content_lower = content.lower()
        for intervention_id, keywords in INTERVENTION_TYPES.items():
            if any(kw in content_lower for kw in keywords):
                detected.append(intervention_id)
        return list(set(detected))

    def _is_system_level(self, interventions: List[str]) -> bool:
        return any(i.startswith('SYSTEM.') for i in interventions)

    @article_1_silo_independence("Q6")
    def classify_signal(self, signal: Dict) -> Optional[Dict]:
        content = signal.get('content', '')
        if not content or not self._describes_interventions(content):
            return None

        interventions = self._detect_interventions(content)
        is_system_level = self._is_system_level(interventions)

        # Confidence scoring
        score = len(interventions) * 15
        if is_system_level:
            score += 15
        confidence = "HIGH" if score >= 60 else "MEDIUM" if score >= 30 else "LOW"

        return {
            'signal_id': signal.get('signal_id'),
            'silo': self.silo_id,
            'domain': self.domain,
            'domain_question': self.domain_question,
            'confidence': confidence,
            'interventions_identified': interventions,
            'is_system_level': is_system_level,
            'classification_timestamp': datetime.utcnow().isoformat() + 'Z',
            'constitutional_compliance': {
                'article_17': 'Cannot prescribe actions',
                'article_15': 'Cannot survivor-blame'
            }
        }


# =============================================================================
# SILO PIPELINE - Orchestrates all 6 silos
# =============================================================================

class SiloPipeline:
    """
    Orchestrates classification across all 6 silos.

    Constitutional Requirements:
    - Article 1: Silo independence preserved
    - Article 4: Pattern eligible when 3+ silos classify
    - Each silo operates independently
    """

    def __init__(self):
        self.silos = {
            'Q1': Q1RigorousEvidenceSilo(),
            'Q2': Q2PublicPerceptionSilo(),
            'Q3': Q3LivedExperienceSilo(),
            'Q4': Q4PerpetatorTacticsSilo(),
            'Q5': Q5SystemEnablementSilo(),
            'Q6': Q6PreventionMitigationSilo()
        }

    @audit_trail("classify_signal", "signal")
    def classify_signal(self, signal: Dict) -> Dict[str, Optional[Dict]]:
        """
        Run signal through all 6 silos.

        Returns:
            Dict mapping silo_id -> classification result (or None if not applicable)
        """
        results = {}

        for silo_id, silo in self.silos.items():
            try:
                classification = silo.classify_signal(signal)
                results[silo_id] = classification
            except Exception as e:
                logger.error(f"Silo {silo_id} classification failed: {e}")
                results[silo_id] = None

        return results

    def get_participating_silos(self, results: Dict[str, Optional[Dict]]) -> List[str]:
        """Get list of silos that produced classifications."""
        return [silo_id for silo_id, result in results.items() if result is not None]

    def is_pattern_eligible(self, results: Dict[str, Optional[Dict]]) -> bool:
        """Check if signal has 3+ silo classifications (Article 4)."""
        return len(self.get_participating_silos(results)) >= 3
