# SAFE PATH B: COMPREHENSIVE STRESS TEST & DEVIL'S ADVOCATE
**Purpose**: Find every weakness before committing 6-9 months  
**Approach**: Attack the architecture, then fix it  
**Outcome**: Bulletproof implementation plan

---

## CRITICAL QUESTIONS THAT MUST BE ANSWERED

### 1. DATABASE SCHEMA STRESS TEST

#### Devil's Advocate:
**"Your schema is incomplete. Where are these?"**

❌ **Signal Supersession Chains**
- What if a signal is corrected multiple times?
- How do you track A → B → C → D supersession?
- Current schema: `superseded_by UUID` (only one hop)
- Problem: Can't reconstruct full chain

❌ **Temporal Versioning**
- How do you query "what did the system know on date X?"
- Current schema: No as-of-date support
- Problem: Can't audit historical decisions

❌ **Citation Chain Deduplication**
- How do you detect "Signal B is just Signal A quoted in news"?
- Current schema: Basic hash matching only
- Problem: Won't catch derivative content

❌ **Pattern Membership History**
- When a signal is removed from a pattern, where's the history?
- Current schema: No removed_reason field
- Problem: Can't audit pattern changes

❌ **Cross-Silo Reference Integrity**
- What prevents Q1 from referencing a Q3 signal_id directly?
- Current schema: No foreign key constraints between silos
- Problem: Silo independence could be violated

#### SOLUTIONS:

```sql
-- 1. SIGNAL SUPERSESSION CHAIN TABLE
CREATE TABLE signal_supersession_chain (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    signal_id UUID NOT NULL REFERENCES signals(id),
    supersedes_signal_id UUID NOT NULL REFERENCES signals(id),
    reason TEXT NOT NULL,
    superseded_at TIMESTAMP DEFAULT NOW(),
    superseded_by_user TEXT,
    
    -- Prevent cycles
    CHECK (signal_id != supersedes_signal_id)
);

-- Recursive query to get full chain
CREATE VIEW signal_lineage AS
WITH RECURSIVE lineage AS (
    -- Base case: current signals
    SELECT id, id as root_id, 0 as depth
    FROM signals
    WHERE superseded_by IS NULL
    
    UNION ALL
    
    -- Recursive case: follow chain
    SELECT s.id, l.root_id, l.depth + 1
    FROM signals s
    JOIN lineage l ON s.superseded_by = l.id
)
SELECT * FROM lineage;

-- 2. TEMPORAL VERSIONING (AS-OF QUERIES)
CREATE TABLE entity_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type TEXT NOT NULL,  -- 'signal', 'pattern', 'classification'
    entity_id UUID NOT NULL,
    version_number INTEGER NOT NULL,
    state_snapshot JSONB NOT NULL,
    valid_from TIMESTAMP NOT NULL DEFAULT NOW(),
    valid_to TIMESTAMP,  -- NULL = current version
    
    UNIQUE(entity_type, entity_id, version_number)
);

-- Query as-of specific date
CREATE FUNCTION get_entity_as_of(
    p_entity_type TEXT,
    p_entity_id UUID,
    p_as_of_date TIMESTAMP
) RETURNS JSONB AS $$
    SELECT state_snapshot
    FROM entity_versions
    WHERE entity_type = p_entity_type
      AND entity_id = p_entity_id
      AND valid_from <= p_as_of_date
      AND (valid_to IS NULL OR valid_to > p_as_of_date)
    ORDER BY valid_from DESC
    LIMIT 1;
$$ LANGUAGE SQL;

-- 3. CITATION CHAIN DETECTION
CREATE TABLE signal_citations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    citing_signal_id UUID NOT NULL REFERENCES signals(id),
    cited_signal_id UUID NOT NULL REFERENCES signals(id),
    citation_type TEXT CHECK (citation_type IN (
        'direct_quote', 'paraphrase', 'reference', 'derivative'
    )),
    confidence FLOAT,
    detected_at TIMESTAMP DEFAULT NOW(),
    detection_method TEXT,
    
    UNIQUE(citing_signal_id, cited_signal_id)
);

-- Citation graph analysis
CREATE VIEW citation_graph AS
WITH RECURSIVE citation_chain AS (
    -- Original sources (not citing anyone)
    SELECT id, id as root_id, 0 as hops
    FROM signals s
    WHERE NOT EXISTS (
        SELECT 1 FROM signal_citations sc 
        WHERE sc.citing_signal_id = s.id
    )
    
    UNION ALL
    
    -- Follow citations
    SELECT sc.citing_signal_id, cc.root_id, cc.hops + 1
    FROM signal_citations sc
    JOIN citation_chain cc ON sc.cited_signal_id = cc.id
)
SELECT * FROM citation_chain;

-- 4. PATTERN MEMBERSHIP WITH FULL HISTORY
ALTER TABLE pattern_membership ADD COLUMN removed_at TIMESTAMP;
ALTER TABLE pattern_membership ADD COLUMN removed_reason TEXT;
ALTER TABLE pattern_membership ADD COLUMN removed_by TEXT;

CREATE TABLE pattern_membership_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pattern_id UUID NOT NULL,
    signal_id UUID NOT NULL,
    action TEXT CHECK (action IN ('added', 'removed')),
    reason TEXT NOT NULL,
    performed_by TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW(),
    metadata JSONB
);

-- 5. SILO BOUNDARY ENFORCEMENT (DATABASE LEVEL)
-- Use schemas to enforce separation
CREATE SCHEMA silo_q1;
CREATE SCHEMA silo_q2;
CREATE SCHEMA silo_q3;
CREATE SCHEMA silo_q4;
CREATE SCHEMA silo_q5;
CREATE SCHEMA silo_q6;

-- Each silo has its own tables
CREATE TABLE silo_q3.classifications (
    id UUID PRIMARY KEY,
    signal_id UUID NOT NULL,  -- References public.signals, but no FK
    -- Q3-specific fields
);

-- Create database roles with schema-level permissions
CREATE ROLE q3_classifier;
GRANT USAGE ON SCHEMA silo_q3 TO q3_classifier;
GRANT SELECT, INSERT ON silo_q3.classifications TO q3_classifier;
REVOKE ALL ON silo_q1.classifications FROM q3_classifier;  -- Can't see Q1

-- Application uses different DB connections per silo
```

---

### 2. SILO INDEPENDENCE STRESS TEST

#### Devil's Advocate:
**"How do you ACTUALLY enforce silo independence? What prevents bugs?"**

❌ **Shared Code Problem**
- If Q1 and Q3 both use `extract_behaviours()`, isn't that cross-contamination?
- Current plan: Separate classifiers
- Problem: Shared utilities create hidden dependencies

❌ **Data Leakage Through Logs**
- If Q3 classifier logs signal content, can Q1 see it?
- Current plan: Separate audit logs
- Problem: Centralized logging is convenient but violates independence

❌ **Runtime Enforcement**
- How do you prevent a developer from writing `q1_result = q3_classifier.classify()`?
- Current plan: Trust developers
- Problem: Human error inevitable

❌ **Testing Contamination**
- If test suite uses same fixtures for all silos, isn't that cross-contamination?
- Current plan: TBD
- Problem: Tests could create hidden dependencies

#### SOLUTIONS:

```python
# 1. SILO-SPECIFIC BASE CLASSES (NO SHARING)
# File: backend/silos/base.py

from abc import ABC, abstractmethod
from typing import Protocol
import inspect

class SiloProtocol(Protocol):
    """Protocol defining silo interface - no implementation"""
    silo_code: str
    
    def classify(self, signal_content: str) -> Optional['Classification']:
        ...

class SiloEnforcer:
    """Runtime enforcement of silo independence"""
    
    @staticmethod
    def enforce_no_cross_silo_calls():
        """Decorator to prevent cross-silo contamination"""
        def decorator(method):
            def wrapper(self, *args, **kwargs):
                # Get call stack
                stack = inspect.stack()
                
                # Check if any caller is from different silo
                current_silo = self.silo_code
                for frame in stack[1:]:
                    frame_silo = SiloEnforcer._get_frame_silo(frame)
                    if frame_silo and frame_silo != current_silo:
                        raise SiloBoundaryViolation(
                            f"Silo {frame_silo} attempted to call {current_silo}.{method.__name__}"
                        )
                
                return method(self, *args, **kwargs)
            return wrapper
        return decorator
    
    @staticmethod
    def _get_frame_silo(frame) -> Optional[str]:
        """Extract silo code from frame"""
        # Check if frame is in silo module
        module = frame.frame.f_globals.get('__name__', '')
        if 'silos.q' in module:
            return module.split('.')[-1].upper()  # 'q3' -> 'Q3'
        return None

class SiloBoundaryViolation(Exception):
    """Raised when silo independence is violated"""
    pass

# 2. SEPARATE IMPLEMENTATIONS (NO SHARED CODE)
# File: backend/silos/q1_research/behaviour_extractor.py

class Q1BehaviourExtractor:
    """Q1-specific behaviour extraction - no shared code"""
    
    def extract(self, content: str) -> List[str]:
        # Q1-specific logic (academic papers)
        # MUST NOT import from q3 or any other silo
        pass

# File: backend/silos/q3_survivor/behaviour_extractor.py

class Q3BehaviourExtractor:
    """Q3-specific behaviour extraction - completely independent"""
    
    def extract(self, content: str) -> List[str]:
        # Q3-specific logic (survivor narratives)
        # Different implementation than Q1
        # Even if logic is similar, code is separate
        pass

# 3. SILO-SPECIFIC LOGGING
# File: backend/silos/q3_survivor/logger.py

import logging

class Q3Logger:
    """Q3-specific logger - isolated from other silos"""
    
    def __init__(self):
        self.logger = logging.getLogger('silo.q3')
        # Log to silo-specific file
        handler = logging.FileHandler('logs/silo_q3.log')
        self.logger.addHandler(handler)
        
    def log_classification(self, signal_id: str, result: dict):
        # Q3 logs never mixed with Q1 logs
        self.logger.info(f"Q3 classified {signal_id}: {result}")

# 4. SEPARATE DATABASE CONNECTIONS PER SILO
# File: backend/database/silo_connections.py

from typing import Dict
import psycopg2

class SiloConnectionManager:
    """Manages separate DB connections per silo"""
    
    def __init__(self, db_config: dict):
        self._connections: Dict[str, psycopg2.connection] = {}
        
        # Create role-based connections
        for silo in ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']:
            self._connections[silo] = psycopg2.connect(
                **db_config,
                user=f'{silo.lower()}_classifier',  # Different DB user per silo
                options=f'-c search_path=silo_{silo.lower()}'
            )
    
    def get_connection(self, silo_code: str) -> psycopg2.connection:
        """Get silo-specific connection"""
        if silo_code not in self._connections:
            raise ValueError(f"Invalid silo: {silo_code}")
        return self._connections[silo_code]

# 5. TEST ISOLATION
# File: backend/tests/silos/test_q3_isolation.py

import pytest

def test_q3_cannot_import_q1():
    """Ensure Q3 cannot access Q1 code"""
    from silos.q3_survivor import classifier
    
    # Q3 module should not have Q1 in its dependencies
    import sys
    q3_module = sys.modules['silos.q3_survivor.classifier']
    
    # Check imports
    for name, obj in vars(q3_module).items():
        if hasattr(obj, '__module__'):
            assert 'q1_research' not in obj.__module__, \
                f"Q3 imports from Q1: {name} from {obj.__module__}"

def test_q3_database_isolation():
    """Ensure Q3 cannot access Q1 data"""
    from database.silo_connections import SiloConnectionManager
    
    manager = SiloConnectionManager(db_config)
    q3_conn = manager.get_connection('Q3')
    
    # Attempt to read Q1 schema (should fail)
    with pytest.raises(psycopg2.ProgrammingError):
        cursor = q3_conn.cursor()
        cursor.execute("SELECT * FROM silo_q1.classifications LIMIT 1")
```

---

### 3. FUSION ENGINE STRESS TEST

#### Devil's Advocate:
**"How exactly does contradiction preservation work? Show me the algorithm."**

❌ **Contradiction Detection Algorithm Missing**
- Current plan: "Preserve contradictions"
- Problem: No concrete algorithm specified

❌ **False Convergence Prevention**
- How do you prevent citation chains from looking like independent agreement?
- Current plan: Deduplication
- Problem: Not sufficient for sophisticated derivatives

❌ **Temporal Drift Problem**
- Q1 data from 2020, Q3 data from 2024 - how do you handle this?
- Current plan: Not specified
- Problem: Outdated research vs. current experiences

❌ **Maturity Promotion Algorithm**
- What are the EXACT criteria for Emerging → Provisional → Validated?
- Current plan: "3+ silos"
- Problem: Too simplistic, doesn't account for quality

#### SOLUTIONS:

```python
# File: backend/fusion/contradiction_detector.py

from dataclasses import dataclass
from typing import List, Set, Dict
from enum import Enum

class ContradictionType(Enum):
    DIRECT_CONFLICT = "direct_conflict"  # Q1 says X, Q3 says NOT X
    CONFIDENCE_VARIANCE = "confidence_variance"  # HIGH vs LOW on same signal
    DOMAIN_DISAGREEMENT = "domain_disagreement"  # Q1 sees harm, Q4 doesn't
    TEMPORAL_MISMATCH = "temporal_mismatch"  # Old Q1, new Q3

@dataclass
class Contradiction:
    """Represents a detected contradiction"""
    contradiction_type: ContradictionType
    silo_a: str
    silo_b: str
    signal_id: str
    description: str
    severity: str  # LOW, MEDIUM, HIGH
    metadata: Dict

class ContradictionDetector:
    """
    Detects contradictions between silo classifications
    
    Implements: Module 3 F5 - Contradiction Handling
    """
    
    def detect_contradictions(
        self, 
        signal_id: str,
        classifications: Dict[str, 'SiloClassification']
    ) -> List[Contradiction]:
        """
        Detect all contradictions for a signal across silos
        """
        contradictions = []
        
        # 1. Direct confidence conflicts
        contradictions.extend(
            self._detect_confidence_variance(signal_id, classifications)
        )
        
        # 2. Domain classification conflicts
        contradictions.extend(
            self._detect_domain_conflicts(signal_id, classifications)
        )
        
        # 3. Temporal mismatches
        contradictions.extend(
            self._detect_temporal_drift(signal_id, classifications)
        )
        
        # 4. Behaviour extraction conflicts
        contradictions.extend(
            self._detect_behaviour_conflicts(signal_id, classifications)
        )
        
        return contradictions
    
    def _detect_confidence_variance(
        self, 
        signal_id: str,
        classifications: Dict[str, 'SiloClassification']
    ) -> List[Contradiction]:
        """
        Detect when silos have wildly different confidence levels
        """
        contradictions = []
        confidence_map = {'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
        
        silos_with_confidence = [
            (silo, conf_map := confidence_map[cls.confidence_band])
            for silo, cls in classifications.items()
            if cls.confidence_band
        ]
        
        # Check for variance > 1 level
        for i, (silo_a, conf_a) in enumerate(silos_with_confidence):
            for silo_b, conf_b in silos_with_confidence[i+1:]:
                if abs(conf_a - conf_b) > 1:  # HIGH vs LOW
                    contradictions.append(Contradiction(
                        contradiction_type=ContradictionType.CONFIDENCE_VARIANCE,
                        silo_a=silo_a,
                        silo_b=silo_b,
                        signal_id=signal_id,
                        description=f"{silo_a} has {['LOW','MEDIUM','HIGH'][conf_a-1]} confidence, {silo_b} has {['LOW','MEDIUM','HIGH'][conf_b-1]}",
                        severity="MEDIUM",
                        metadata={
                            'confidence_a': conf_a,
                            'confidence_b': conf_b,
                            'variance': abs(conf_a - conf_b)
                        }
                    ))
        
        return contradictions
    
    def _detect_temporal_drift(
        self,
        signal_id: str,
        classifications: Dict[str, 'SiloClassification']
    ) -> List[Contradiction]:
        """
        Detect when classifications use evidence of different ages
        
        Problem: Q1 (research) lags 3-10 years behind Q3 (survivor reports)
        """
        from datetime import datetime, timedelta
        
        contradictions = []
        
        # Get classification ages
        silo_ages = {
            silo: (datetime.now() - cls.classified_at).days
            for silo, cls in classifications.items()
        }
        
        # Q1 is expected to be old, Q3 should be recent
        if 'Q1' in silo_ages and 'Q3' in silo_ages:
            q1_age = silo_ages['Q1']
            q3_age = silo_ages['Q3']
            
            # If Q1 is >2 years old and Q3 is recent, flag it
            if q1_age > 730 and q3_age < 90:  # 2 years vs 3 months
                contradictions.append(Contradiction(
                    contradiction_type=ContradictionType.TEMPORAL_MISMATCH,
                    silo_a='Q1',
                    silo_b='Q3',
                    signal_id=signal_id,
                    description=f"Q1 evidence is {q1_age} days old, Q3 is {q3_age} days old",
                    severity="LOW",  # Expected, not necessarily bad
                    metadata={
                        'q1_age_days': q1_age,
                        'q3_age_days': q3_age,
                        'expected_lag': True
                    }
                ))
        
        return contradictions

# File: backend/fusion/maturity_engine.py

from dataclasses import dataclass
from typing import Set, Dict, Optional
from datetime import datetime, timedelta

@dataclass
class MaturityCriteria:
    """Criteria for pattern maturity promotion"""
    silo_count: int
    confidence_requirement: str  # 'majority_high', 'all_medium', etc.
    temporal_stability_days: int
    min_signal_count: int
    no_major_contradictions: bool
    cross_context_appearance: bool  # Different populations/settings

class MaturityEngine:
    """
    Manages pattern maturity lifecycle
    
    Implements: Module 3 F4 - Pattern Maturity Lifecycle
    """
    
    # Promotion criteria (Module 3 F4.1 - F4.3)
    EMERGING_TO_PROVISIONAL = MaturityCriteria(
        silo_count=2,
        confidence_requirement='any_medium_or_high',
        temporal_stability_days=0,  # No stability needed
        min_signal_count=2,
        no_major_contradictions=False,
        cross_context_appearance=False
    )
    
    PROVISIONAL_TO_VALIDATED = MaturityCriteria(
        silo_count=3,
        confidence_requirement='majority_high_or_medium',
        temporal_stability_days=30,  # Must be stable for 30 days
        min_signal_count=5,
        no_major_contradictions=True,
        cross_context_appearance=False
    )
    
    VALIDATED_TO_SETTLED = MaturityCriteria(
        silo_count=3,
        confidence_requirement='majority_high',
        temporal_stability_days=180,  # 6 months stability
        min_signal_count=10,
        no_major_contradictions=True,
        cross_context_appearance=True
    )
    
    def evaluate_promotion(
        self,
        pattern_id: str,
        current_maturity: str,
        classifications: Dict[str, Set['SiloClassification']],
        contradictions: List['Contradiction'],
        pattern_created_at: datetime,
        signal_contexts: List[str]  # Different contexts where pattern appears
    ) -> Optional[str]:
        """
        Evaluate if pattern can be promoted to next maturity level
        
        Returns: New maturity level or None if no promotion
        """
        if current_maturity == 'EMERGING':
            criteria = self.EMERGING_TO_PROVISIONAL
            next_maturity = 'PROVISIONAL'
        elif current_maturity == 'PROVISIONAL':
            criteria = self.PROVISIONAL_TO_VALIDATED
            next_maturity = 'VALIDATED'
        elif current_maturity == 'VALIDATED':
            criteria = self.VALIDATED_TO_SETTLED
            next_maturity = 'SETTLED'
        else:
            return None  # Already SETTLED
        
        # Check criteria
        if not self._meets_criteria(
            criteria, 
            classifications, 
            contradictions, 
            pattern_created_at,
            signal_contexts
        ):
            return None
        
        return next_maturity
    
    def _meets_criteria(
        self,
        criteria: MaturityCriteria,
        classifications: Dict[str, Set['SiloClassification']],
        contradictions: List['Contradiction'],
        pattern_created_at: datetime,
        signal_contexts: List[str]
    ) -> bool:
        """Check if all criteria are met"""
        
        # 1. Silo count
        contributing_silos = len(classifications)
        if contributing_silos < criteria.silo_count:
            return False
        
        # 2. Confidence requirement
        if not self._meets_confidence_requirement(
            criteria.confidence_requirement,
            classifications
        ):
            return False
        
        # 3. Temporal stability
        age_days = (datetime.now() - pattern_created_at).days
        if age_days < criteria.temporal_stability_days:
            return False
        
        # 4. Signal count
        total_signals = sum(len(sigs) for sigs in classifications.values())
        if total_signals < criteria.min_signal_count:
            return False
        
        # 5. Contradictions
        if criteria.no_major_contradictions:
            major_contradictions = [
                c for c in contradictions 
                if c.severity == 'HIGH'
            ]
            if major_contradictions:
                return False
        
        # 6. Cross-context appearance
        if criteria.cross_context_appearance:
            unique_contexts = len(set(signal_contexts))
            if unique_contexts < 2:
                return False
        
        return True
    
    def _meets_confidence_requirement(
        self,
        requirement: str,
        classifications: Dict[str, Set['SiloClassification']]
    ) -> bool:
        """Check if confidence distribution meets requirement"""
        
        confidence_counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        total_count = 0
        
        for silo_classifications in classifications.values():
            for cls in silo_classifications:
                confidence_counts[cls.confidence_band] += 1
                total_count += 1
        
        if requirement == 'any_medium_or_high':
            return (confidence_counts['HIGH'] + confidence_counts['MEDIUM']) > 0
        
        elif requirement == 'majority_high_or_medium':
            return (confidence_counts['HIGH'] + confidence_counts['MEDIUM']) > (total_count / 2)
        
        elif requirement == 'majority_high':
            return confidence_counts['HIGH'] > (total_count / 2)
        
        else:
            raise ValueError(f"Unknown confidence requirement: {requirement}")

# File: backend/fusion/convergence_analyzer.py

class ConvergenceAnalyzer:
    """
    Analyzes cross-silo convergence with false convergence prevention
    
    Implements: Module 3 F9 - Multi-Silo Convergence Logic
    """
    
    def __init__(self, citation_detector: 'CitationChainDetector'):
        self.citation_detector = citation_detector
    
    def analyze_convergence(
        self,
        signal_ids: List[str],
        classifications: Dict[str, Dict[str, 'SiloClassification']]
    ) -> 'ConvergenceResult':
        """
        Analyze if convergence is genuine or false (citation chain)
        """
        # 1. Check for citation chains
        citation_graph = self.citation_detector.build_graph(signal_ids)
        
        # 2. Identify independent vs. derived signals
        independent_signals = [
            sig_id for sig_id in signal_ids
            if citation_graph.is_independent(sig_id)
        ]
        
        # 3. Calculate convergence on independent signals only
        if len(independent_signals) < 2:
            return ConvergenceResult(
                is_genuine=False,
                reason="Insufficient independent signals",
                independent_count=len(independent_signals)
            )
        
        # 4. Check silo agreement on independent signals
        agreeing_silos = self._count_agreeing_silos(
            independent_signals,
            classifications
        )
        
        if agreeing_silos >= 3:
            return ConvergenceResult(
                is_genuine=True,
                agreeing_silos=agreeing_silos,
                independent_signal_count=len(independent_signals)
            )
        else:
            return ConvergenceResult(
                is_genuine=False,
                reason=f"Only {agreeing_silos} silos agree on independent signals",
                agreeing_silos=agreeing_silos
            )
```

This is getting long. Let me continue in a separate file covering the remaining stress tests...
