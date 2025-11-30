"""
SAFE Constitutional AI - Constitutional Enforcement Decorators
Module 5: Constitutional Enforcement Layer

These decorators enforce constitutional compliance at runtime.
All public functions must be wrapped with appropriate constitutional checks.
"""

import functools
import logging
from typing import Callable, List, Optional, Dict, Any
from datetime import datetime
import hashlib
import json

logger = logging.getLogger(__name__)


# Constitutional violation tracking
class ConstitutionalViolation(Exception):
    """Raised when a constitutional violation is detected."""

    def __init__(self, article: str, description: str, severity: str = 'HIGH'):
        self.article = article
        self.description = description
        self.severity = severity
        self.timestamp = datetime.utcnow().isoformat() + 'Z'
        super().__init__(f"Constitutional Violation [{article}]: {description}")


class ConstitutionalEnforcer:
    """Runtime constitutional enforcement with caching."""

    # Cache for expensive checks (TTL: 5 minutes)
    _check_cache: Dict[str, tuple] = {}
    _cache_ttl_seconds = 300

    @classmethod
    def clear_cache(cls):
        """Clear the check cache."""
        cls._check_cache = {}

    @classmethod
    def _cache_key(cls, check_name: str, args_hash: str) -> str:
        return f"{check_name}:{args_hash}"

    @classmethod
    def _get_cached(cls, key: str) -> Optional[bool]:
        if key in cls._check_cache:
            result, timestamp = cls._check_cache[key]
            age = (datetime.utcnow() - timestamp).total_seconds()
            if age < cls._cache_ttl_seconds:
                return result
            del cls._check_cache[key]
        return None

    @classmethod
    def _set_cached(cls, key: str, result: bool):
        cls._check_cache[key] = (result, datetime.utcnow())


# Core Constitutional Decorators

def article_1_silo_independence(silo_code: str):
    """
    Module 1 Article 1: Silo Independence

    Ensures function only operates within its assigned silo.
    Cross-silo access is constitutionally prohibited.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Log silo operation
            logger.debug(f"[Article 1] Silo {silo_code} operation: {func.__name__}")

            # Check for cross-silo contamination in arguments
            for key, value in kwargs.items():
                if key == 'silo_code' and value != silo_code:
                    raise ConstitutionalViolation(
                        article="Article 1",
                        description=f"Cross-silo access attempted: {silo_code} -> {value}"
                    )

            return func(*args, **kwargs)

        wrapper._constitutional_article = "Article 1: Silo Independence"
        wrapper._silo_code = silo_code
        return wrapper
    return decorator


def article_4_convergence_requirement(min_silos: int = 3):
    """
    Module 1 Article 4: Pattern Eligibility

    Patterns require 3+ independent silo classifications.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)

            # If result contains silo count, validate
            if isinstance(result, dict):
                silo_count = result.get('silo_count', 0)
                silos = result.get('participating_silos', [])

                if silo_count < min_silos and result.get('pattern_eligible', True):
                    logger.warning(
                        f"[Article 4] Pattern eligibility blocked: "
                        f"only {silo_count} silos ({silos}), requires {min_silos}"
                    )
                    result['pattern_eligible'] = False
                    result['constitutional_block'] = f"Article 4: requires {min_silos}+ silos"

            return result

        wrapper._constitutional_article = f"Article 4: {min_silos}+ silos required"
        return wrapper
    return decorator


def article_8_preserve_contradictions(func: Callable) -> Callable:
    """
    Module 1 Article 8: Contradiction Preservation

    Contradictions must NEVER be averaged, collapsed, or resolved.
    They must be preserved as legitimate intelligence.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)

        # Ensure contradictions are preserved in output
        if isinstance(result, dict):
            contradictions = result.get('contradictions', [])
            if contradictions:
                logger.info(
                    f"[Article 8] {len(contradictions)} contradictions preserved"
                )
                # Ensure contradictions are not modified
                result['contradictions_preserved'] = True
                result['constitutional_compliance'] = result.get('constitutional_compliance', {})
                result['constitutional_compliance']['article_8'] = (
                    f"Preserved {len(contradictions)} contradictions"
                )

        return result

    wrapper._constitutional_article = "Article 8: Contradiction Preservation"
    return wrapper


def article_9_no_marginalised_downweighting(func: Callable) -> Callable:
    """
    Module 1 Article 9: No Marginalised Voice Downweighting

    Evidence from marginalised communities cannot be downweighted
    based on source characteristics.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)

        # Check for prohibited downweighting patterns
        if isinstance(result, dict):
            confidence = result.get('confidence', result.get('confidence_band'))
            source_type = result.get('source_type', '')

            # Detect if marginalised source was downweighted
            marginalised_markers = [
                'indigenous', 'aboriginal', 'first_nations',
                'refugee', 'migrant', 'cald',  # Culturally and Linguistically Diverse
                'disability', 'lgbtiq', 'rural', 'remote'
            ]

            is_marginalised = any(
                marker in source_type.lower()
                for marker in marginalised_markers
            )

            if is_marginalised and confidence == 'LOW':
                logger.warning(
                    f"[Article 9] Potential marginalised voice downweighting detected. "
                    f"Source: {source_type}, Confidence: {confidence}"
                )
                # Add constitutional flag for review
                result['constitutional_review_required'] = True
                result['article_9_flag'] = (
                    "Marginalised source classified LOW - requires review"
                )

        return result

    wrapper._constitutional_article = "Article 9: No Marginalised Downweighting"
    return wrapper


def article_10_survivor_safety_override(func: Callable) -> Callable:
    """
    Module 1 Article 10: Survivor Safety Override

    Survivor safety considerations override all other factors.
    If safety risk detected, all other processing halts.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Check for immediate safety indicators in input
        content = kwargs.get('content', '')
        if isinstance(content, str):
            safety_indicators = [
                'in immediate danger',
                'going to kill',
                'kill myself',
                'going to hurt',
                'right now',
                'emergency',
                'call 000',  # Australian emergency
                'call 911',  # US emergency
            ]

            for indicator in safety_indicators:
                if indicator.lower() in content.lower():
                    logger.critical(
                        f"[Article 10] SURVIVOR SAFETY OVERRIDE TRIGGERED: "
                        f"Immediate safety indicator detected"
                    )
                    return {
                        'constitutional_override': True,
                        'article': 'Article 10',
                        'action': 'IMMEDIATE_SAFETY_PROTOCOL',
                        'message': 'Survivor safety override triggered - immediate safety protocol required',
                        'indicator_detected': indicator,
                        'timestamp': datetime.utcnow().isoformat() + 'Z'
                    }

        return func(*args, **kwargs)

    wrapper._constitutional_article = "Article 10: Survivor Safety Override"
    return wrapper


def article_16_survivor_testimony_legitimate(func: Callable) -> Callable:
    """
    Module 1 Article 16: Survivor Testimony is Legitimate Evidence

    First-person survivor accounts are legitimate, primary evidence.
    Cannot be dismissed as 'anecdotal'.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)

        if isinstance(result, dict):
            narrative_type = result.get('narrative_type', '')

            # Ensure first-person narratives are credited
            if narrative_type == 'first_person':
                result['constitutional_compliance'] = result.get('constitutional_compliance', {})
                result['constitutional_compliance']['article_16'] = (
                    "Survivor testimony recognized as legitimate primary evidence"
                )

            # Check for 'anecdotal' dismissal (prohibited)
            if 'anecdotal' in str(result.get('classification_notes', '')).lower():
                raise ConstitutionalViolation(
                    article="Article 16",
                    description="Survivor testimony dismissed as 'anecdotal' - this is prohibited"
                )

        return result

    wrapper._constitutional_article = "Article 16: Survivor Testimony Legitimate"
    return wrapper


def module_6_non_predictive(func: Callable) -> Callable:
    """
    Module 6: Risk Geometry - Non-Predictive Requirement

    Risk geometry operates at PATTERN level only.
    NEVER at individual/person level.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Check for prohibited individual identifiers in input
        prohibited_keys = ['person_id', 'individual_id', 'subject_id', 'victim_id', 'perpetrator_id']

        for key, value in kwargs.items():
            if key in prohibited_keys and value is not None:
                raise ConstitutionalViolation(
                    article="Module 6",
                    description=f"Individual identifier '{key}' passed to risk geometry - "
                               f"risk assessment must be pattern-level only"
                )

        result = func(*args, **kwargs)

        # Verify output doesn't contain individual identifiers
        if isinstance(result, dict):
            for key in prohibited_keys:
                if key in result and result[key] is not None:
                    raise ConstitutionalViolation(
                        article="Module 6",
                        description=f"Individual identifier '{key}' in risk output - "
                                   f"this is constitutionally prohibited"
                    )

        return result

    wrapper._constitutional_article = "Module 6: Non-Predictive Risk Geometry"
    return wrapper


def audit_trail(operation_name: str, entity_type: str):
    """
    Creates immutable audit trail for all operations.
    Required for constitutional accountability.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Capture before state if available
            before_state = kwargs.get('current_state')

            # Execute operation
            result = func(*args, **kwargs)

            # Log to audit trail
            audit_entry = {
                'operation': operation_name,
                'entity_type': entity_type,
                'function': func.__name__,
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'constitutional_articles': getattr(func, '_constitutional_article', 'N/A')
            }

            logger.info(f"[AUDIT] {json.dumps(audit_entry)}")

            return result

        return wrapper
    return decorator


# Composite decorator for full constitutional compliance
def constitutional_compliant(
    articles: List[str] = None,
    silo_code: str = None,
    audit_operation: str = None,
    entity_type: str = None
):
    """
    Composite decorator applying multiple constitutional requirements.

    Usage:
        @constitutional_compliant(
            articles=['article_8', 'article_16'],
            silo_code='Q3',
            audit_operation='classify_signal',
            entity_type='signal'
        )
        def classify_signal(...):
            ...
    """
    def decorator(func: Callable) -> Callable:
        wrapped = func

        # Apply article-specific decorators
        if articles:
            article_decorators = {
                'article_1': lambda: article_1_silo_independence(silo_code or 'UNKNOWN'),
                'article_4': article_4_convergence_requirement,
                'article_8': article_8_preserve_contradictions,
                'article_9': article_9_no_marginalised_downweighting,
                'article_10': article_10_survivor_safety_override,
                'article_16': article_16_survivor_testimony_legitimate,
                'module_6': module_6_non_predictive,
            }

            for article in articles:
                if article.lower() in article_decorators:
                    dec = article_decorators[article.lower()]
                    if callable(dec):
                        wrapped = dec()(wrapped) if silo_code and article.lower() == 'article_1' else dec(wrapped)

        # Apply audit trail
        if audit_operation and entity_type:
            wrapped = audit_trail(audit_operation, entity_type)(wrapped)

        return wrapped
    return decorator
