# SAFE ARCHITECTURE: Current vs. Constitutional

## CURRENT STATE (Fragmented)

```
┌─────────────────────────────────────────────────────────────────┐
│  FRONTEND (Port 3001)                                           │
│  ├─ Dashboard.jsx                                               │
│  ├─ SignalAnalyzer.jsx                                          │
│  ├─ PatternExplorer.jsx                                         │
│  └─ TTPAnalysis.jsx                                             │
└──────────────────┬──────────────────────────────────────────────┘
                   │
                   │ HTTP (disconnected from main backend)
                   ↓
┌─────────────────────────────────────────────────────────────────┐
│  MVP BACKEND (Port 8004)                                        │
│  └─ FastAPI + JSON Files                                        │
│     ├─ signals/q1_research.json        (empty)                  │
│     ├─ signals/q2_perception.json      (empty)                  │
│     ├─ signals/q3_survivor.json        (empty)                  │
│     ├─ signals/q4_practitioner.json    (empty)                  │
│     ├─ signals/q5_system.json          (empty)                  │
│     ├─ signals/q6_prevention.json      (empty)                  │
│     ├─ fusion/pattern_objects.json     (empty)                  │
│     └─ taxonomy/ttp_registry.py        (31 TTPs)                │
└─────────────────────────────────────────────────────────────────┘

      ❌ NO PERSISTENCE
      ❌ NO AUDIT TRAILS  
      ❌ NO SILO LOGIC
      ❌ NO FUSION ENGINE
      ❌ NO CONSTITUTIONAL ENFORCEMENT

┌─────────────────────────────────────────────────────────────────┐
│  DISCONNECTED BACKEND (backend/)                                │
│  └─ safe_intelligence.db (148KB)                                │
│     ├─ evidence                  ← Signal storage               │
│     ├─ behaviours                ← Extracted behaviors          │
│     ├─ processing_events         ← Audit trail                  │
│     ├─ quarantine_log            ← Adversarial detection        │
│     ├─ users                     ← Auth/roles                   │
│     └─ intelligence_assessment   ← Analysis results             │
└─────────────────────────────────────────────────────────────────┘

      ✅ PROPER SCHEMA
      ✅ AUDIT TRAILS
      ❌ NOT CONNECTED TO FRONTEND
      ❌ NO SILO SEPARATION
      ❌ NO CONSTITUTIONAL LAYER

┌─────────────────────────────────────────────────────────────────┐
│  ISOLATED TTP AUTOMATION (Phase1/)                              │
│  └─ Automated TTP Discovery System                              │
│     ├─ behavior_clusterer.py     ✅                             │
│     ├─ ttp_generator.py          ✅                             │
│     ├─ constitutional_validator.py ✅                           │
│     ├─ taxonomy_manager.py       ✅                             │
│     └─ approval_engine.py        ✅                             │
└─────────────────────────────────────────────────────────────────┘

      ✅ WORKING SYSTEM
      ❌ NOT INTEGRATED WITH PIPELINE
      ❌ OUTPUTS JSON, NOT DB
```

---

## CONSTITUTIONAL REQUIREMENT (Module 14)

```
┌──────────────────────────────────────────────────────────────────┐
│  GOVERNANCE & AUDIT LAYER (Always On)                           │
│  ├─ Constitutional Enforcement (Module 12)                       │
│  ├─ Review Council Workflows (Module 8)                          │
│  ├─ Immutable Audit Log (Module 1, Article 22)                  │
│  └─ Adversarial Detection (Module 2, Article S8)                 │
└──────────────────┬──────────────────┬────────────────────────────┘
                   │                  │
                   ↓                  ↓
      ┌────────────────────┐ ┌───────────────────────┐
      │  OUTPUT ENGINE     │ │  FRONTEND (Multi-Role) │
      │  (Module 11)       │ │  ├─ Survivor View      │
      │  ├─ Survivor Layer │ │  ├─ Practitioner View  │
      │  ├─ Practitioner   │ │  ├─ Researcher View    │
      │  ├─ Research Layer │ │  └─ Public View        │
      │  └─ Public Layer   │ └───────────────────────┘
      └────────┬───────────┘
               │
               ↓
      ┌────────────────────────────────────────────────────────┐
      │  RISK GEOMETRY ENGINE (Module 6)                       │
      │  ├─ Configuration Analysis (non-predictive)            │
      │  ├─ Lethality Markers                                  │
      │  ├─ Escalation Sequences                               │
      │  └─ Multi-Pattern Geometry                             │
      └────────┬─────────────────────────────────────────────────┘
               │
               ↓
      ┌────────────────────────────────────────────────────────┐
      │  FUSION ENGINE (Module 3)                              │
      │  ├─ Cross-Silo Reconciliation                          │
      │  ├─ Contradiction Preservation (no averaging)          │
      │  ├─ Pattern Maturity (Emerging→Validated→Settled)      │
      │  ├─ Gap Detection                                      │
      │  └─ Confidence Variance Tracking                       │
      └────────┬─────────────────────────────────────────────────┘
               │
               ↓
      ┌────────────────────────────────────────────────────────┐
      │  PATTERN ENGINE (Module 5)                             │
      │  ├─ Behaviour Unit Extraction                          │
      │  ├─ TTP Mapping (automated)                            │
      │  ├─ Pattern Construction                               │
      │  ├─ Pattern Versioning (splits, merges)                │
      │  └─ Anti-Harm-Hierarchy Validation                     │
      └────────┬─────────────────────────────────────────────────┘
               │
               ↓
      ┌────────────────────────────────────────────────────────┐
      │  SILO ENGINES (Module 2) - Independent & Parallel      │
      ├────────────┬─────────────┬─────────────┬───────────────┤
      │ Q1         │ Q2          │ Q3          │ Q4            │
      │ Research   │ Perception  │ Survivor    │ Perpetrator   │
      │            │             │ Experience  │ Tactics       │
      ├────────────┼─────────────┼─────────────┼───────────────┤
      │ Q5         │ Q6          │             │               │
      │ System     │ Prevention  │             │               │
      │ Enablement │ Mitigation  │             │               │
      └────────────┴─────────────┴─────────────┴───────────────┘
               │          │          │          │
               ↓──────────┴──────────┴──────────┴────────────────┐
      ┌────────────────────────────────────────────────────────┐ │
      │  SIGNAL GOVERNANCE ENGINE (Module 4)                   │ │
      │  ├─ Signal Ingestion & Validation                      │ │
      │  ├─ Immutable Provenance Chain                         │ │
      │  ├─ Deduplication Logic                                │ │
      │  ├─ Signal Lifecycle (Operational/Sandbox/Rejected)    │ │
      │  ├─ Version Control & Updates                          │ │
      │  └─ Cross-Silo Reference Management                    │ │
      └────────────────────────┬───────────────────────────────┘ │
                               │                                  │
                               ↓──────────────────────────────────┘
      ┌────────────────────────────────────────────────────────┐
      │  DATABASE LAYER (Unified Schema)                       │
      │  ├─ signals              (original content, once)      │
      │  ├─ signal_provenance    (immutable chain)             │
      │  ├─ silo_classifications (Q1-Q6, no duplication)       │
      │  ├─ behaviour_units      (extracted from signals)      │
      │  ├─ ttps                 (canonical taxonomy)          │
      │  ├─ patterns             (versioned, with lineage)     │
      │  ├─ pattern_membership   (signal→pattern links)        │
      │  ├─ fusion_state         (maturity, contradictions)    │
      │  ├─ risk_configurations  (geometry outputs)            │
      │  ├─ audit_log            (immutable, all actions)      │
      │  ├─ users                (roles, authentication)       │
      │  └─ governance_events    (review council actions)      │
      └────────────────────────────────────────────────────────┘
```

---

## KEY ARCHITECTURAL DIFFERENCES

### Data Flow: Current vs. Constitutional

**Current (MVP):**
```
Raw Input → JSON Files → Frontend Display
           ↓
          (no processing, no validation, no fusion)
```

**Constitutional Required:**
```
Raw Input 
  ↓
Signal Governance (Module 4)
  ├─ Validation
  ├─ Deduplication
  ├─ Provenance Chain
  └─ Multi-Silo Routing
  ↓
Silo Engines (Q1-Q6, parallel processing)
  ├─ Domain Classification
  ├─ Confidence Assignment
  ├─ Bias Detection
  └─ Behaviour Extraction
  ↓
Pattern Engine (Module 5)
  ├─ Behaviour → TTP Mapping
  ├─ Pattern Construction
  ├─ Versioning
  └─ Constitutional Validation
  ↓
Fusion Engine (Module 3)
  ├─ Cross-Silo Reconciliation
  ├─ Maturity Assignment
  ├─ Contradiction Preservation
  └─ Gap Detection
  ↓
Risk Geometry (Module 6)
  ├─ Configuration Analysis
  ├─ Lethality Markers
  └─ Non-Predictive Risk
  ↓
Output Engine (Module 11)
  ├─ Audience Classification
  ├─ Safety Filtering
  └─ Dual-Use Redaction
  ↓
Outputs (Differentiated by Role)
  ├─ Survivor View (minimal detail, max safety)
  ├─ Practitioner View (full detail, risk geometry)
  ├─ Research View (patterns, no raw signals)
  └─ Public View (educational, no operational detail)
```

---

## BOUNDARY ENFORCEMENT

### Constitutional Requirement (Module 10):

**Strict Directional Flow (No Backflow):**
```
Module 4 (Signals) → Module 2 (Silos) → Module 5 (Patterns) 
  → Module 3 (Fusion) → Module 6 (Risk) → Module 11 (Output)

❌ Output cannot modify Fusion
❌ Fusion cannot modify Silo classifications
❌ Silos cannot modify Signals
❌ Risk cannot modify Patterns
```

**Silo Independence (Module 1, Article 1):**
```
Q1 ╱│╲ Q2        ← No cross-silo communication
   │              ← Only via Fusion Engine
Q3 ╲│╱ Q4        ← Contradictions preserved
   │              ← No silo can override another
Q5 ╱│╲ Q6
```

---

## DATABASE SCHEMA COMPARISON

### Current (backend/safe_intelligence.db):
```sql
evidence (id, source_url, raw_text, hash_original)
  ├─ processing_events (logs)
  └─ behaviours (extracted)

users (id, username, role)
quarantine_log (id, reason, timestamp)
intelligence_assessment (id, evidence_id, assessment)
```

**Missing:**
- Silo separation
- Signal versioning
- Pattern objects
- Fusion state
- Constitutional audit
- Cross-silo references

### Required (Constitutional Schema):
```sql
-- SIGNAL LAYER (Module 4)
signals (
  id, original_content, hash, ingested_at, 
  status, cluster_id, superseded_by
)
signal_provenance (
  id, signal_id, source_channel, trust_chain, 
  metadata, timestamp, version
)
signal_updates (
  id, signal_id, update_type, reason, 
  new_version_id, timestamp
)

-- SILO LAYER (Module 2)
silo_classifications (
  id, signal_id, silo_code, domain_classification,
  confidence_band, bias_notes, adversarial_notes,
  status, timestamp, version
)

-- PATTERN LAYER (Module 5)
behaviour_units (
  id, signal_id, silo_code, behaviour_text,
  ttp_id, extraction_method, confidence
)
ttps (
  id, ttp_code, name, description, harm_category,
  mechanism, medium, stage, created_at, version
)
patterns (
  id, pattern_code, name, pattern_type, granularity,
  state, maturity, created_at, version
)
pattern_membership (
  id, pattern_id, signal_id, role, 
  added_at, removed_at
)
pattern_lineage (
  id, pattern_id, event_type, 
  related_pattern_ids, rationale, timestamp
)

-- FUSION LAYER (Module 3)
fusion_state (
  id, pattern_id, maturity_stage, 
  contributing_silos, contradictions, gaps,
  updated_at
)
silo_convergence (
  id, pattern_id, q1_conf, q2_conf, q3_conf,
  q4_conf, q5_conf, q6_conf, variance_notes
)

-- RISK GEOMETRY (Module 6)
risk_configurations (
  id, pattern_id, configuration_type,
  lethality_markers, escalation_flags,
  system_exploitation, computed_at
)

-- GOVERNANCE (Modules 7-8)
governance_events (
  id, event_type, entity_id, entity_type,
  reviewer_id, decision, rationale, timestamp
)
adversarial_sandbox (
  id, signal_id, reason, flagged_by,
  reviewed, decision, timestamp
)

-- AUDIT (Module 1, Article 22)
audit_log (
  id, action_type, entity_type, entity_id,
  user_id, before_state, after_state,
  constitutional_article, timestamp
)

-- USERS & ROLES (Module 11)
users (
  id, username, role, organization,
  clearance_level, created_at
)
```

---

## MIGRATION PATH

### Option A: Extend backend/safe_intelligence.db

**Step 1: Schema Migration**
```sql
-- Add silo tables
CREATE TABLE silo_classifications ...
CREATE TABLE silo_convergence ...

-- Add pattern tables
CREATE TABLE patterns ...
CREATE TABLE pattern_membership ...
CREATE TABLE pattern_lineage ...

-- Add fusion tables
CREATE TABLE fusion_state ...

-- Add governance tables
CREATE TABLE governance_events ...
CREATE TABLE audit_log ...

-- Migrate existing data
INSERT INTO signals 
  SELECT id, raw_text, ... FROM evidence;

INSERT INTO behaviour_units
  SELECT id, evidence_id, ... FROM behaviours;
```

**Step 2: Build Silo Engines**
- Create classifiers/q1_research.py
- Create classifiers/q3_survivor.py
- Create classifiers/q4_practitioner.py
- (etc for Q2, Q5, Q6)

**Step 3: Build Fusion Engine**
- Create fusion/reconciler.py
- Create fusion/maturity_manager.py
- Create fusion/contradiction_handler.py

**Step 4: Connect to Frontend**
- Update API routes to query new schema
- Build role-based output filtering
- Implement constitutional runtime checks

---

## CRITICAL SUCCESS FACTORS

### Technical:
✅ Unified database schema  
✅ Silo independence enforcement  
✅ Immutable audit trails  
✅ Pattern versioning  
✅ Constitutional runtime validation  

### Organizational:
✅ Clear architectural decisions  
✅ Realistic timeline (3-4 months minimum)  
✅ Commitment to constitutional compliance  
✅ Testing with real data (strangulation research)  
✅ Phased rollout strategy  

### Safety:
✅ Output differentiation by role  
✅ Dual-use content blocking  
✅ Survivor safety prioritization  
✅ Adversarial detection  
✅ No individual prediction  

---

## RECOMMENDATION

**Start here:**
1. Extend backend/safe_intelligence.db schema (1 week)
2. Build Q3 silo engine (survivor signals) (1 week)
3. Test with 10 strangulation research signals (3 days)
4. Build basic fusion for Q3-only (1 week)
5. Connect to frontend for review (3 days)

**Then expand:**
6. Add Q4 (perpetrator) and Q5 (system) silos
7. Build full fusion engine
8. Integrate TTP automation
9. Add output safety layer
10. Implement governance workflows

**Timeline:** 12-16 weeks to functionally complete system

---

**Status**: Architecture defined  
**Next Decision**: Choose consolidation path  
**Critical Path**: Database schema → Silo engines → Fusion → Safety
