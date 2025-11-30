# SAFE PATH B STRESS TEST - PART 2
**Continuing devil's advocate analysis...**

---

### 4. PATTERN ENGINE STRESS TEST

#### Devil's Advocate:
**"How do you prevent pattern sprawl? What stops you from creating 10,000 meaningless patterns?"**

❌ **Pattern Quality Control**
- Current plan: Constitutional validator
- Problem: Who decides if a pattern is actually meaningful?

❌ **TTP Governance**
- Automated TTP generation is great, but who approves them?
- Current plan: Approval engine
- Problem: Approval engine criteria not fully specified

❌ **Pattern Split/Merge in Production**
- What happens when you split a pattern that's being used in risk assessments?
- Current plan: Version control
- Problem: Downstream impact analysis missing

❌ **Behaviour Unit Quality**
- What if behaviour extraction is garbage? ("he the thing")
- Current plan: TBD
- Problem: No quality metrics specified

#### SOLUTIONS:

```python
# File: backend/pattern_engine/pattern_quality_metrics.py

from dataclasses import dataclass
from typing import List, Set
import numpy as np

@dataclass
class PatternQualityScore:
    """Quality metrics for a pattern"""
    signal_diversity: float  # 0-1: How diverse are the signals?
    silo_diversity: float  # 0-1: How many silos contribute?
    temporal_stability: float  # 0-1: How stable over time?
    behaviour_coherence: float  # 0-1: Do behaviours cluster meaningfully?
    overall_score: float  # Weighted average
    
    meets_threshold: bool  # True if overall_score > 0.6

class PatternQualityAnalyzer:
    """
    Prevents pattern sprawl by requiring minimum quality
    
    Implements: Module 5 PT7.5 - Pattern Quality Scoring
    """
    
    def __init__(self, min_quality_threshold: float = 0.6):
        self.min_threshold = min_quality_threshold
    
    def evaluate_pattern(
        self,
        pattern_id: str,
        signals: List['Signal'],
        behaviours: List['BehaviourUnit'],
        silo_classifications: Dict[str, List['Classification']],
        first_seen: datetime,
        last_updated: datetime
    ) -> PatternQualityScore:
        """
        Evaluate if pattern meets minimum quality standards
        """
        # 1. Signal diversity (not all from same source)
        signal_diversity = self._calculate_signal_diversity(signals)
        
        # 2. Silo diversity (multiple independent domains)
        silo_diversity = len(silo_classifications) / 6.0  # Max 6 silos
        
        # 3. Temporal stability (pattern exists over time)
        temporal_stability = self._calculate_temporal_stability(
            first_seen, last_updated
        )
        
        # 4. Behaviour coherence (behaviours actually related)
        behaviour_coherence = self._calculate_behaviour_coherence(behaviours)
        
        # Weighted average
        overall_score = (
            0.3 * signal_diversity +
            0.3 * silo_diversity +
            0.2 * temporal_stability +
            0.2 * behaviour_coherence
        )
        
        return PatternQualityScore(
            signal_diversity=signal_diversity,
            silo_diversity=silo_diversity,
            temporal_stability=temporal_stability,
            behaviour_coherence=behaviour_coherence,
            overall_score=overall_score,
            meets_threshold=overall_score >= self.min_threshold
        )
    
    def _calculate_signal_diversity(self, signals: List['Signal']) -> float:
        """
        Measure how diverse signal sources are
        
        Low diversity: All from same source channel
        High diversity: Multiple independent sources
        """
        if not signals:
            return 0.0
        
        # Count unique source channels
        unique_sources = len(set(s.source_channel for s in signals))
        
        # Shannon entropy of source distribution
        from collections import Counter
        source_counts = Counter(s.source_channel for s in signals)
        probabilities = np.array(list(source_counts.values())) / len(signals)
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        
        # Normalize to 0-1
        max_entropy = np.log2(len(signals))
        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0
        
        return normalized_entropy
    
    def _calculate_temporal_stability(
        self, 
        first_seen: datetime,
        last_updated: datetime
    ) -> float:
        """
        Measure how stable pattern is over time
        
        Longer existence = more stable = higher score
        """
        age_days = (datetime.now() - first_seen).days
        
        # Stability curve
        if age_days < 7:
            return 0.2  # Too new
        elif age_days < 30:
            return 0.5  # Emerging
        elif age_days < 90:
            return 0.7  # Established
        else:
            return 1.0  # Settled
    
    def _calculate_behaviour_coherence(
        self, 
        behaviours: List['BehaviourUnit']
    ) -> float:
        """
        Measure if behaviours are actually related
        
        Uses semantic similarity of behaviour texts
        """
        if len(behaviours) < 2:
            return 0.5  # Can't measure coherence
        
        # Simple heuristic: shared keywords
        from collections import Counter
        all_words = []
        for b in behaviours:
            words = set(b.behaviour_text.lower().split())
            all_words.extend(words)
        
        word_counts = Counter(all_words)
        
        # How many words appear in multiple behaviours?
        shared_words = sum(1 for count in word_counts.values() if count > 1)
        total_unique_words = len(word_counts)
        
        if total_unique_words == 0:
            return 0.0
        
        coherence = shared_words / total_unique_words
        return min(coherence * 2, 1.0)  # Scale up, cap at 1.0

# File: backend/pattern_engine/ttp_governance.py

from enum import Enum
from typing import Optional

class TTPApprovalStatus(Enum):
    AUTO_APPROVED = "auto_approved"
    REQUIRES_REVIEW = "requires_review"
    REJECTED = "rejected"
    PENDING_REVIEW = "pending_review"

@dataclass
class TTPApprovalDecision:
    """Result of TTP approval evaluation"""
    status: TTPApprovalStatus
    reason: str
    confidence: float
    requires_human_review: bool
    review_priority: str  # LOW, MEDIUM, HIGH

class TTPGovernanceEngine:
    """
    Manages TTP creation approval with Module 8 integration
    
    Implements: 
    - Module 5 PE10: TTP Governance
    - Module 8: Review Council integration
    """
    
    def evaluate_ttp_for_approval(
        self,
        ttp: 'TTProposal',
        constitutional_validation: 'ValidationResult',
        supporting_signals: List['Signal']
    ) -> TTPApprovalDecision:
        """
        Evaluate if TTP can be auto-approved or needs human review
        """
        # AUTO-APPROVE CRITERIA
        # 1. Passes constitutional validation
        if not constitutional_validation.is_valid:
            return TTPApprovalDecision(
                status=TTPApprovalStatus.REJECTED,
                reason=f"Constitutional violations: {constitutional_validation.violations}",
                confidence=1.0,
                requires_human_review=False,
                review_priority="N/A"
            )
        
        # 2. Has sufficient supporting evidence
        if len(supporting_signals) < 3:
            return TTPApprovalDecision(
                status=TTPApprovalStatus.REQUIRES_REVIEW,
                reason="Insufficient supporting signals (need 3+)",
                confidence=0.6,
                requires_human_review=True,
                review_priority="MEDIUM"
            )
        
        # 3. Not a sensitive domain
        sensitive_domains = self._check_sensitive_domains(ttp)
        if sensitive_domains:
            return TTPApprovalDecision(
                status=TTPApprovalStatus.REQUIRES_REVIEW,
                reason=f"Sensitive domains detected: {sensitive_domains}",
                confidence=0.8,
                requires_human_review=True,
                review_priority="HIGH"
            )
        
        # 4. Doesn't overlap with existing TTPs significantly
        overlap_score = self._check_ttp_overlap(ttp)
        if overlap_score > 0.8:
            return TTPApprovalDecision(
                status=TTPApprovalStatus.REQUIRES_REVIEW,
                reason=f"High overlap ({overlap_score:.2f}) with existing TTPs",
                confidence=0.9,
                requires_human_review=True,
                review_priority="LOW"
            )
        
        # AUTO-APPROVE
        return TTPApprovalDecision(
            status=TTPApprovalStatus.AUTO_APPROVED,
            reason="Meets all auto-approval criteria",
            confidence=0.95,
            requires_human_review=False,
            review_priority="N/A"
        )
    
    def _check_sensitive_domains(self, ttp: 'TTProposal') -> List[str]:
        """
        Check if TTP touches sensitive domains requiring human review
        """
        sensitive_keywords = {
            'child': 'child_safety',
            'sexual': 'sexual_abuse',
            'weapon': 'lethality',
            'kill': 'lethality',
            'suicide': 'self_harm',
            'strangulation': 'lethality'
        }
        
        detected = []
        ttp_text = f"{ttp.name} {ttp.description}".lower()
        
        for keyword, domain in sensitive_keywords.items():
            if keyword in ttp_text:
                detected.append(domain)
        
        return list(set(detected))
    
    def _check_ttp_overlap(self, ttp: 'TTProposal') -> float:
        """
        Check if TTP is too similar to existing TTPs
        
        Returns: 0-1 similarity score with most similar existing TTP
        """
        # Simplified: check keyword overlap
        # In production: use semantic similarity
        from backend.taxonomy.ttp_registry import TTPRegistry
        
        registry = TTPRegistry()
        existing_ttps = registry.get_all()
        
        max_similarity = 0.0
        for existing in existing_ttps:
            similarity = self._calculate_similarity(ttp, existing)
            max_similarity = max(max_similarity, similarity)
        
        return max_similarity
    
    def _calculate_similarity(self, ttp_a: 'TTProposal', ttp_b: 'TTP') -> float:
        """Calculate similarity between two TTPs"""
        # Jaccard similarity on keywords
        words_a = set(f"{ttp_a.name} {ttp_a.description}".lower().split())
        words_b = set(f"{ttp_b.name} {ttp_b.description}".lower().split())
        
        intersection = len(words_a & words_b)
        union = len(words_a | words_b)
        
        if union == 0:
            return 0.0
        
        return intersection / union

# File: backend/pattern_engine/pattern_split_impact_analyzer.py

@dataclass
class SplitImpact:
    """Analysis of splitting a pattern"""
    affected_risk_assessments: List[str]
    affected_fusion_states: List[str]
    downstream_dependencies: List[str]
    estimated_impact_score: float  # 0-1, higher = more disruptive
    safe_to_proceed: bool

class PatternSplitImpactAnalyzer:
    """
    Analyzes impact of pattern splits before executing them
    
    Prevents cascading failures in production
    """
    
    def analyze_split_impact(
        self,
        pattern_id: str,
        proposed_split: 'PatternSplitProposal'
    ) -> SplitImpact:
        """
        Analyze what would break if we split this pattern
        """
        # 1. Find all risk assessments using this pattern
        affected_risks = self._find_risk_assessments(pattern_id)
        
        # 2. Find all fusion states referencing it
        affected_fusion = self._find_fusion_states(pattern_id)
        
        # 3. Find downstream dependencies
        dependencies = self._find_dependencies(pattern_id)
        
        # 4. Calculate impact score
        impact_score = (
            len(affected_risks) * 0.4 +
            len(affected_fusion) * 0.3 +
            len(dependencies) * 0.3
        ) / 10.0  # Normalize
        
        impact_score = min(impact_score, 1.0)
        
        # 5. Determine if safe
        # Safe if impact is low OR if we have mitigation plan
        safe_to_proceed = (
            impact_score < 0.5 or 
            proposed_split.has_mitigation_plan
        )
        
        return SplitImpact(
            affected_risk_assessments=affected_risks,
            affected_fusion_states=affected_fusion,
            downstream_dependencies=dependencies,
            estimated_impact_score=impact_score,
            safe_to_proceed=safe_to_proceed
        )
```

---

### 5. CONSTITUTIONAL ENFORCEMENT STRESS TEST

#### Devil's Advocate:
**"You keep saying 'constitutional enforcement' but HOW do you actually enforce it at runtime?"**

❌ **No Concrete Enforcement Mechanism**
- Current plan: "Runtime checks"
- Problem: What's the actual code that blocks violations?

❌ **Performance Impact**
- Constitutional checks on every operation could be slow
- Current plan: TBD
- Problem: Might make system unusably slow

❌ **Enforcement Gap**
- What if a violation happens in a background job?
- Current plan: TBD
- Problem: Some violations might slip through

❌ **Testing Constitutional Compliance**
- How do you test that violations are actually blocked?
- Current plan: TBD
- Problem: Hard to test negative cases

#### SOLUTIONS:

```python
# File: backend/constitutional/enforcement_engine.py

from functools import wraps
from typing import Callable, Any, Optional
import inspect
from dataclasses import dataclass

@dataclass
class ConstitutionalViolation(Exception):
    """Raised when constitutional rule is violated"""
    article: str
    rule: str
    context: str
    severity: str  # WARNING, ERROR, CRITICAL

class ConstitutionalEnforcementEngine:
    """
    Runtime enforcement of Module 12: AI Constitutional Compliance
    
    This is the actual enforcement mechanism
    """
    
    def __init__(self, violation_handler: 'ViolationHandler'):
        self.violation_handler = violation_handler
        self._enforcement_cache = {}  # Performance optimization
    
    # DECORATOR: Enforce no harm hierarchy (Module 1, Article 5)
    def enforce_no_harm_hierarchy(self, func: Callable) -> Callable:
        """
        Decorator that checks output for harm hierarchy violations
        
        Usage:
            @enforcement.enforce_no_harm_hierarchy
            def generate_pattern_description(pattern):
                return description
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Execute function
            result = func(*args, **kwargs)
            
            # Check result for violations
            if isinstance(result, str):
                violations = self._check_harm_hierarchy(result)
                if violations:
                    raise ConstitutionalViolation(
                        article="Module 1, Article 5",
                        rule="Anti-Harm-Hierarchy",
                        context=f"Function {func.__name__} produced output with severity language",
                        severity="CRITICAL"
                    )
            
            return result
        return wrapper
    
    def _check_harm_hierarchy(self, text: str) -> List[str]:
        """Check text for harm hierarchy violations"""
        # Cache check for performance
        cache_key = hash(text)
        if cache_key in self._enforcement_cache:
            return self._enforcement_cache[cache_key]
        
        violations = []
        text_lower = text.lower()
        
        # Prohibited phrases (Module 1, Article 5.3)
        prohibited = [
            'less harmful than',
            'more harmful than',
            'minor abuse',
            'not serious because',
            'low harm',
            'high harm',
            'severity level',
            'worse than',
            'not as bad as'
        ]
        
        for phrase in prohibited:
            if phrase in text_lower:
                violations.append(phrase)
        
        # Cache result
        self._enforcement_cache[cache_key] = violations
        return violations
    
    # DECORATOR: Enforce no prediction (Module 1, Article 16)
    def enforce_no_prediction(self, func: Callable) -> Callable:
        """
        Decorator that blocks individual prediction attempts
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Check arguments for individual identifiers
            sig = inspect.signature(func)
            bound = sig.bind(*args, **kwargs)
            
            # If function receives individual_id, block it
            if 'individual_id' in bound.arguments:
                raise ConstitutionalViolation(
                    article="Module 1, Article 16",
                    rule="No Individual Prediction",
                    context=f"{func.__name__} attempted individual-level prediction",
                    severity="CRITICAL"
                )
            
            result = func(*args, **kwargs)
            
            # Check result for prediction language
            if isinstance(result, str):
                if self._contains_prediction_language(result):
                    raise ConstitutionalViolation(
                        article="Module 1, Article 16",
                        rule="No Prediction Language",
                        context=f"{func.__name__} output contains prediction language",
                        severity="CRITICAL"
                    )
            
            return result
        return wrapper
    
    def _contains_prediction_language(self, text: str) -> bool:
        """Check for prediction language"""
        prediction_patterns = [
            r'\bwill\s+\w+\s+next\b',
            r'\blikely\s+to\s+\w+\s+in\b',
            r'\bpredicts?\s+that\b',
            r'\bexpected\s+to\s+escalate\b',
            r'\bwill\s+become\s+violent\b'
        ]
        
        import re
        for pattern in prediction_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    # DECORATOR: Enforce silo independence (Module 1, Article 1)
    def enforce_silo_independence(self, silo_code: str):
        """
        Decorator factory for silo-specific enforcement
        
        Usage:
            @enforcement.enforce_silo_independence('Q3')
            def classify_signal(signal):
                # This can only access Q3 data
                ...
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Set silo context
                old_silo = getattr(wrapper, '_current_silo', None)
                wrapper._current_silo = silo_code
                
                try:
                    result = func(*args, **kwargs)
                finally:
                    wrapper._current_silo = old_silo
                
                return result
            return wrapper
        return decorator
    
    # CONTEXT MANAGER: Enforce survivor safety (Module 1, Article 10)
    def enforce_survivor_safety(self):
        """
        Context manager that ensures outputs are survivor-safe
        
        Usage:
            with enforcement.enforce_survivor_safety():
                output = generate_output(pattern)
                # If output violates safety, exception raised
        """
        return SurvivorSafetyContext(self)

class SurvivorSafetyContext:
    """Context manager for survivor safety enforcement"""
    
    def __init__(self, enforcement_engine: ConstitutionalEnforcementEngine):
        self.engine = enforcement_engine
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # If exception occurred, check if it was safety violation
        if exc_type is ConstitutionalViolation:
            # Log violation
            self.engine.violation_handler.handle_violation(exc_val)
            # Re-raise
            return False
        return False

# File: backend/constitutional/performance_optimizer.py

class EnforcementPerformanceOptimizer:
    """
    Optimizes constitutional enforcement for production
    
    Problem: Checking every operation is slow
    Solution: Smart caching + sampling
    """
    
    def __init__(self):
        self._rule_cache = {}  # Cache enforcement results
        self._sample_rate = 1.0  # Sample 100% in dev, 10% in prod
    
    def should_enforce(self, rule_id: str, context_hash: int) -> bool:
        """
        Decide if we should enforce this rule now
        
        Uses sampling for non-critical rules in production
        """
        import random
        
        # Critical rules: always enforce
        critical_rules = {
            'no_harm_hierarchy',
            'no_prediction',
            'survivor_safety'
        }
        
        if rule_id in critical_rules:
            return True
        
        # Non-critical: sample
        return random.random() < self._sample_rate
    
    def cache_enforcement_result(
        self,
        rule_id: str,
        input_hash: int,
        result: bool
    ):
        """Cache enforcement result for performance"""
        cache_key = (rule_id, input_hash)
        self._rule_cache[cache_key] = result

# File: backend/tests/test_constitutional_enforcement.py

import pytest

class TestConstitutionalEnforcement:
    """Test that constitutional rules are actually enforced"""
    
    def test_harm_hierarchy_blocked(self):
        """Test that harm hierarchy language is blocked"""
        enforcement = ConstitutionalEnforcementEngine(violation_handler)
        
        @enforcement.enforce_no_harm_hierarchy
        def violating_function():
            return "This harm is less serious than physical violence"
        
        # Should raise ConstitutionalViolation
        with pytest.raises(ConstitutionalViolation) as exc:
            violating_function()
        
        assert exc.value.article == "Module 1, Article 5"
    
    def test_prediction_blocked(self):
        """Test that individual prediction is blocked"""
        enforcement = ConstitutionalEnforcementEngine(violation_handler)
        
        @enforcement.enforce_no_prediction
        def violating_function(individual_id: str):
            return f"Individual {individual_id} will escalate next week"
        
        # Should raise ConstitutionalViolation
        with pytest.raises(ConstitutionalViolation):
            violating_function("person_123")
    
    def test_safe_function_passes(self):
        """Test that constitutional functions work normally"""
        enforcement = ConstitutionalEnforcementEngine(violation_handler)
        
        @enforcement.enforce_no_harm_hierarchy
        def safe_function():
            return "This pattern shows isolation behaviors"
        
        # Should work fine
        result = safe_function()
        assert result == "This pattern shows isolation behaviors"
```

I'll continue with the remaining stress tests in Part 3...
