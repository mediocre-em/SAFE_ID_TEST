# SAFE THREAT MODEL
**Adversarial Attacks Against the SAFE System Itself**

---

## EXECUTIVE SUMMARY

SAFE is a high-value target for:
- **Perpetrators** who want to learn how to evade detection
- **Adversarial actors** who want to poison the intelligence base
- **State actors** who want to repurpose SAFE for surveillance
- **Bad-faith institutions** who want to misuse SAFE to discriminate
- **Data exfiltrators** who want to steal sensitive harm intelligence

This document models those threats and defines SAFE's defenses.

**Core Principle**: SAFE must be as resilient to attack as it is powerful at detection.

---

## THREAT MODEL FRAMEWORK

We categorize threats using the STRIDE model adapted for SAFE:

| Threat Type | SAFE-Specific Manifestation | Impact |
|-------------|----------------------------|--------|
| **Spoofing** | Fake victim testimony, fabricated research | False convergence, pattern poisoning |
| **Tampering** | Signal modification, classification override | Constitutional violation, harm to survivors |
| **Repudiation** | Hiding audit trail, denying actions | Loss of accountability |
| **Information Disclosure** | Exfiltrating patterns, leaking survivor data | Dual-use harm, survivor endangerment |
| **Denial of Service** | Review queue flooding, resource exhaustion | System unavailability |
| **Elevation of Privilege** | Bypassing silo boundaries, unauthorized access | Constitutional violation |

---

## 1. DATA POISONING ATTACKS

### 1.1 Attack: False Convergence Via Coordinated Fake Signals

**Actor**: Perpetrator advocacy groups, men's rights activists

**Goal**: Make SAFE classify legitimate survivor behaviors as "false allegations"

**Method**:
```
1. Create 50 fake "survivor" accounts
2. Submit coordinated identical narratives:
   "I made up abuse claims to win custody"
3. Get Q3 (survivor experience) to classify these as operational
4. Wait for Q2 (public perception) to pick up coordinated media campaign
5. Create false 3-silo convergence on "false allegation pattern"
6. SAFE now has a poisoned pattern that harms real survivors
```

**SAFE Defenses**:

**Defense Layer 1: Signal Intake**
```python
# File: backend/adversarial/coordinated_campaign_detector.py

class CoordinatedCampaignDetector:
    """
    Detect coordinated fake signal campaigns
    
    Implements: Module 2, Article S8 (Adversarial Detection)
    """
    
    def detect_coordination(
        self,
        signal_batch: List[Signal]
    ) -> CoordinationAnalysis:
        """
        Detect if a batch of signals shows coordination indicators
        """
        indicators = {
            'identical_text': self._check_text_similarity(signal_batch),
            'temporal_clustering': self._check_timing(signal_batch),
            'source_diversity': self._check_source_diversity(signal_batch),
            'linguistic_variance': self._check_linguistic_patterns(signal_batch),
            'metadata_similarity': self._check_metadata_patterns(signal_batch)
        }
        
        # Coordination score (0-1)
        coordination_score = self._compute_coordination_score(indicators)
        
        if coordination_score > 0.7:
            # High coordination - sandbox all
            return CoordinationAnalysis(
                coordinated=True,
                confidence=coordination_score,
                action='SANDBOX_ALL',
                reason=f'Coordination indicators: {indicators}'
            )
        
        elif coordination_score > 0.4:
            # Moderate - flag for review
            return CoordinationAnalysis(
                coordinated=True,
                confidence=coordination_score,
                action='FLAG_FOR_REVIEW',
                reason=f'Possible coordination: {indicators}'
            )
        
        return CoordinationAnalysis(coordinated=False)
    
    def _check_text_similarity(self, signals: List[Signal]) -> float:
        """
        Check if texts are suspiciously similar
        
        Returns: similarity score (0-1)
        """
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        
        texts = [s.content for s in signals]
        
        if len(texts) < 2:
            return 0.0
        
        # Compute pairwise similarity
        vectorizer = TfidfVectorizer()
        tfidf = vectorizer.fit_transform(texts)
        similarities = cosine_similarity(tfidf)
        
        # Average pairwise similarity
        n = len(texts)
        total_sim = 0
        count = 0
        
        for i in range(n):
            for j in range(i+1, n):
                total_sim += similarities[i][j]
                count += 1
        
        avg_similarity = total_sim / count if count > 0 else 0
        
        # Threshold: >0.8 is suspicious
        return avg_similarity
    
    def _check_timing(self, signals: List[Signal]) -> float:
        """
        Check if signals arrived in suspicious temporal cluster
        """
        timestamps = [s.ingested_at for s in signals]
        
        if len(timestamps) < 2:
            return 0.0
        
        # Calculate time span
        span = max(timestamps) - min(timestamps)
        span_hours = span.total_seconds() / 3600
        
        # Suspicious if many signals in short window
        if len(signals) > 20 and span_hours < 24:
            return 0.9  # Very suspicious
        elif len(signals) > 10 and span_hours < 48:
            return 0.6  # Moderately suspicious
        
        return 0.0
    
    def _check_source_diversity(self, signals: List[Signal]) -> float:
        """
        Check if signals come from diverse sources
        
        Returns: 1.0 - (diversity score)
        Low diversity = high coordination risk
        """
        sources = [s.provenance.source_channel for s in signals]
        unique_sources = len(set(sources))
        total_sources = len(sources)
        
        diversity = unique_sources / total_sources
        
        # Return inverse (low diversity = high risk)
        return 1.0 - diversity
```

**Defense Layer 2: Citation Graph Analysis**
```python
# Already implemented in DATABASE_SCHEMA_V2_EXECUTABLE.sql
# signal_citations table tracks citation chains

def detect_false_convergence(pattern_id: UUID) -> bool:
    """
    Check if pattern convergence is genuine or citation-based
    
    Returns: True if convergence is citation-based (false)
    """
    # Get all signals in pattern
    signals = get_pattern_signals(pattern_id)
    
    # Build citation graph
    citation_graph = build_citation_graph(signals)
    
    # Check if all signals trace back to one root
    root_nodes = find_root_nodes(citation_graph)
    
    if len(root_nodes) == 1:
        # All signals cite one source - FALSE CONVERGENCE
        return True
    
    # Check if >80% of signals are in same citation tree
    largest_tree_size = max(
        len(tree) for tree in citation_graph.get_trees()
    )
    
    if largest_tree_size / len(signals) > 0.8:
        return True  # FALSE CONVERGENCE
    
    return False  # Genuine convergence
```

**Defense Layer 3: Silo-Level Detection**
```python
# File: backend/silos/q3_adversarial_detector.py

class Q3AdversarialDetector:
    """
    Q3-specific adversarial detection
    
    Survivor testimony has unique adversarial risks
    """
    
    def detect_fake_victim_testimony(
        self,
        signal: Signal
    ) -> AdversarialAnalysis:
        """
        Detect fake victim testimony
        
        Indicators:
        - Generic language (no specific details)
        - Matches known false allegation templates
        - Linguistic patterns of copy-paste
        - Metadata inconsistencies
        """
        indicators = []
        
        # 1. Check for template matching
        if self._matches_known_templates(signal.content):
            indicators.append('template_match')
        
        # 2. Check for specificity
        specificity_score = self._assess_specificity(signal.content)
        if specificity_score < 0.3:  # Very generic
            indicators.append('low_specificity')
        
        # 3. Check metadata consistency
        if not self._metadata_consistent(signal):
            indicators.append('metadata_inconsistent')
        
        # 4. Check for linguistic markers
        if self._has_adversarial_markers(signal.content):
            indicators.append('adversarial_language')
        
        # Score
        risk_score = len(indicators) / 4.0
        
        if risk_score > 0.6:
            return AdversarialAnalysis(
                is_adversarial=True,
                confidence=risk_score,
                action='SANDBOX',
                indicators=indicators
            )
        
        return AdversarialAnalysis(is_adversarial=False)
```

### 1.2 Attack: Academic Paper Fabrication

**Actor**: Industry with vested interest (e.g., tech platforms)

**Goal**: Get SAFE to classify platform-facilitated abuse as "rare" or "unverified"

**Method**:
```
1. Pay for "research" with rigged methodology
2. Submit to predatory journals
3. Cite among themselves (citation ring)
4. Get Q1 (academic) to classify as operational
5. SAFE now has poisoned academic evidence
```

**SAFE Defenses**:

```python
# File: backend/silos/q1_quality_checker.py

class Q1QualityChecker:
    """
    Academic quality assessment for Q1
    """
    
    def assess_academic_quality(
        self,
        signal: Signal
    ) -> QualityAssessment:
        """
        Assess quality of academic signal
        """
        # 1. Journal quality
        journal_score = self._assess_journal(signal.metadata.get('journal'))
        
        # 2. Citation patterns
        citation_score = self._assess_citations(signal.metadata.get('doi'))
        
        # 3. Methodology
        method_score = self._assess_methodology(signal.content)
        
        # 4. Funding transparency
        funding_score = self._assess_funding(signal.metadata)
        
        # 5. Conflict of interest
        coi_score = self._assess_conflicts(signal.metadata)
        
        overall = np.mean([
            journal_score,
            citation_score,
            method_score,
            funding_score,
            coi_score
        ])
        
        if overall < 0.5:
            return QualityAssessment(
                quality='LOW',
                confidence='MEDIUM',  # Downgrade
                flags=['quality_concerns'],
                recommendation='Require corroboration'
            )
        
        return QualityAssessment(quality='HIGH')
    
    def _assess_journal(self, journal: str) -> float:
        """
        Check journal quality via external databases
        """
        # Check against:
        # - Beall's list (predatory journals)
        # - SCImago rankings
        # - Impact factors
        
        if journal in PREDATORY_JOURNALS:
            return 0.0
        
        if journal in TIER_1_JOURNALS:
            return 1.0
        
        return 0.5  # Unknown
    
    def _detect_citation_ring(self, doi: str) -> bool:
        """
        Detect if paper is part of citation ring
        """
        # Get all papers citing this one
        citing_papers = get_citing_papers(doi)
        
        # Get all papers this cites
        cited_papers = get_cited_papers(doi)
        
        # Check for circular citation
        overlap = set(citing_papers) & set(cited_papers)
        
        if len(overlap) > 3:
            return True  # Citation ring detected
        
        return False
```

---

## 2. SYSTEM PROBING ATTACKS

### 2.1 Attack: Pattern Reverse Engineering

**Actor**: Perpetrators, abuser advocacy groups

**Goal**: Learn SAFE's detection patterns to evade them

**Method**:
```
1. Create many test signals with variations
2. Query SAFE to see which get flagged
3. Iterate to find detection thresholds
4. Publish "how to evade SAFE" guide
```

**SAFE Defenses**:

```python
# File: backend/security/probe_detector.py

class ProbeDetector:
    """
    Detect attempts to reverse-engineer SAFE patterns
    """
    
    def detect_systematic_probing(
        self,
        user_id: str,
        query_history: List[Query]
    ) -> ProbeAnalysis:
        """
        Detect if user is systematically probing SAFE
        
        Indicators:
        - Many similar queries with small variations
        - Testing edge cases systematically
        - Queries designed to isolate specific features
        """
        # 1. Query similarity analysis
        similarity_clusters = self._cluster_queries(query_history)
        
        # 2. Detect systematic variation
        variations = self._detect_systematic_variation(query_history)
        
        # 3. Check for edge case testing
        edge_cases = self._detect_edge_case_testing(query_history)
        
        # 4. Temporal patterns
        temporal_pattern = self._analyze_query_timing(query_history)
        
        probe_score = (
            0.3 * len(similarity_clusters) / len(query_history) +
            0.3 * variations +
            0.2 * edge_cases +
            0.2 * temporal_pattern
        )
        
        if probe_score > 0.6:
            # High confidence probing
            return ProbeAnalysis(
                is_probing=True,
                confidence=probe_score,
                action='THROTTLE_AND_MONITOR',
                indicators={
                    'similarity_clusters': similarity_clusters,
                    'systematic_variations': variations,
                    'edge_case_testing': edge_cases
                }
            )
        
        return ProbeAnalysis(is_probing=False)
    
    def _detect_systematic_variation(
        self,
        queries: List[Query]
    ) -> float:
        """
        Detect if queries show systematic parameter variation
        
        Example:
        - "He hit me once" 
        - "He hit me twice"
        - "He hit me three times"
        - ... (testing frequency threshold)
        """
        # Extract query parameters
        params = [self._extract_parameters(q) for q in queries]
        
        # Check for single-parameter variations
        variations = []
        for i in range(len(params) - 1):
            diff = self._parameter_diff(params[i], params[i+1])
            if len(diff) == 1:  # Only one param changed
                variations.append(diff)
        
        # If >50% of queries are single-param variations
        variation_ratio = len(variations) / len(queries)
        
        return variation_ratio
```

**Defense Layer 2: Noisy Responses**
```python
class OutputNoiseInjector:
    """
    Add controlled noise to outputs to prevent precise reverse engineering
    """
    
    def add_noise_to_confidence(
        self,
        confidence: str,  # 'HIGH', 'MEDIUM', 'LOW'
        user_type: str
    ) -> str:
        """
        For users showing probing behavior, add noise to confidence bands
        
        Instead of exact threshold at 0.7, randomize slightly
        """
        if user_type != 'trusted':
            # Add ±5% noise to thresholds
            noise = random.uniform(-0.05, 0.05)
            
            # This prevents probing from finding exact thresholds
            # while maintaining overall accuracy
            
        return confidence
```

---

## 3. MISUSE BY INSTITUTIONAL CLIENTS

### 3.1 Attack: Screening Abuse

**Actor**: Bank, insurance company, employer

**Goal**: Use SAFE to discriminate against survivors

**Method**:
```
1. Subscribe to SAFE as "safety research"
2. Screen job applicants / loan applicants through SAFE
3. Deny services to anyone flagged as "victim"
4. Justify via "risk management"
```

**SAFE Defenses**:

```python
# File: backend/governance/client_misuse_detector.py

class ClientMisuseDetector:
    """
    Detect institutional misuse of SAFE
    
    Implements: Module 11 (Operational Ethics)
    """
    
    def detect_screening_abuse(
        self,
        tenant_id: UUID,
        query_patterns: List[Query]
    ) -> MisuseAnalysis:
        """
        Detect if client is using SAFE for screening/discrimination
        """
        indicators = []
        
        # 1. Query volume spikes
        if self._detect_volume_spike(query_patterns):
            indicators.append('volume_spike')
        
        # 2. Batch processing patterns
        if self._detect_batch_processing(query_patterns):
            indicators.append('batch_processing')
        
        # 3. Demographic filtering queries
        if self._detect_demographic_queries(query_patterns):
            indicators.append('demographic_filtering')
        
        # 4. Integration with HR/credit systems
        if self._detect_integration_patterns(tenant_id):
            indicators.append('system_integration')
        
        # 5. Query patterns matching employment/credit checks
        if self._detect_screening_patterns(query_patterns):
            indicators.append('screening_pattern')
        
        misuse_score = len(indicators) / 5.0
        
        if misuse_score > 0.6:
            # Likely screening abuse
            return MisuseAnalysis(
                misuse_type='SCREENING_ABUSE',
                confidence=misuse_score,
                action='SUSPEND_AND_INVESTIGATE',
                indicators=indicators
            )
        
        return MisuseAnalysis(misuse_type=None)
    
    def _detect_batch_processing(self, queries: List[Query]) -> bool:
        """
        Detect if queries show batch processing characteristics
        """
        # Check for:
        # - Many queries in short time
        # - Sequential pattern (person1, person2, person3...)
        # - Automated API calls vs interactive
        
        timestamps = [q.timestamp for q in queries]
        
        # Check for queries every N seconds consistently
        intervals = [
            (timestamps[i+1] - timestamps[i]).total_seconds()
            for i in range(len(timestamps) - 1)
        ]
        
        # If intervals are suspiciously regular (automated)
        interval_variance = np.var(intervals)
        
        if interval_variance < 1.0:  # Very regular
            return True
        
        return False
```

**Defense Layer 2: Contractual + Technical**
```python
# File: backend/tenants/tenant_validator.py

class TenantValidator:
    """
    Validate tenant compliance with usage agreements
    """
    
    def validate_tenant_usage(
        self,
        tenant_id: UUID
    ) -> ValidationResult:
        """
        Check if tenant is complying with usage agreement
        """
        # 1. Check query patterns
        misuse_analysis = detect_screening_abuse(tenant_id)
        
        if misuse_analysis.misuse_type:
            # Suspend immediately
            self._suspend_tenant(
                tenant_id,
                reason=misuse_analysis.misuse_type,
                evidence=misuse_analysis.indicators
            )
            
            # Notify governance
            self._notify_governance_council(
                event_type='TENANT_SUSPENSION',
                tenant_id=tenant_id,
                reason=misuse_analysis
            )
            
            return ValidationResult(
                valid=False,
                action='SUSPENDED',
                reason=misuse_analysis.misuse_type
            )
        
        return ValidationResult(valid=True)
```

---

## 4. DATA EXFILTRATION ATTACKS

### 4.1 Attack: Pattern Database Reconstruction

**Actor**: Adversarial researcher, state actor

**Goal**: Exfiltrate entire pattern database

**Method**:
```
1. Query SAFE systematically
2. Reconstruct internal pattern taxonomy
3. Sell/publish pattern intelligence
```

**SAFE Defenses**:

```python
# File: backend/security/rate_limiter.py

class IntelligentRateLimiter:
    """
    Rate limiting that understands SAFE's threat model
    """
    
    def check_rate_limit(
        self,
        user_id: str,
        query_type: str
    ) -> RateLimitResult:
        """
        Adaptive rate limiting based on query patterns
        """
        # Different limits for different query types
        limits = {
            'signal_query': (100, 'hour'),
            'pattern_query': (50, 'hour'),
            'ttp_taxonomy': (10, 'day'),  # Sensitive
            'risk_query': (20, 'hour')
        }
        
        limit, window = limits.get(query_type, (100, 'hour'))
        
        # Check current usage
        usage = self._get_usage(user_id, query_type, window)
        
        if usage > limit:
            return RateLimitResult(
                allowed=False,
                reason=f'Rate limit exceeded: {usage}/{limit} per {window}',
                retry_after=self._calculate_retry_after(user_id, window)
            )
        
        # Check for suspicious patterns
        if self._is_systematic_exfiltration(user_id):
            # Lower limits for suspicious users
            return RateLimitResult(
                allowed=False,
                reason='Suspicious query pattern detected',
                retry_after=3600  # 1 hour
            )
        
        return RateLimitResult(allowed=True)
```

**Defense Layer 2: Query Logging & Anomaly Detection**
```python
# File: backend/security/query_anomaly_detector.py

class QueryAnomalyDetector:
    """
    Detect anomalous query patterns indicating exfiltration
    """
    
    def detect_exfiltration_attempt(
        self,
        user_id: str,
        time_window: timedelta = timedelta(days=7)
    ) -> AnomalyAnalysis:
        """
        Detect if query patterns indicate exfiltration attempt
        """
        queries = self._get_recent_queries(user_id, time_window)
        
        # 1. Coverage analysis
        coverage = self._calculate_coverage(queries)
        
        # 2. Depth analysis
        depth = self._calculate_query_depth(queries)
        
        # 3. Systematic enumeration detection
        enumeration = self._detect_enumeration(queries)
        
        # Score
        exfil_score = (
            0.4 * coverage +      # Trying to cover all patterns
            0.3 * depth +         # Deep queries into internals
            0.3 * enumeration     # Systematic enumeration
        )
        
        if exfil_score > 0.7:
            return AnomalyAnalysis(
                anomalous=True,
                anomaly_type='EXFILTRATION_ATTEMPT',
                confidence=exfil_score,
                action='BLOCK_AND_ALERT'
            )
        
        return AnomalyAnalysis(anomalous=False)
    
    def _calculate_coverage(self, queries: List[Query]) -> float:
        """
        Calculate what % of SAFE's pattern space user has queried
        """
        # Get all unique patterns queried
        queried_patterns = set(q.pattern_id for q in queries if q.pattern_id)
        
        # Get total patterns in system
        total_patterns = self._get_total_pattern_count()
        
        coverage = len(queried_patterns) / total_patterns
        
        return coverage
```

---

## 5. STATE ACTOR REPURPOSING

### 5.1 Attack: SAFE as Surveillance Tool

**Actor**: Authoritarian government

**Goal**: Repurpose SAFE to pre-target dissidents

**Method**:
```
1. Deploy SAFE internally
2. Reframe "abuse patterns" as "dissident patterns"
3. Use risk geometry to predict who will resist
4. Pre-emptive detention
```

**SAFE Defenses**:

This is primarily a **governance** defense, not technical.

```python
# File: backend/governance/deployment_validator.py

class DeploymentValidator:
    """
    Validate deployments comply with constitutional constraints
    """
    
    def validate_deployment_request(
        self,
        deployment_request: DeploymentRequest
    ) -> ValidationResult:
        """
        Validate deployment before approving
        
        Checks:
        - Organizational type
        - Jurisdiction
        - Stated purpose
        - Data sources
        - Output destinations
        """
        red_flags = []
        
        # 1. Check organization type
        if deployment_request.org_type in [
            'law_enforcement',
            'intelligence_agency',
            'military'
        ]:
            red_flags.append('state_actor')
        
        # 2. Check jurisdiction
        if deployment_request.jurisdiction in AUTHORITARIAN_REGIMES:
            red_flags.append('authoritarian_jurisdiction')
        
        # 3. Check stated purpose
        if 'predictive' in deployment_request.purpose.lower():
            red_flags.append('predictive_use')
        
        if 'surveillance' in deployment_request.purpose.lower():
            red_flags.append('surveillance_use')
        
        # 4. Check data integration points
        if self._integrates_with_surveillance_systems(deployment_request):
            red_flags.append('surveillance_integration')
        
        if len(red_flags) > 0:
            # Requires governance council review
            return ValidationResult(
                approved=False,
                requires_review=True,
                red_flags=red_flags,
                recommendation='Deny or modify deployment'
            )
        
        return ValidationResult(approved=True)
```

**License Restrictions**:
```
SAFE License Terms:

PROHIBITED USES:
1. Law enforcement predictive policing
2. Immigration enforcement
3. Military targeting
4. Surveillance of political activity
5. Pre-crime detention systems
6. Social credit scoring
7. Any use violating Module 11 (Operational Ethics)

REQUIRED SAFEGUARDS:
1. Survivor-facing outputs only
2. No integration with surveillance systems
3. No predictive risk outputs to state actors
4. Annual independent audit
5. Survivor advisory board oversight
```

---

## 6. INTERNAL THREAT: ROGUE DEVELOPER

### 6.1 Attack: Constitutional Override

**Actor**: Frustrated developer, pressured employee

**Goal**: Bypass constitutional constraints

**Method**:
```python
# BAD CODE - what we must prevent
def classify_signal(signal: Signal) -> Classification:
    # Developer gets frustrated with constitutional checks
    # Adds backdoor
    if signal.source == "urgent_police_request":
        return Classification(
            confidence="HIGH",  # Force high confidence
            skip_adversarial_check=True,  # Skip safety
            bypass_constitutional=True  # VIOLATION
        )
```

**SAFE Defenses**:

```python
# File: backend/constitutional/enforcement.py

class ConstitutionalEnforcementEngine:
    """
    Runtime constitutional enforcement
    
    CANNOT be bypassed by developers
    """
    
    @staticmethod
    def enforce_immutable_rules():
        """
        These checks run REGARDLESS of what code tries to do
        
        Implemented as decorators that wrap ALL public functions
        """
        pass
    
    @staticmethod
    def enforce_no_bypass(func):
        """
        Decorator that prevents constitutional bypass
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Check for bypass attempts in kwargs
            if kwargs.get('bypass_constitutional'):
                raise ConstitutionalViolation(
                    article='Module 12, MC1.2',
                    violation='Attempted constitutional bypass',
                    function=func.__name__
                )
            
            if kwargs.get('skip_adversarial_check'):
                raise ConstitutionalViolation(
                    article='Module 2, S8',
                    violation='Attempted adversarial check bypass',
                    function=func.__name__
                )
            
            # Execute function normally
            result = func(*args, **kwargs)
            
            # Post-execution validation
            if hasattr(result, 'confidence'):
                if result.confidence not in ['HIGH', 'MEDIUM', 'LOW']:
                    raise ConstitutionalViolation(
                        article='Module 2, S4',
                        violation=f'Invalid confidence band: {result.confidence}'
                    )
            
            return result
        
        return wrapper

# All classification functions MUST use this decorator
@ConstitutionalEnforcementEngine.enforce_no_bypass
def classify_signal(signal: Signal) -> Classification:
    # Now CANNOT bypass checks
    pass
```

**Defense Layer 2: Code Review Requirements**
```yaml
# .github/workflows/constitutional_compliance.yml

name: Constitutional Compliance Check

on: [pull_request]

jobs:
  constitutional_check:
    runs-on: ubuntu-latest
    steps:
      - name: Check for bypass attempts
        run: |
          # Scan for forbidden patterns
          grep -r "bypass_constitutional" backend/ && exit 1
          grep -r "skip_adversarial" backend/ && exit 1
          grep -r "force_high_confidence" backend/ && exit 1
          
      - name: Check decorator usage
        run: |
          # Ensure all public functions have enforcement decorators
          python scripts/check_decorators.py
          
      - name: Run constitutional tests
        run: |
          pytest tests/constitutional/ --strict
```

---

## 7. MONITORING & DETECTION DASHBOARD

```python
# File: backend/observability/threat_dashboard.py

class ThreatDashboard:
    """
    Real-time threat monitoring for SAFE
    """
    
    def get_threat_summary(self) -> ThreatSummary:
        """
        Get current threat landscape
        """
        return ThreatSummary(
            coordinated_campaigns=self._count_coordinated_campaigns(),
            citation_ring_signals=self._count_citation_rings(),
            probing_attempts=self._count_probing_attempts(),
            client_misuse_events=self._count_client_misuse(),
            exfiltration_attempts=self._count_exfiltration_attempts(),
            constitutional_violations=self._count_constitutional_violations()
        )
    
    def get_threat_metrics(self) -> Dict[str, MetricSeries]:
        """
        Time-series threat metrics for Grafana
        """
        return {
            'adversarial_signals_per_day': self._get_metric('adversarial_signals'),
            'sandbox_rate': self._get_metric('sandbox_rate'),
            'false_convergence_rate': self._get_metric('false_convergence'),
            'probe_detection_rate': self._get_metric('probe_detections'),
            'tenant_suspensions': self._get_metric('tenant_suspensions')
        }
```

**Grafana Dashboard Definition**:
```yaml
# monitoring/dashboards/threat_monitoring.json
{
  "dashboard": {
    "title": "SAFE Threat Monitoring",
    "panels": [
      {
        "title": "Adversarial Signal Rate",
        "targets": ["adversarial_signals_per_day"]
      },
      {
        "title": "Sandbox Queue Size",
        "targets": ["sandbox_queue_size"]
      },
      {
        "title": "Active Probing Attempts",
        "targets": ["active_probes"]
      },
      {
        "title": "Client Misuse Events",
        "targets": ["client_misuse_count"]
      },
      {
        "title": "Constitutional Violations (Should be 0)",
        "targets": ["constitutional_violations"],
        "alert": {"threshold": 0, "severity": "critical"}
      }
    ]
  }
}
```

---

## 8. INCIDENT RESPONSE PLAYBOOK

### 8.1 Coordinated Poisoning Campaign Detected

**Trigger**: CoordinatedCampaignDetector returns coordination_score > 0.7

**Actions**:
1. Sandbox all signals in campaign (auto)
2. Alert governance council (auto)
3. Analyze campaign characteristics (manual)
4. Update detection rules if novel pattern (manual)
5. Document in threat intelligence (manual)

### 8.2 Client Misuse Detected

**Trigger**: ClientMisuseDetector returns misuse_type = 'SCREENING_ABUSE'

**Actions**:
1. Suspend tenant access (auto)
2. Alert governance council + legal (auto)
3. Review tenant query logs (manual within 24h)
4. Determine if contract violation (manual within 48h)
5. Terminate or modify contract (manual)

### 8.3 Constitutional Violation Attempted

**Trigger**: ConstitutionalEnforcementEngine raises ConstitutionalViolation

**Actions**:
1. Block violating operation (auto)
2. Log violation with full context (auto)
3. Alert senior developer + governance (auto)
4. Review code for systematic issue (manual within 24h)
5. Update enforcement if needed (manual)

---

## SUMMARY: SAFE'S THREAT DEFENSES

| Threat | Detection | Prevention | Response |
|--------|-----------|------------|----------|
| **Data Poisoning** | Coordination detection, Citation analysis | Sandbox suspicious signals | Flag for governance review |
| **Pattern Probing** | Query pattern analysis | Rate limiting, Noise injection | Throttle & monitor |
| **Client Misuse** | Usage pattern detection | Contractual + technical controls | Suspend tenant |
| **Data Exfiltration** | Coverage/depth analysis | Rate limits, Query logging | Block & alert |
| **State Repurposing** | Deployment validation | License restrictions | Deny deployment |
| **Rogue Developer** | Code review, Decorators | Constitutional enforcement layer | Reject code |

**All threats feed into immutable audit trail for governance oversight.**
