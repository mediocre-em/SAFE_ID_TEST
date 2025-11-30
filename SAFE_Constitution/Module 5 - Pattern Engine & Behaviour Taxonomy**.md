
**Purpose**: This module defines how signals and behaviors become structured patterns, how patterns are taxonomized, and how the TTP (Tactics, Techniques, Procedures) classification system works.

**Core Principle**: Patterns are structured intelligence. They turn atomic signals into actionable knowledge while avoiding harm hierarchies and maintaining constitutional constraints.

---

## **PT0 — What the Pattern Engine Does**

### **PT0.1 Pattern Engine Responsibilities:**

- Converts behavior units into canonical TTPs
- Constructs patterns from signals and TTP clusters
- Maintains the SAFE behavior taxonomy
- Manages pattern lifecycle (creation, update, split, merge, retirement)
- Enforces non-hierarchy and ethics constraints
- Ensures patterns are stable, versioned, and traceable
- Provides pattern metadata to Fusion for maturity assignment
- Provides pattern inputs to Risk Geometry

### **PT0.2 Pattern Engine Does NOT:**

- Calculate risk (that's Module 6)
- Infer perpetrator intent (constitutional prohibition)
- Rank harm severity (constitutional prohibition)
- Assign moral weight (constitutional prohibition)
- Override domain classifications (that's silos)
- Predict individual behavior (constitutional prohibition)
- Generate outputs directly (that's Module 7)

---

## **PT1 — Definition of a Pattern**

### **PT1.1 Formal Definition**

A **pattern** is:

> A structured grouping of signals that together represent:
> 
> - A recurring behavioral configuration
> - A recognizable abuse tactic or set of tactics
> - A stable relationship between behaviors, systems, and impacts
> - A documentable harm structure

Patterns are:

- **Cross-signal** — require ≥2 non-duplicate signals
- **Cross-silo** — ideally 3+ domains (for full validation)
- **Time-aware** — encode temporal structure
- **Mechanism-based** — organized by how harm works, not how bad it is
- **Evidence-grounded** — traceable to source signals

### **PT1.2 Pattern vs Signal vs TTP**

|Element|Definition|Example|
|---|---|---|
|**Signal**|One atomic piece of evidence|"He changed the bank passwords"|
|**Behavior Unit**|Normalized description of what happened|"Changed credentials without consent"|
|**TTP**|Canonical tactic classification|FIN.RESTRICT_ACCESS.02|
|**Pattern**|Relationship across multiple signals/TTPs|"Financial Control via Credential Restriction"|

### **PT1.3 Pattern Object (Mandatory Fields)**

Every pattern must include:

```json
{
  "pattern_id": "P-0341",
  "pattern_name": "Financial Control via Credential Restriction",
  "version": "2.0",
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-03-15T14:00:00Z",
  
  "pattern_type": {
    "primary": "modality_pattern",
    "secondary": ["lifecycle_pattern"]
  },
  
  "granularity": "cluster",
  
  "linked_signals": ["S-001", "S-002", "S-010", "S-011"],
  "linked_ttps": ["FIN.RESTRICT_ACCESS.02", "FIN.UNAUTH_TRANSFER.03"],
  
  "contributing_silos": {
    "Q1": {"present": false},
    "Q2": {"present": false},
    "Q3": {"present": true, "confidence": "HIGH", "signal_count": 3},
    "Q4": {"present": true, "confidence": "HIGH", "signal_count": 4},
    "Q5": {"present": true, "confidence": "MEDIUM", "signal_count": 2},
    "Q6": {"present": false}
  },
  
  "maturity": "PROVISIONAL",
  "state": "ACTIVE",
  
  "contradictions": [],
  "gaps": ["Q1_research_absent", "Q6_interventions_not_developed"],
  
  "temporal_structure": {
    "duration": "observed_over_120_days",
    "frequency": "recurring_weekly",
    "acceleration": false,
    "phases": ["access_restriction", "financial_manipulation", "control_maintenance"]
  },
  
  "risk_geometry_hooks": {
    "escalation_indicators": [],
    "lethality_markers": [],
    "amplifier_patterns": ["isolation_present"],
    "system_exploitation": ["banking_system"]
  },
  
  "lineage": {
    "parent_pattern": null,
    "child_patterns": [],
    "supersedes": [],
    "superseded_by": null,
    "split_from": null,
    "merged_into": null
  },
  
  "metadata": {
    "creator": "pattern_engine_v1.1",
    "reviewer": null,
    "last_review": "2024-03-01T00:00:00Z",
    "next_review": "2024-06-01T00:00:00Z"
  }
}
```

---

## **PT2 — From Signals to TTPs**

### **PT2.1 The Layered Structure**

```
Raw Signal (Module 2)
    ↓
Behavior Unit (extracted)
    ↓
TTP Mapping (canonical classification)
    ↓
Pattern (configuration of TTPs)
```

### **PT2.2 Behavior Unit Extraction**

**Behavior units** are normalized action statements extracted from signals.

**Example Extraction:**

**Raw Signal (Q3):**

> "My ex keeps logging into my email. I change the password and within hours he's back in. He uses what he finds to humiliate me in front of our kids."

**Behavior Units Extracted:**

1. "Unauthorized access to email account"
2. "Repeated password compromise"
3. "Using private information for public humiliation"
4. "Weaponizing information against victim in front of children"

**Rules for Extraction:**

- One behavior per unit
- Observable actions only (not feelings/impacts - those stay in Q3)
- Preserve specificity
- Avoid interpretation
- Link to original signal

### **PT2.3 TTP Mapping Rules**

Each behavior unit maps to a canonical TTP:

```
Behavior: "Unauthorized access to email account"
→ TTP: TECH.ACCOUNT_TAKEOVER.01

Behavior: "Repeated password compromise"  
→ TTP: TECH.CREDENTIAL_RECOMPROMISE.01

Behavior: "Using private information for public humiliation"
→ TTP: PSYCH.EXPOSURE_THREAT.03

Behavior: "Weaponizing information in front of children"
→ TTP: PSYCH.PARENTAL_MANIPULATION.05
```

**Mapping Principles:**

1. **One behavior → one primary TTP**
2. **Most specific TTP available** (not generic)
3. **If no TTP fits → TTP creation protocol** (PT10)
4. **Behaviors may have secondary categorizations** (but one primary)
5. **All mappings traceable to original signal**

### **PT2.4 Multi-Domain Behaviors**

Some behaviors span multiple domains:

**Example:** "He used my credit card to donate to charities in my name, then told everyone I'm generous so I can't complain."

**This is:**

- **Financial** (unauthorized card use)
- **Psychological** (reputation manipulation)
- **Social** (weaponizing perception)

**Handling:**

- Single behavior unit
- Maps to primary TTP: FIN.UNAUTH_TRANSACTION.02
- Secondary tags: PSYCH.REPUTATION_CONTROL.01, SOCIAL.COERCED_GENEROSITY.01
- Q3, Q4, Q5 all classify from their domains
- Pattern recognizes multi-domain nature

---

## **PT3 — TTP Taxonomy Structure**

### **PT3.1 TTP ID Format**

```
[DOMAIN].[CATEGORY].[NUMBER]

Examples:
FIN.RESTRICT_ACCESS.02
TECH.SPYWARE.01
PSYCH.GASLIGHTING.03
PHYS.STRANGULATION.01
```

### **PT3.2 Domains (Top Level)**

**Primary Harm Domains:**

- **FIN** — Financial
- **PSYCH** — Psychological
- **PHYS** — Physical
- **SEX** — Sexual
- **NEGL** — Neglect
- **TECH** — Technology-mediated (cross-cutting)
- **INST** — Institutional/System exploitation
- **SOCIAL** — Social/Relational

### **PT3.3 TTP Entry Requirements**

Every TTP must declare:

```json
{
  "ttp_id": "FIN.RESTRICT_ACCESS.02",
  "name": "Credential Restriction",
  "version": "1.0",
  
  "description": "Preventing target's access to financial accounts through password changes, account lockouts, or credential control",
  
  "primary_harm_category": "FINANCIAL",
  "secondary_harm_categories": ["PSYCHOLOGICAL"],
  
  "primary_mechanism": "ISOLATION",
  "secondary_mechanisms": ["CONTROL"],
  
  "modality": {
    "medium": ["DIGITAL", "INSTITUTIONAL"],
    "stage": ["IN_RELATIONSHIP", "POST_SEPARATION"],
    "actor_capability": "BASIC_TECHNICAL_KNOWLEDGE"
  },
  
  "observable_indicators": [
    "password_changes_without_consent",
    "account_lockouts",
    "credential_withholding",
    "multi_factor_auth_manipulation"
  ],
  
  "system_touchpoints": ["banking", "payment_platforms", "joint_accounts"],
  
  "known_impacts": [
    "financial_dependence",
    "inability_to_leave",
    "loss_of_autonomy",
    "practical_barriers_to_safety"
  ],
  
  "q3_descriptions": [
    "can't access my own money",
    "locked out of our account",
    "changed all the passwords"
  ],
  
  "related_ttps": [
    "FIN.UNAUTH_TRANSFER.03",
    "FIN.EMPLOYMENT_SABOTAGE.01"
  ],
  
  "metadata": {
    "created": "2024-01-01",
    "last_updated": "2024-03-01",
    "signal_count": 47,
    "pattern_count": 8
  }
}
```

### **PT3.4 The Anti-Hierarchy Rule (CRITICAL)**

**TTPs must NEVER include:**

- Severity rankings ("low harm", "serious abuse")
- Moral comparisons ("worse than X")
- Hierarchical labels ("minor", "moderate", "severe")

**TTPs MAY include:**

- Risk markers ("associated with escalation", "lethality indicator")
- Contextual factors ("often appears with X")
- System patterns ("requires Y capability")

**Rationale:**

- Harm severity is subjective and contextual
- Moral hierarchies silence certain harms
- Risk ≠ moral badness

**Example (CORRECT):**

```
TTP: PHYS.STRANGULATION.01
Risk Note: "Known lethality marker. Associated with 7x increased risk of intimate partner homicide in research."
```

**Example (WRONG):**

```
TTP: PSYCH.GASLIGHTING.03
Severity: "Moderate harm, less serious than physical violence"
❌ CONSTITUTIONAL VIOLATION
```

---

## **PT4 — Pattern Types**

### **PT4.1 The Six Pattern Types**

Every pattern must declare at least one type:

**1. TTP Pattern**

- Single TTP or small cluster of related TTPs
- Recurrent use of specific tactic
- Example: "Repeated GPS Tracking"

**2. Modality Pattern**

- Cluster within one harm category
- Example: "Financial Control Pattern"
- Subtypes: Physical, Psychological, Financial, Sexual, Neglect

**3. Lifecycle Pattern**

- Temporal sequence across relationship/campaign
- Example: "Grooming → Isolation → Escalation"
- Phases with transitions

**4. System Exploitation Pattern**

- Coordinated use of systems/institutions
- Example: "Family Court + CPS + Child Support Gaming"
- Multi-system weaponization

**5. Mitigation/Prevention Pattern**

- Recurring combinations of effective responses
- Example: "Tech Safety Planning Bundle"
- Solution-focused

**6. Campaign Pattern**

- Full coordinated campaign across modalities and time
- Example: "Post-Separation Harassment Campaign"
- The most complex pattern type

### **PT4.2 Multi-Type Patterns**

Patterns may hold multiple types:

```json
"pattern_type": {
  "primary": "campaign_pattern",
  "secondary": ["modality_pattern", "system_exploitation_pattern"]
}
```

**Example:** "Tech-Facilitated Post-Separation Control Campaign"

- **Primary:** Campaign (coordinated over time)
- **Secondary:** Modality (tech-focused), Lifecycle (post-separation phase)

### **PT4.3 Granularity Levels**

Every pattern must declare granularity:

**ATOMIC Pattern:**

- Single TTP or very small cluster
- Example: "GPS Tracker Installation"
- Highly specific

**CLUSTER Pattern:**

- One modality, multiple related TTPs
- Example: "Financial Control Cluster"
- Medium scope

**COMPOSITE Pattern:**

- Multiple modalities involved
- Example: "Tech + Financial + Psychological Control"
- Broad scope

**CAMPAIGN Pattern:**

- Chronological strategy across modalities
- Example: "18-Month Post-Separation Harassment Campaign"
- Comprehensive scope

**Why Granularity Matters:**

- Prevents taxonomy chaos
- Guides pattern recognition
- Informs risk geometry
- Helps with deduplication

---

## **PT5 — Pattern Construction Rules**

### **PT5.1 Minimum Requirements**

To create a pattern, need:

- **≥2 non-duplicate signals** (Module 2 SG6)
- **≥1 TTP** (typically multiple)
- **≥1 silo for silo-local patterns**
- **≥3 silos for cross-silo patterns** (Fusion requirement)
- **Shared clustering criterion** (PT5.2)

### **PT5.2 Clustering Criteria**

Signals cluster into patterns when they share:

**Actor-Based:**

- Same perpetrator
- Same perpetrator group
- Same institutional actor

**Target-Based:**

- Same victim/survivor
- Same victim population
- Same vulnerable group

**TTP-Based:**

- Same TTP family
- Related tactics
- Sequential behaviors

**System-Based:**

- Same platform exploited
- Same institution weaponized
- Same structural vulnerability

**Temporal-Based:**

- Same time window
- Sequential relationship
- Campaign structure

**Outcome-Based:**

- Similar harm patterns
- Similar impacts
- Similar trajectories

**Critical:** Must be **independent signals**, not derivatives (per Module 2 SG6 deduplication)

### **PT5.3 Temporal Structure Requirements**

Lifecycle patterns MUST encode:

**Ordering:**

```
A happens before B happens before C
Example: isolation → financial control → threats
```

**Repetition:**

```
Behavior X repeated over Y period
Example: "Account takeover attempted weekly for 3 months"
```

**Duration:**

```
How long pattern persists
Example: "Control maintained 18 months"
```

**Acceleration:**

```
Frequency/intensity increasing
Example: "Surveillance escalated from weekly to daily"
```

**Gaps:**

```
Periods of inactivity
Example: "3-month gap, then resumed post-custody ruling"
```

**Temporal Flexibility:**

- Missing timestamps don't invalidate pattern
- Approximate timelines acceptable
- Trauma-informed flexibility (Q3 reports)

---

## **PT6 — Pattern Membership Rules**

### **PT6.1 Signal Multiplicity**

**Signals may belong to multiple patterns.**

Example:

```
Signal S-100: "He installed spyware on my phone"

Belongs to:
- P-0200: "Technology-Facilitated Surveillance"
- P-0201: "Multi-Platform Control Campaign"
- P-0202: "Post-Separation Stalking Pattern"

All valid. Same signal, different pattern contexts.
```

**Rule:** Each pattern references signal only once.

### **PT6.2 Pattern Membership Integrity**

**When signal status changes:**

**Signal → SANDBOX:**

- Remove from all patterns
- Document removal
- Patterns re-evaluate membership

**Signal → RETRACTED:**

- Remove from patterns
- Patterns may regress maturity (Fusion)
- Audit trail preserved

**Signal → SUPERSEDED (updated):**

- Replace with new signal version
- Patterns maintain continuity
- Version lineage tracked

**Signal → CONTRADICTORY:**

- Remain in pattern but flagged
- Pattern becomes "PROVISIONALLY CONTRADICTED"
- Requires review

### **PT6.3 Pattern Dependency**

Patterns do NOT own signals. They reference them.

**This means:**

- Signal changes propagate to all patterns
- Patterns cannot modify signal content
- Patterns preserve provenance chain
- Multiple patterns can interpret same signal differently

---

## **PT7 — Pattern Naming Conventions**

### **PT7.1 Naming Formula**

```
[Modality or Mechanism] + [Core Action] + [Optional Context]
```

**Examples:**

**Good Names:**

- "Financial Control via Credential Restriction"
- "Tech-Facilitated Surveillance and Isolation"
- "Custody Manipulation Campaign"
- "Relational Grooming Sequence"
- "System Exploitation via CPS Threats"

**Bad Names:**

- "Severe Abuse Pattern" ❌ (harm ranking)
- "Narcissistic Control" ❌ (diagnosis)
- "Evil Behavior Pattern" ❌ (moral judgment)
- "Typical DV" ❌ (too vague)
- "Pattern 47" ❌ (not descriptive)

### **PT7.2 Naming Requirements**

Names must be:

- **Descriptive** — Clear what pattern involves
- **Neutral** — No moral/severity judgment
- **Specific** — Not overly generic
- **Non-sensational** — Professional terminology
- **Consistent** — Follow taxonomy conventions
- **Accessible** — Understandable to practitioners
- **Survivor-safe** — Not re-traumatizing

### **PT7.3 Naming Process**

**Step 1:** Pattern Engine proposes name based on:

- Primary TTP family
- Modality involved
- Mechanism observed
- Context (if distinctive)

**Step 2:** Review Council approval (Module 9)

- Checks constitutional compliance
- Ensures clarity
- Prevents duplication
- Validates accessibility

**Step 3:** Publication

- Name locked to pattern ID
- Changes require new version
- Full audit trail

---

## **PT8 — Pattern Updates, Splits, Merges**

### **PT8.1 Pattern Versioning**

**Every change creates new version:**

```json
"version_history": [
  {
    "version": "1.0",
    "date": "2024-01-01",
    "changes": "Pattern created",
    "signals": 2,
    "ttps": 2,
    "maturity": "EMERGING"
  },
  {
    "version": "1.1",
    "date": "2024-02-01",
    "changes": "Added 3 signals, Q5 classification added",
    "signals": 5,
    "ttps": 3,
    "maturity": "EMERGING"
  },
  {
    "version": "2.0",
    "date": "2024-03-15",
    "changes": "Maturity elevated to PROVISIONAL, temporal stability achieved",
    "signals": 5,
    "ttps": 3,
    "maturity": "PROVISIONAL"
  }
]
```

**Immutability:** Previous versions preserved forever.

### **PT8.2 Pattern Updates (Regular)**

**Triggers:**

- New signals added
- Existing signals removed (status change)
- TTP mappings updated
- Silo classifications change
- Maturity changes (Fusion)
- Contradictions resolved/emerge

**Process:**

1. Document change rationale
2. Create new version
3. Snapshot current membership
4. Update metadata
5. Log event
6. Notify Fusion (if maturity-relevant)

### **PT8.3 Pattern Splits**

**When to split:**

- Pattern discovered to mix two distinct phenomena
- TTPs cluster into separate mechanisms
- Temporal sequences diverge
- Different populations/contexts

**Example:**

**Original Pattern:** "Technology-Facilitated Abuse"

**Investigation reveals:**

- Cluster A: Monitoring behaviors (passive surveillance)
- Cluster B: Active impersonation (identity theft)

**These are mechanistically different.**

**Split Action:**

1. Create P-0100-A: "Tech-Facilitated Surveillance"
2. Create P-0100-B: "Tech-Facilitated Impersonation"
3. Reassign signals appropriately
4. Mark P-0100: "SPLIT INTO P-0100-A, P-0100-B"
5. Preserve original for audit

**Requirements:**

- Review Council approval
- Evidence of distinct mechanisms
- Clear signal reassignment rationale
- Full documentation
- Lineage preservation

### **PT8.4 Pattern Merges**

**When to merge:**

- Two patterns discovered to be facets of same phenomenon
- Artificial fragmentation identified
- Related patterns should be unified

**Example:**

**Pattern P-0200:** "Financial Control via Bank Restrictions" **Pattern P-0201:** "Financial Control via Employment Sabotage" **Pattern P-0202:** "Financial Control via Forced Debt"

**Investigation:** All are Economic Abuse manifestations

**Merge Action:**

1. Create P-0300: "Economic Abuse Pattern"
2. P-0200, P-0201, P-0202 become sub-patterns
3. Mark originals: "MERGED INTO P-0300"
4. New pattern more comprehensive
5. All signals preserved
6. Lineage tracked

**Requirements:**

- Review Council approval
- Evidence of shared mechanism
- Original patterns preserved
- Comprehensive documentation

### **PT8.5 Pattern Retirement**

Patterns may be:

**DEPRECATED:**

- New evidence contradicts pattern
- Better classification emerges
- Status: Marked deprecated, not deleted
- Reason documented

**ARCHIVED:**

- No longer observed in new signals
- Historical relevance only
- Status: Archived, preserved
- May re-activate if reappears

**SUPERSEDED:**

- Replaced by improved pattern definition
- Status: Points to successor
- Original preserved for audit

**Never fully deleted.** History is immutable.

---

## **PT9 — Pattern Quality Metadata (Internal Only)**

### **PT9.1 Quality Scoring (NOT Harm Ranking)**

**This is for internal development, not moral judgment.**

Patterns may track:

```json
"quality_metadata": {
  "signal_diversity": {
    "source_count": 12,
    "geographic_spread": 4,
    "demographic_diversity": "HIGH"
  },
  
  "silo_diversity": {
    "silos_present": 4,
    "silos_missing": 2,
    "cross_domain_coherence": "HIGH"
  },
  
  "temporal_stability": {
    "observed_duration": "365_days",
    "replication_count": 8,
    "regression_events": 0
  },
  
  "methodological_robustness": {
    "deduplication_clean": true,
    "adversarial_resistance": "HIGH",
    "bias_vulnerability": "LOW"
  },
  
  "contextual_breadth": {
    "cross_context": true,
    "cross_population": true,
    "cross_system": false
  }
}
```

**This is NOT:**

- Harm severity
- Moral weight
- Victim assessment
- Perpetrator dangerousness

**This IS:**

- Pattern robustness
- Evidence quality
- Replication strength
- Development status

**Used for:**

- Internal prioritization
- Research quality control
- Pattern maturity assessment
- Governance decisions

**Never shared publicly or in survivor-facing outputs.**

---

## **PT10 — TTP Governance (Creation, Update, Removal)**

### **PT10.1 TTP Creation Requirements**

**When needed:**

- Behavior unit doesn't map to existing TTP
- New tactic emerges
- Existing TTP too broad

**Requirements:**

1. **≥1 supporting signal** (must be evidence-based)
2. **No duplication** (doesn't exist under different name)
3. **Fits taxonomy structure** (correct domain/category)
4. **Dual-use safety review** (Module 7 check)
5. **Declares primary mechanism**
6. **Declares primary harm category**

**Process:**

1. Submit TTP proposal
2. Review Council evaluation
3. Check for overlap with existing TTPs
4. Dual-use assessment
5. Taxonomy placement
6. Approval vote
7. Assignment of TTP ID
8. Publication

### **PT10.2 TTP Update Rules**

**May update:**

- Description (clarity improvements)
- Secondary categories (if new contexts emerge)
- System touchpoints (as systems evolve)
- Observable indicators (refinement)
- Known impacts (as evidence grows)

**May NOT change:**

- TTP ID (immutable)
- Primary mechanism (structural change → new TTP)
- Primary harm category (structural change → new TTP)

**Changes create new TTP version, not new TTP.**

### **PT10.3 TTP Retirement**

**DEPRECATED:**

- Tactic no longer observed
- Better classification available
- Methodological flaw identified

**ARCHIVED:**

- Historical tactic (e.g., obsolete tech)
- No longer active
- Preserved for temporal analysis

**SUPERSEDED:**

- Replaced by refined TTP definition
- Original preserved
- Lineage tracked

**Example:**

```
TTP: TECH.LOCATION_TRACK.01 "GPS Tracker Installation"
Status: SUPERSEDED BY TECH.LOCATION_TRACK.02 "Multi-Platform Location Surveillance"

Reason: Original TTP too narrow, new version captures GPS + cell tower + WiFi + app-based tracking
```

---

## **PT11 — Pattern ↔ Risk Geometry Integration**

### **PT11.1 What Patterns Provide to Risk Geometry**

Patterns expose (Module 6 uses):

```json
"risk_geometry_hooks": {
  "lethality_markers": [
    "PHYS.STRANGULATION.01",
    "PSYCH.THREATS_TO_KILL.01"
  ],
  
  "escalation_indicators": [
    "temporal_compression",
    "cross_domain_expansion",
    "intensity_increase"
  ],
  
  "amplifier_patterns": [
    "FIN.RESTRICT_ACCESS",
    "SOCIAL.ISOLATION",
    "INST.SYSTEM_GAMING"
  ],
  
  "system_exploitation": {
    "count": 3,
    "systems": ["family_court", "banking", "child_protection"]
  },
  
  "temporal_factors": {
    "repetition_frequency": "weekly",
    "acceleration": true,
    "duration": "6_months"
  },
  
  "modality_count": 4,
  
  "context_factors": {
    "post_separation": true,
    "children_involved": true,
    "weapon_access": false
  }
}
```

**Patterns do NOT:**

- Assign risk scores
- Predict outcomes
- Generate danger ratings

**Module 6 Risk Geometry** uses these inputs to assess configurational risk.

### **PT11.2 Prevention/Mitigation Hooks**

Patterns may link to:

```json
"mitigation_links": {
  "Q6_interventions": [
    "tech_safety_planning",
    "financial_account_separation",
    "legal_protection_orders"
  ],
  
  "system_recommendations": [
    "bank_alert_systems",
    "platform_abuse_reporting",
    "coordinated_community_response"
  ],
  
  "survivor_resources": [
    "link_to_financial_abuse_toolkit",
    "link_to_tech_safety_resources"
  ]
}
```

**Only surfaced to:**

- Practitioners (full detail)
- Researchers (anonymized)
- Never survivors directly (Module 7 filters)

Survivors get **options**, not prescriptions.

---

## **PT12 — Output Differentiation (Safety Layer)**

### **PT12.1 Victim-Facing Pattern Outputs**

**May include:**

- Pattern name (in recognition form)
- High-level summary
- Recognition-level behaviors ("This pattern often includes...")
- Safety considerations
- Resource links

**Must NOT include:**

- TTP IDs or codes
- Operational detail (step-by-step tactics)
- System exploit routes
- Geometry structure
- Risk configuration categories
- Detailed mechanisms

**Example (Survivor-Safe):**

```
"Financial Control Patterns"

You may recognize some of these behaviors:
- Difficulty accessing shared accounts
- Passwords changed without your input
- Having to ask permission for everyday spending
- Finding accounts you didn't know existed

These patterns often limit freedom and safety.
Support services can help you explore your options.
[Link to resources]
```

### **PT12.2 Practitioner-Facing Pattern Outputs**

**May include:**

- Full pattern structure
- TTP IDs and definitions
- Maturity level and confidence
- Contradictions and gaps
- Geometry contributions
- Risk indicators
- Temporal sequence
- System touchpoints
- Intervention considerations

**Example (Practitioner):**

```
Pattern P-0341: Financial Control via Credential Restriction
Status: VALIDATED
Maturity: 120 days stability

TTPs:
- FIN.RESTRICT_ACCESS.02 (HIGH confidence, 8 signals)
- FIN.UNAUTH_TRANSFER.03 (MEDIUM confidence, 5 signals)

Risk Geometry:
- Amplifier pattern (often co-occurs with isolation)
- System touchpoint: Banking
- Escalation: 3 of 8 cases showed acceleration

Intervention Considerations:
- Early account separation
- Bank safety protocols
- Independent financial counseling
```

### **PT12.3 Public/Educational Outputs**

**May include:**

- General pattern names
- Non-operational explanation
- Conceptual descriptions
- Why it matters
- How common

**Must NOT include:**

- Technical detail
- System vulnerabilities
- Operational steps

**Example (Public):**

```
"Financial Abuse Patterns"

Financial abuse involves controlling someone's access to money, 
resources, or economic independence. This can include restricting 
bank access, sabotaging employment, or creating debt.

These patterns affect people across all demographics and can create
significant barriers to leaving harmful relationships.
```

---

## **PT13 — Implementation Checklist for Prototype**

### **MVP Phase (Must Have):**

- [ ] Basic TTP taxonomy (start with 20-30 core TTPs)
- [ ] Behavior unit extraction (from Q3, Q4 signals)
- [ ] TTP mapping logic
- [ ] Simple pattern formation (2+ signals, 1+ TTP)
- [ ] Pattern types (implement modality + TTP patterns first)
- [ ] Pattern granularity tagging
- [ ] Pattern versioning (basic)
- [ ] Pattern membership tracking

### **Phase 2 (Should Have Soon):**

- [ ] Full TTP taxonomy (100+ TTPs)
- [ ] Temporal structure encoding
- [ ] Pattern lifecycle management
- [ ] Pattern splits/merges
- [ ] Risk geometry hooks
- [ ] Multi-type patterns
- [ ] Quality metadata tracking

### **Phase 3 (Nice to Have):**

- [ ] Campaign patterns
- [ ] Advanced temporal analysis
- [ ] Pattern coherence checking
- [ ] Automated TTP suggestion
- [ ] Pattern visualization

**Start with MVP.** Get basic TTP mapping and pattern formation working first.

---

## **PT14 — Pattern Engine Implementation Example**

### **Scenario: Create Pattern from Signals**

```python
# Pseudo-code for Pattern Engine

# Step 1: Fusion provides eligible signals
signals = fusion.get_operational_signals()

# Step 2: Extract behavior units
behavior_units = []
for signal in signals:
    units = extract_behaviors(signal)
    behavior_units.extend(units)

# Step 3: Map behaviors to TTPs
ttps = []
for unit in behavior_units:
    ttp = map_to_ttp(unit)
    if ttp:
        ttps.append(ttp)
    else:
        flag_for_ttp_creation(unit)

# Step 4: Check for pattern clustering
clusters = identify_clusters(signals, ttps)

for cluster in clusters:
    # Step 5: Check minimum requirements
    if len(cluster.signals) >= 2 and len(cluster.ttps) >= 1:
        
        # Step 6: Determine pattern type
        pattern_type = classify_pattern_type(cluster)
        
        # Step 7: Determine granularity
        granularity = determine_granularity(cluster)
        
        # Step 8: Generate pattern name
        name = generate_pattern_name(cluster, pattern_type)
        
        # Step 9: Create pattern object
        pattern = create_pattern(
            signals=cluster.signals,
            ttps=cluster.ttps,
            pattern_type=pattern_type,
            granularity=granularity,
            name=name
        )
        
        # Step 10: Add risk geometry hooks
        pattern.risk_hooks = generate_risk_hooks(pattern)
        
        # Step 11: Constitutional compliance check
        if constitutional_check(pattern):
            # Step 12: Submit to Fusion for maturity
            fusion.assign_maturity(pattern)
            
            # Step 13: Log creation
            log_event("pattern_created", pattern.id)
        else:
            flag_constitutional_violation(pattern)
```

---

## **PT15 — Pattern Development Best Practices**

### **PT15.1 Start Broad, Refine Later**

**Initial patterns can be somewhat general:** "Financial Abuse Pattern"

**As evidence grows, specialize:** "Financial Control via Credential Restriction" "Financial Control via Employment Sabotage" "Financial Control via Forced Debt"

**Then potentially merge if they're facets:** "Economic Abuse Pattern" → With sub-patterns

### **PT15.2 Evidence-First, Not Theory-First**

**Wrong approach:** "I think there should be a pattern called 'Coercive Control Phase 3'"

**Right approach:** "We have 8 signals describing similar behaviors across Q3, Q4, Q5. Let's cluster them and see what emerges."

**Patterns emerge from evidence, not impose structure on evidence.**

### **PT15.3 Survivor Language Matters**

When naming patterns, consider:

- How survivors describe it
- What practitioners recognize
- What makes sense to non-experts
- What isn't re-traumatizing

**Good:** "Post-Separation Harassment" **Bad:** "DARVO Campaign Pattern" (jargon)

### **PT15.4 Regular Pattern Audits**

Quarterly review:

- Are patterns still observed?
- Do patterns need splitting?
- Are names still appropriate?
- Are TTPs still current?
- Are quality metrics healthy?

Patterns are living documents, not static definitions.

---

## **Constitutional Compliance**

This module enforces:

- **Module 1, Article 5**: Anti-harm-hierarchy (no severity ranking)
- **Module 1, Article 6**: Temporal reasoning (patterns encode time)
- **Module 1, Article 15**: Dual-use protection (no operational detail in public outputs)
- **Module 1, Article 16**: Intent boundaries (TTPs describe behavior, not motivation)
- **Module 1, Article 17**: Ethical boundaries (no prediction, diagnosis, harm ranking)

**Critical**: Patterns are structured knowledge, not moral judgments. The taxonomy organizes harm by mechanism, not by "badness."

---

**END MODULE 5**

**Next Module**: Module 6 - Risk Geometry Engine (uses patterns to assess configurational risk without predicting individual outcomes)