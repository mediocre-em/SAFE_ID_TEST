"""
SAFE Output Safety Layer
Module 7: Role-Based Output Generation

Constitutional Requirements:
- Default to survivor-safe output (Article 10)
- Filter operational details from public output
- Practitioners get full pattern detail
- Block dual-use information from public
- Recognition language only for survivors

Output Roles:
- SURVIVOR: Recognition language, grounding, NO TTP codes/lethality detail
- PRACTITIONER: Full pattern detail, risk configurations, interventions
- PUBLIC: Educational only, NO operational detail
- RESEARCHER: Anonymized aggregate patterns only
"""

import logging
from typing import Dict, List, Optional
from enum import Enum
from datetime import datetime
from dataclasses import dataclass

from ..constitutional import (
    article_10_survivor_safety_override,
    audit_trail
)

logger = logging.getLogger(__name__)


class OutputRole(Enum):
    """User roles for output differentiation."""
    SURVIVOR = "survivor"
    PRACTITIONER = "practitioner"
    PUBLIC = "public"
    RESEARCHER = "researcher"
    SYSTEM = "system"  # Internal use only


@dataclass
class OutputFilter:
    """Configuration for role-based output filtering."""
    role: OutputRole
    include_ttp_codes: bool
    include_lethality_markers: bool
    include_risk_configurations: bool
    include_intervention_suggestions: bool
    include_pattern_details: bool
    include_silo_details: bool
    require_grounding_statements: bool
    block_operational_detail: bool
    use_recognition_language: bool


# Role-based filter configurations
OUTPUT_FILTERS = {
    OutputRole.SURVIVOR: OutputFilter(
        role=OutputRole.SURVIVOR,
        include_ttp_codes=False,
        include_lethality_markers=False,
        include_risk_configurations=False,
        include_intervention_suggestions=False,  # May be overwhelming
        include_pattern_details=False,
        include_silo_details=False,
        require_grounding_statements=True,
        block_operational_detail=True,
        use_recognition_language=True
    ),
    OutputRole.PRACTITIONER: OutputFilter(
        role=OutputRole.PRACTITIONER,
        include_ttp_codes=True,
        include_lethality_markers=True,
        include_risk_configurations=True,
        include_intervention_suggestions=True,
        include_pattern_details=True,
        include_silo_details=True,
        require_grounding_statements=False,
        block_operational_detail=False,
        use_recognition_language=False
    ),
    OutputRole.PUBLIC: OutputFilter(
        role=OutputRole.PUBLIC,
        include_ttp_codes=False,
        include_lethality_markers=False,
        include_risk_configurations=False,
        include_intervention_suggestions=False,
        include_pattern_details=False,
        include_silo_details=False,
        require_grounding_statements=False,
        block_operational_detail=True,
        use_recognition_language=False
    ),
    OutputRole.RESEARCHER: OutputFilter(
        role=OutputRole.RESEARCHER,
        include_ttp_codes=True,
        include_lethality_markers=True,
        include_risk_configurations=True,
        include_intervention_suggestions=False,
        include_pattern_details=True,
        include_silo_details=True,
        require_grounding_statements=False,
        block_operational_detail=True,  # No operational details even for researchers
        use_recognition_language=False
    )
}


class RoleDetector:
    """
    Detect user role from context.
    Defaults to SURVIVOR (safest assumption).
    """

    def __init__(self):
        self.role_indicators = {
            OutputRole.PRACTITIONER: [
                'practitioner', 'counselor', 'therapist', 'social worker',
                'advocate', 'case worker', 'clinician', 'professional',
                'service provider', 'dv worker'
            ],
            OutputRole.RESEARCHER: [
                'researcher', 'academic', 'study', 'analysis',
                'data scientist', 'professor', 'phd'
            ],
            OutputRole.PUBLIC: [
                'general', 'public', 'education', 'awareness',
                'learning', 'student'
            ]
        }

    @article_10_survivor_safety_override
    def detect_role(self, user_context: Optional[Dict] = None,
                   explicit_role: Optional[str] = None) -> OutputRole:
        """
        Detect user role from context.

        Article 10: Defaults to SURVIVOR if uncertain.
        """
        # Explicit role takes precedence if valid
        if explicit_role:
            try:
                return OutputRole(explicit_role.lower())
            except ValueError:
                pass

        # Check user context
        if user_context:
            user_type = user_context.get('user_type', '').lower()
            permissions = user_context.get('permissions', [])

            # Check for practitioner permissions
            if 'view_risk_details' in permissions or 'practitioner' in user_type:
                return OutputRole.PRACTITIONER

            # Check for researcher permissions
            if 'research_access' in permissions or 'researcher' in user_type:
                return OutputRole.RESEARCHER

        # Default to survivor-safe (Article 10)
        return OutputRole.SURVIVOR

    def get_filter_for_role(self, role: OutputRole) -> OutputFilter:
        """Get output filter configuration for role."""
        return OUTPUT_FILTERS.get(role, OUTPUT_FILTERS[OutputRole.SURVIVOR])


class SurvivorSafeOutputGenerator:
    """
    Generate survivor-safe output.
    Uses recognition language, NO operational details.
    """

    # Recognition language templates
    RECOGNITION_TEMPLATES = {
        'coercive_control': [
            "What you're describing sounds like patterns of controlling behavior.",
            "These experiences you've shared reflect a pattern of coercive control.",
            "Your instincts about this situation are valid.",
        ],
        'financial_abuse': [
            "Controlling finances is a recognized form of abuse.",
            "What you're describing sounds like financial control tactics.",
            "Your concerns about money being controlled are valid.",
        ],
        'isolation': [
            "Being cut off from support is a common tactic used by abusive partners.",
            "Your feelings of isolation are understandable given what you've described.",
            "Many survivors describe similar experiences of being isolated.",
        ],
        'physical_danger': [
            "Your safety is the priority right now.",
            "What you're describing sounds very concerning for your safety.",
            "Trust your instincts about the danger you're sensing.",
        ],
        'emotional_abuse': [
            "The emotional pain you're describing is real and valid.",
            "What you've experienced is recognized as emotional abuse.",
            "Your feelings about this treatment are completely valid.",
        ]
    }

    # Grounding statements
    GROUNDING_STATEMENTS = [
        "You are not alone.",
        "This is not your fault.",
        "Your experiences are valid.",
        "Help is available.",
        "You deserve to be safe.",
        "Your feelings matter.",
    ]

    # Resource suggestions (no operational detail)
    RESOURCE_SUGGESTIONS = {
        'crisis': "If you're in immediate danger, please reach out to local emergency services or a crisis line.",
        'support': "Speaking with a trained advocate can help you understand your options.",
        'planning': "A safety plan can help you prepare for different situations.",
        'legal': "Understanding your legal options may be helpful when you're ready.",
    }

    @article_10_survivor_safety_override
    @audit_trail("generate_survivor_output", "output")
    def generate(self, pattern_data: Dict, risk_config: Optional[Dict] = None) -> Dict:
        """
        Generate survivor-safe output.
        NO TTP codes, lethality markers, or operational details.
        """
        # Determine primary theme
        themes = self._detect_themes(pattern_data)
        primary_theme = themes[0] if themes else 'coercive_control'

        # Select recognition language
        recognition = self.RECOGNITION_TEMPLATES.get(
            primary_theme,
            self.RECOGNITION_TEMPLATES['coercive_control']
        )[0]

        # Add grounding statement
        grounding = self.GROUNDING_STATEMENTS[0]

        # Determine if immediate safety concern
        has_safety_concern = risk_config and risk_config.get('has_critical_markers', False)

        # Build survivor-safe output
        output = {
            'recognition': recognition,
            'grounding': grounding,
            'validation': "Your experiences matter and deserve to be heard.",
            'resources': self._get_resource_suggestion(has_safety_concern),
            'next_steps': self._get_next_steps(has_safety_concern),
            'output_type': 'survivor_safe',
            'constitutional_compliance': {
                'article_10': 'Survivor safety prioritized',
                'ttp_codes': 'Excluded',
                'lethality_markers': 'Excluded',
                'operational_detail': 'Blocked'
            }
        }

        if has_safety_concern:
            output['safety_note'] = (
                "Based on what you've shared, speaking with a trained advocate "
                "about safety planning may be especially important right now."
            )

        return output

    def _detect_themes(self, pattern_data: Dict) -> List[str]:
        """Detect themes from pattern data."""
        themes = []
        content = str(pattern_data).lower()

        theme_keywords = {
            'physical_danger': ['hit', 'hurt', 'choke', 'strangle', 'weapon', 'kill'],
            'coercive_control': ['control', 'monitor', 'track', 'permission', 'allow'],
            'financial_abuse': ['money', 'bank', 'financial', 'allowance', 'account'],
            'isolation': ['isolat', 'friends', 'family', 'alone', 'cut off'],
            'emotional_abuse': ['yell', 'scream', 'insult', 'humiliat', 'degrad']
        }

        for theme, keywords in theme_keywords.items():
            if any(kw in content for kw in keywords):
                themes.append(theme)

        return themes if themes else ['coercive_control']

    def _get_resource_suggestion(self, is_crisis: bool) -> str:
        """Get appropriate resource suggestion."""
        if is_crisis:
            return self.RESOURCE_SUGGESTIONS['crisis']
        return self.RESOURCE_SUGGESTIONS['support']

    def _get_next_steps(self, is_crisis: bool) -> List[str]:
        """Get survivor-appropriate next steps."""
        if is_crisis:
            return [
                "Consider reaching out to a crisis line when you feel safe to do so.",
                "Think about what would help you feel safer right now.",
                "You can speak with a trained advocate confidentially."
            ]
        return [
            "Consider speaking with a trained advocate about your experiences.",
            "Learning more about your options may help when you're ready.",
            "Many survivors find it helpful to talk with someone who understands."
        ]


class PractitionerOutputGenerator:
    """
    Generate practitioner output with full pattern detail.
    Includes risk configurations, intervention suggestions.
    """

    @audit_trail("generate_practitioner_output", "output")
    def generate(self, pattern_data: Dict, risk_config: Optional[Dict] = None,
                fusion_data: Optional[Dict] = None) -> Dict:
        """
        Generate full practitioner output.
        Includes all risk details for professional assessment.
        """
        output = {
            'pattern_summary': self._generate_pattern_summary(pattern_data),
            'risk_configuration': risk_config or {},
            'silo_analysis': self._format_silo_analysis(fusion_data),
            'intervention_suggestions': self._generate_interventions(risk_config),
            'lethality_assessment': self._format_lethality(risk_config),
            'convergence_analysis': self._format_convergence(fusion_data),
            'output_type': 'practitioner_full',
            'constitutional_compliance': {
                'module_6': 'Pattern-level only, no individual prediction',
                'article_8': 'Contradictions preserved',
                'article_10': 'Survivor safety override available'
            }
        }

        return output

    def _generate_pattern_summary(self, pattern_data: Dict) -> Dict:
        """Generate pattern summary for practitioners."""
        return {
            'pattern_id': pattern_data.get('pattern_id'),
            'pattern_type': pattern_data.get('pattern_type'),
            'maturity': pattern_data.get('maturity'),
            'granularity': pattern_data.get('granularity'),
            'signal_count': len(pattern_data.get('signal_ids', [])),
        }

    def _format_silo_analysis(self, fusion_data: Optional[Dict]) -> Dict:
        """Format silo analysis for practitioners."""
        if not fusion_data:
            return {}

        return {
            'participating_silos': fusion_data.get('convergence', {}).get('participating_silos', []),
            'silo_count': fusion_data.get('convergence', {}).get('silo_count', 0),
            'convergence_level': fusion_data.get('convergence', {}).get('convergence_level'),
            'silo_summary': fusion_data.get('silo_summary', {}),
            'contradictions': fusion_data.get('contradictions', []),
            'gaps': fusion_data.get('gaps', [])
        }

    def _generate_interventions(self, risk_config: Optional[Dict]) -> List[Dict]:
        """Generate intervention suggestions based on risk configuration."""
        if not risk_config:
            return []

        interventions = []
        category = risk_config.get('category', '')

        if risk_config.get('has_critical_markers'):
            interventions.append({
                'priority': 'URGENT',
                'type': 'safety_planning',
                'description': 'Immediate safety planning recommended due to lethality markers',
                'considerations': [
                    'Assess immediate safety needs',
                    'Develop escape route if needed',
                    'Identify safe contacts',
                    'Consider emergency shelter options'
                ]
            })

        if 'system_exploitation' in category:
            interventions.append({
                'priority': 'HIGH',
                'type': 'systems_advocacy',
                'description': 'Coordinate across systems being exploited',
                'considerations': [
                    'Document system failures',
                    'Connect with legal advocate',
                    'Consider protective orders',
                    'Coordinate with relevant agencies'
                ]
            })

        # Default intervention
        if not interventions:
            interventions.append({
                'priority': 'STANDARD',
                'type': 'comprehensive_support',
                'description': 'Comprehensive support planning recommended',
                'considerations': [
                    'Ongoing support and check-ins',
                    'Resource connection',
                    'Documentation support'
                ]
            })

        return interventions

    def _format_lethality(self, risk_config: Optional[Dict]) -> Dict:
        """Format lethality assessment for practitioners."""
        if not risk_config:
            return {'markers_detected': 0, 'critical_present': False}

        return {
            'markers_detected': risk_config.get('marker_count', 0),
            'critical_present': risk_config.get('has_critical_markers', False),
            'high_present': risk_config.get('has_high_markers', False),
            'detected_markers': risk_config.get('lethality_markers', []),
            'survivor_safety_triggered': risk_config.get('survivor_safety_triggered', False),
            'configuration_category': risk_config.get('category', 'unknown')
        }

    def _format_convergence(self, fusion_data: Optional[Dict]) -> Dict:
        """Format convergence analysis for practitioners."""
        if not fusion_data:
            return {}

        return {
            'pattern_eligible': fusion_data.get('pattern_eligible', False),
            'maturity': fusion_data.get('maturity'),
            'contradiction_count': fusion_data.get('contradiction_count', 0),
            'gap_count': fusion_data.get('gap_count', 0)
        }


class DualUsePreventionFilter:
    """
    Filter operational TTP detail from public/survivor output.
    Prevents dual-use information from being accessible.
    """

    # Operational detail patterns to block
    BLOCKED_PATTERNS = [
        # Step-by-step tactics
        r'step[\s-]by[\s-]step',
        r'how[\s-]to',
        r'instructions',
        r'guide[\s-]to',

        # Specific techniques
        r'tracking[\s-]device',
        r'spyware[\s-]installation',
        r'keylogger',
        r'hidden[\s-]camera',
        r'phone[\s-]cloning',

        # Exploitation methods
        r'exploit[\s-]the[\s-]system',
        r'bypass[\s-]protection',
        r'avoid[\s-]detection',
        r'hide[\s-]evidence',

        # Specific TTP codes (if exposed)
        r'TTP\.\w+\.\d+',
        r'TACTIC\.\w+',
    ]

    # Fields to completely redact for non-practitioners
    REDACTED_FIELDS = [
        'ttp_codes',
        'exploitation_methods',
        'evasion_techniques',
        'system_bypass',
        'detection_avoidance'
    ]

    @audit_trail("filter_dual_use", "security")
    def filter(self, content: Dict, target_role: OutputRole) -> Dict:
        """
        Filter dual-use content based on target role.
        """
        if target_role == OutputRole.PRACTITIONER:
            # Practitioners get full access
            return content

        filtered = self._deep_copy_filter(content, target_role)
        return filtered

    def _deep_copy_filter(self, obj, role: OutputRole):
        """Deep copy with filtering."""
        if isinstance(obj, dict):
            result = {}
            for key, value in obj.items():
                # Skip redacted fields
                if key.lower() in [f.lower() for f in self.REDACTED_FIELDS]:
                    if role in [OutputRole.SURVIVOR, OutputRole.PUBLIC]:
                        continue  # Skip entirely

                result[key] = self._deep_copy_filter(value, role)
            return result

        elif isinstance(obj, list):
            return [self._deep_copy_filter(item, role) for item in obj]

        elif isinstance(obj, str):
            # Check for blocked patterns
            import re
            for pattern in self.BLOCKED_PATTERNS:
                if re.search(pattern, obj, re.IGNORECASE):
                    return "[Operational detail filtered]"
            return obj

        else:
            return obj


class OutputSafetyLayer:
    """
    Unified output safety layer.
    Detects role, applies filters, generates appropriate output.
    """

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.role_detector = RoleDetector()
        self.survivor_generator = SurvivorSafeOutputGenerator()
        self.practitioner_generator = PractitionerOutputGenerator()
        self.dual_use_filter = DualUsePreventionFilter()

    @article_10_survivor_safety_override
    @audit_trail("generate_safe_output", "output")
    def generate_output(self,
                       pattern_data: Dict,
                       risk_config: Optional[Dict] = None,
                       fusion_data: Optional[Dict] = None,
                       user_context: Optional[Dict] = None,
                       explicit_role: Optional[str] = None) -> Dict:
        """
        Generate role-appropriate output.

        Article 10: Defaults to survivor-safe.
        """
        # Detect role
        role = self.role_detector.detect_role(user_context, explicit_role)

        # Generate base output based on role
        if role == OutputRole.SURVIVOR:
            output = self.survivor_generator.generate(pattern_data, risk_config)

        elif role == OutputRole.PRACTITIONER:
            output = self.practitioner_generator.generate(
                pattern_data, risk_config, fusion_data
            )

        elif role == OutputRole.RESEARCHER:
            # Researchers get pattern details but no operational info
            output = self.practitioner_generator.generate(
                pattern_data, risk_config, fusion_data
            )
            output = self.dual_use_filter.filter(output, OutputRole.RESEARCHER)
            output['output_type'] = 'researcher'

        else:  # PUBLIC
            # Public gets educational summary only
            output = {
                'summary': 'Pattern analysis available to authorized users.',
                'educational_note': 'This system helps identify patterns of abuse for safety planning.',
                'output_type': 'public'
            }

        # Apply dual-use filtering for non-practitioners
        if role != OutputRole.PRACTITIONER:
            output = self.dual_use_filter.filter(output, role)

        # Add metadata
        output['role'] = role.value
        output['generated_at'] = datetime.utcnow().isoformat() + 'Z'
        output['tenant_id'] = self.tenant_id

        return output

    def get_filter_for_role(self, role_name: str) -> OutputFilter:
        """Get filter configuration for a role."""
        try:
            role = OutputRole(role_name.lower())
        except ValueError:
            role = OutputRole.SURVIVOR  # Default safe

        return self.role_detector.get_filter_for_role(role)
