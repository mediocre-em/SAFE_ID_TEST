
**Purpose**: This module defines how each of SAFE's six knowledge domains (Q1-Q6) operates independently to classify evidence within its domain expertise.

**Core Principle**: Each silo speaks for itself. No silo may override another. All interpretations are preserved.

---

## **S0 — Silo Constitution Template**

Every silo must define all sections below. This structure ensures:

- Consistency across domains
- Clear boundaries
- Enforceable rules
- Independent operation

**Required Sections:**

- **S1** — Domain Definition & Scope
- **S2** — Admissibility Requirements
- **S3** — Prohibited Inputs
- **S4** — Confidence Assignment Rules
- **S5** — Silo Processing Lifecycle
- **S6** — Signal Status Rules
- **S7** — Bias & Distortion Controls
- **S8** — Adversarial Detection (Domain-Specific)
- **S9** — Exceptions
- **S10** — Fusion Communication Requirements
- **S11** — Required Metadata Format
- **S12** — Boundary Rules (What Silo Cannot Do)
- **S13** — Cross-Domain Evidence Protocol
- **S14** — Deduplication Requirements
- **S15** — Signal Update & Retraction Handling

**No section may be omitted.** If not applicable, must state "N/A with justification."

---

## **SILO OVERVIEW**

### **The Six Domains:**

**Q1: Academic Research**

- Question: "What does research say about this harm?"
- Evidence: Peer-reviewed studies, systematic reviews, meta-analyses
- Epistemic value: Methodological rigor, replication, generalizability
- Limitation: Lags 3-10 years behind emerging harms

**Q2: Public/Social Perception**

- Question: "What does society believe/recognize about this harm?"
- Evidence: Media, social discourse, public awareness, cultural narratives
- Epistemic value: Social reality, recognition, systemic response triggers
- Limitation: Sensationalism, moral panic, bias amplification

**Q3: Lived Experience**

- Question: "What do people report experiencing?"
- Evidence: Survivor testimony, first-person accounts, case narratives
- Epistemic value: Ground truth, early warning, hidden patterns
- Limitation: Sample bias, recall variation, cannot self-report invisible harms

**Q4: Perpetrator Tactics (TTPs)**

- Question: "What do perpetrators actually DO?"
- Evidence: Observed behaviors, forensic patterns, practitioner reports, darkweb methods
- Epistemic value: Operational reality, intent-agnostic behavior classification
- Limitation: Requires external observation, perpetrator minimization

**Q5: System Enablement/Exploitation**

- Question: "How are systems being weaponized or failing?"
- Evidence: Court records, platform abuse, institutional failures, policy gaps
- Epistemic value: Structural harm, systemic patterns, intervention points
- Limitation: Institutional defensiveness, jurisdiction-specific

**Q6: Prevention/Mitigation**

- Question: "What works to prevent or reduce harm?"
- Evidence: Intervention studies, program evaluations, survivor-led initiatives
- Epistemic value: Solution-focused, actionable
- Limitation: Success bias, context-dependence, "what works" debates

---

# **Q3: LIVED EXPERIENCE SILO**

## **(Full Worked Example)**

---

## **Q3-S1: Domain Definition & Scope**

### **Q3-S1.1 Core Question**

**"What are people experiencing in harmful relationships?"**

### **Q3-S1.2 In-Scope Evidence**

- First-person survivor accounts
- Victim/survivor testimony (written, verbal, recorded)
- Support service intake records
- Survivor-authored narratives
- Anonymous survivor submissions
- Crisis hotline transcripts
- Therapy/counseling notes (with consent)
- Support group discussions (anonymized)
- Online survivor community posts
- Survivor-led research testimonies

### **Q3-S1.3 Out-of-Scope Evidence**

- Third-party observations (those go to Q4)
- Academic interpretations (those go to Q1)
- Media narratives about survivors (those go to Q2)
- Court testimony (goes to Q5 as system evidence)
- Prevention program reports (go to Q6)
- Perpetrator self-reports (go to Q4 with heavy scrutiny)

### **Q3-S1.4 Edge Cases**

**Case**: Practitioner recounting survivor story

- **Ruling**: Admissible but marked as "second-hand"
- **Reason**: Closer to lived experience than other domains
- **Confidence**: Lower than direct testimony

**Case**: Survivor describes perpetrator's words/actions

- **Ruling**: Admissible in Q3 as "survivor perception of behaviors"
- **Note**: Same behaviors may also be classified by Q4
- **Distinction**: Q3 captures impact/experience, Q4 captures tactics

**Case**: Survivor advocacy writing

- **Ruling**: Admissible if grounded in personal experience
- **Flag**: Check for conflation of personal experience with analysis

---

## **Q3-S2: Admissibility Requirements**

### **Q3-S2.1 Mandatory Criteria**

**Must have ALL of:**

1. **First-person or proximate account** (direct testimony or immediate second-hand)
2. **Harm context clearly interpersonal** (not state violence, war, etc.)
3. **Trust chain exists** (per Module 2 SG2.2)
4. **Not previously flagged as adversarial** (Sandbox exclusion)
5. **Sufficient detail to classify** (not just "abuse happened")

### **Q3-S2.2 Survivor Protection Clause**

**CRITICAL EXCEPTION**: Anonymous survivor testimony is admissible even with:

- No identity verification
- Limited metadata
- Incomplete timeline
- Emotional expression
- Non-linear narrative
- Contradictions within account (trauma impact)

**Required minimum for anonymous survivors:**

- Intake system metadata (timestamp, verification token)
- Sufficient content to assess harm type
- No adversarial indicators

**Rationale**: Trauma impacts memory, disclosure is dangerous, anonymity enables truth-telling.

### **Q3-S2.3 Temporal Constraints**

**No minimum recency requirement.**

Survivor accounts from:

- Active situations
- Post-separation (months/years later)
- Historical abuse (decades ago)

All admissible. Time does NOT reduce legitimacy.

**However**: Confidence may reflect:

- Temporal proximity (recent = more detail often available)
- Memory stability over time
- Context availability

---

## **Q3-S3: Prohibited Inputs**

### **Q3-S3.1 Universal Prohibitions**

- Content with no provenance at all
- Bot-generated narratives
- Confirmed adversarial content (Sandbox)
- Exact duplicates (per Module 2 SG6)
- Out-of-domain harms (corporate fraud, state violence, etc.)

### **Q3-S3.2 Q3-Specific Prohibitions**

- **Perpetrator self-justifications** masquerading as victim accounts
- **False victim testimonies** (coordinated hoaxes, verified lies)
- **Academic analysis** of survivor experience (that's Q1)
- **Media dramatizations** (that's Q2)
- **Purely speculative claims** ("I think he might have...")

### **Q3-S3.3 NOT Prohibited (Common Confusion)**

**These ARE admissible in Q3:**

- ✓ Emotionally expressed testimony
- ✓ Incomplete narratives
- ✓ Non-linear timelines
- ✓ Memory gaps
- ✓ Uncertainty about perpetrator intent
- ✓ Self-blame or minimization
- ✓ Accounts from marginalized groups
- ✓ Unpopular or minority experiences
- ✓ Experiences not yet validated by academia

**Rationale**: Trauma, fear, and social marginalization shape disclosure. Q3 must accommodate this reality.

---

## **Q3-S4: Confidence Assignment Rules**

### **Q3-S4.1 Confidence Factors for Q3**

**Primary Factors (in order):**

1. **Internal consistency** — Does account hold together?
2. **Contextual detail** — Specific, grounded details present?
3. **Temporal coherence** — Timeline makes sense (even if non-linear)?
4. **Corroboration** — Other Q3 signals report similar patterns?
5. **Source reliability** — Established trust chain?

**Secondary Factors:** 6. Recency 7. Completeness 8. Metadata quality

### **Q3-S4.2 Confidence Bands**

**HIGH Confidence:**

- Detailed, consistent account
- Strong trust chain
- Multiple corroborating Q3 signals
- No adversarial indicators
- Contextual grounding clear

**MEDIUM Confidence:**

- Sufficient detail but some gaps
- Reasonable trust chain
- Some corroboration or unique but plausible
- Minor inconsistencies explained by trauma

**LOW Confidence:**

- Sparse detail
- Weak trust chain
- No corroboration yet
- Plausible but unverified
- Early/emerging signal

**NOT CONFIDENT (→ Unclassified):**

- Too vague to assess
- Major internal contradictions
- Insufficient information

### **Q3-S4.3 What Does NOT Reduce Confidence**

**Explicitly protected from confidence penalty:**

- Emotional expression
- Non-linear narrative structure
- Memory gaps (if acknowledged)
- Delayed disclosure
- Marginalized identity of survivor
- Lack of academic research on the harm
- Unpopularity of claim
- Contradicts societal assumptions
- Self-blame or minimization present

**Rationale**: These are features of trauma, not evidence of unreliability.

### **Q3-S4.4 Temporal Reassessment**

Q3 confidence may increase when:

- Additional corroborating Q3 signals appear
- Other silos (Q2, Q4, Q5) validate the pattern
- Metadata becomes more complete

Q3 confidence may decrease when:

- Source reveals adversarial motivation
- Internal contradictions cannot be explained
- Verified as coordinated false testimony

---

## **Q3-S5: Silo Processing Lifecycle**

### **Q3-S5.1 Processing Stages**

**Stage 1: Intake Validation**

- Verify admissibility (S2)
- Check prohibitions (S3)
- Assign preliminary status

**Stage 2: Content Analysis**

- Extract harm descriptions
- Identify behaviour units
- Map to harm categories (physical/psychological/financial/sexual/neglect)
- Note impact statements

**Stage 3: Confidence Assessment**

- Apply S4 criteria
- Assign confidence band
- Document rationale

**Stage 4: Bias Check**

- Screen for common Q3 biases (S7)
- Adjust confidence if needed
- Document adjustments

**Stage 5: Adversarial Screen**

- Apply Q3-specific adversarial checks (S8)
- Flag if suspicious
- Sandbox if confirmed

**Stage 6: Status Assignment**

- OPERATIONAL (if confident classification achieved)
- EMERGING (if plausible but unconfirmed)
- UNCLASSIFIED (if insufficient information)
- CONTRADICTORY (if conflicts with other Q3 signals)

**Stage 7: Output to Fusion**

- Package classification (S10 format)
- Include confidence, status, metadata
- Note any gaps or uncertainties

---

## **Q3-S6: Signal Status Rules**

### **Q3-S6.1 Status Application in Q3**

**OPERATIONAL:**

- Has confidence band (HIGH/MEDIUM/LOW)
- Classified as to harm type
- Ready for pattern formation
- Bias-checked
- Not adversarial

**EMERGING:**

- Single, plausible account
- Not yet corroborated
- Sufficient detail to track
- Awaiting additional signals

**UNCLASSIFIED:**

- Too vague to categorize harm
- Missing critical context
- Awaiting clarification

**CONTRADICTORY:**

- Conflicts with other Q3 HIGH confidence signals
- Not resolved yet
- Preserved for review

---

## **Q3-S7: Bias & Distortion Controls**

### **Q3-S7.1 Q3-Specific Biases**

**Trauma Recall Variability**

- **Issue**: Memory fragmentation, non-linear disclosure
- **Response**: Expect inconsistency, don't penalize gaps
- **Adjustment**: Confidence reflects internal coherence, not completeness

**Survival Bias**

- **Issue**: Only those who escaped can testify
- **Response**: Recognize gaps (victims who didn't survive, those still trapped)
- **Adjustment**: Note limitations in pattern formation

**Linguistic Constraints**

- **Issue**: Survivors may lack vocabulary for their experience
- **Response**: Accept description in survivor's own words
- **Adjustment**: Extract meaning, don't require technical language

**Self-Blame & Minimization**

- **Issue**: Survivors often downplay harm ("it wasn't that bad")
- **Response**: Recognize as trauma response, not evidence weakness
- **Adjustment**: Classify based on behaviors described, not survivor's framing

**Marginalization Silencing**

- **Issue**: LGBTQ+, BIPOC, disabled, immigrant survivors less likely to report
- **Response**: Proactively seek diverse sources
- **Adjustment**: Don't penalize "lack of corroboration" if systemic reasons exist

**Gender/Sexuality Assumptions**

- **Issue**: Male survivors, same-sex relationships often invisible
- **Response**: Avoid heteronormative or gendered assumptions
- **Adjustment**: Classify behavior, not identity

### **Q3-S7.2 Allowed Adjustments**

Q3 MAY:

- Lower confidence due to weak trust chain
- Note gaps as "incomplete data"
- Flag need for additional evidence

Q3 MAY NOT:

- Reject testimony for being emotional
- Reject testimony for lacking academic validation
- Reject testimony from marginalized groups
- Penalize non-linear narratives
- Reduce confidence solely due to self-blame

---

## **Q3-S8: Adversarial Detection (Q3-Specific)**

### **Q3-S8.1 Q3 Adversarial Threats**

**False Victim Testimonies:**

- Fabricated abuse claims
- Revenge accusations
- Coordinated smear campaigns
- Ideologically motivated hoaxes

**Perpetrator Counter-Narratives:**

- Abuser posing as victim
- "DARVO" narratives (Deny, Attack, Reverse Victim/Offender)
- "Mutual abuse" false equivalence

**Coordinated Campaigns:**

- Multiple fake accounts
- Identical phrasing
- Organized group submissions

### **Q3-S8.2 Detection Indicators**

**Content Flags:**

- Too perfect (no trauma markers)
- Identical phrasing across "independent" accounts
- Politically convenient timing
- Contradicts established multi-silo evidence
- Serves documented adversarial agenda

**Behavioral Flags:**

- Coordinated submission timing
- Copy-paste patterns
- Amplification by known adversarial groups

**Contextual Flags:**

- Target is public figure in contentious dispute
- Appears during legal proceedings
- Part of documented disinformation campaign

### **Q3-S8.3 Response**

If adversarial indicators detected:

1. → SANDBOX immediately
2. Human review within 7 days
3. Apply Module 2 SG8 protocols
4. Preserve for adversarial research
5. Never allow to influence patterns

**False Positive Protection:**

- Survivor advocate must be on review team
- Multiple indicators required (never single flag)
- Bias toward inclusion when uncertain
- Appeals process available

---

## **Q3-S9: Exceptions**

### **Q3-S9.1 Temporal Flexibility**

**Exception**: Exact timestamps not required for admissibility

**Rationale**: Trauma impacts time perception and memory

**Allowable**:

- "A few months ago"
- "Around winter 2022"
- "After we separated"
- "When I was pregnant"

**Requirement**: Sufficient temporal context to assess pattern, not precision

### **Q3-S9.2 Identity Anonymity**

**Exception**: Survivor identity need not be verified

**Rationale**: Disclosure is dangerous, anonymity enables truth-telling

**Requirement**: Intake system trust chain sufficient (per Module 2 SG2.2)

### **Q3-S9.3 Multi-Harm Reports**

**Exception**: Single survivor account may contain multiple harm types

**Handling**: Decompose into multiple Q3 signals (per Module 2 SG3)

**Preservation**: All link back to original narrative

---

## **Q3-S10: Fusion Communication Requirements**

### **Q3-S10.1 Required Output Packet**

```json
{
  "signal_id": "S-00123",
  "silo": "Q3",
  "classified_at": "2024-01-15T11:00:00Z",
  
  "classification": {
    "harm_categories": ["psychological", "financial"],
    "behaviour_units": [
      "restricted_access_to_money",
      "public_humiliation",
      "isolation_from_family"
    ],
    "impact_statements": [
      "reports_feeling_trapped",
      "describes_anxiety",
      "fears_retaliation"
    ],
    "temporal_context": "ongoing_6_months",
    "relationship_context": "intimate_partner_cohabiting"
  },
  
  "confidence": {
    "band": "HIGH",
    "factors": [
      "detailed_account",
      "internal_consistency",
      "contextual_grounding",
      "corroborating_Q3_signals"
    ],
    "limitations": [
      "no_exact_dates",
      "some_memory_gaps_noted"
    ]
  },
  
  "status": "OPERATIONAL",
  
  "bias_notes": [
    "survivor_self_minimization_present",
    "adjusted_for_trauma_disclosure_patterns"
  ],
  
  "adversarial_notes": [],
  
  "gaps": [
    "perpetrator_response_unknown",
    "system_involvement_unclear"
  ],
  
  "cross_silo_relevance": {
    "Q4": "behaviours_mappable_to_TTPs",
    "Q5": "financial_system_mentioned",
    "Q6": "no_prevention_context"
  },
  
  "metadata": {
    "version": "1.0",
    "reviewer": "Q3_classifier_v2",
    "processing_time_ms": 450
  }
}
```

---

## **Q3-S11: Required Metadata Format**

In addition to Module 2 SG9.1 core schema, Q3 adds:

```json
"Q3_specific": {
  "disclosure_context": "support_service_intake",
  "relationship_to_perpetrator": "intimate_partner",
  "relationship_status": "separated",
  "safety_status": "currently_safe",
  "support_accessed": ["dv_hotline", "counseling"],
  "consent_for_research": true,
  "anonymization_level": "high"
}
```

---

## **Q3-S12: Boundary Rules**

### **Q3-S12.1 Q3 May NOT:**

- Infer perpetrator intent
- Predict future behavior
- Diagnose mental health conditions
- Provide legal assessment
- Make medical claims
- Classify tactics (that's Q4)
- Assess system failures (that's Q5)
- Recommend interventions (that's Q6)
- Override Q1 research findings
- Override Q4 TTP classifications

### **Q3-S12.2 Q3 MAY:**

- Classify harm types experienced
- Extract behavior descriptions
- Note impact on survivor
- Identify survivor-perceived patterns
- Express uncertainty
- Highlight gaps in knowledge
- Request additional context
- Note corroboration with other Q3 signals

---

## **Q3-S13: Cross-Domain Evidence Protocol**

### **Q3-S13.1 Multi-Domain Signals**

When Q3 receives signal relevant to other silos:

**Example**: "He installed spyware and drained my account"

**Q3 Classification:**

- Harm type: psychological (surveillance) + financial
- Impact: loss of privacy, financial control
- Experience: fear, violation

**Flag for:**

- Q4: Specific TTPs (spyware install, account drain)
- Q5: Tech system exploitation + financial system

**Process:**

- Q3 classifies experience/impact
- Notes cross-silo relevance
- Does NOT attempt to classify tactics
- Passes signal reference to other silos

---

## **Q3-S14: Deduplication Requirements**

### **Q3-S14.1 Q3-Specific Rules**

**Same survivor, multiple submissions over time:**

- NOT duplicates
- Each is a temporal data point
- Link as "continuation_of" or "follow-up"
- All remain operational

**Same incident, different survivors:**

- NOT duplicates
- Independent corroboration
- Link as "related_incident"
- Critical for pattern formation

**Survivor account + media retelling:**

- Original survivor account = primary (Q3)
- Media version = derivative (Q2)
- Only survivor account counts in Q3

---

## **Q3-S15: Signal Update & Retraction Handling**

### **Q3-S15.1 Updates**

Survivors may provide additional information:

- Create new signal
- Link: updates: S-XXXX
- Original → SUPERSEDED
- New signal → full classification

**Critical**: Patterns must update to use new signal

### **Q3-S15.2 Retractions**

Survivor may withdraw testimony:

- Verify request (authenticate if possible)
- Create retraction signal
- Original → RETRACTED
- Remove from patterns
- Preserve audit trail (anonymized)

**Special case**: Full content deletion upon survivor request (per Module 2 SG7.5)

### **Q3-S15.3 Safety-Based Withdrawal**

If survivor retracts due to perpetrator pressure:

- Flag as "coerced_retraction_suspected"
- Do NOT immediately remove from patterns
- Review by Survivor Advisory Panel
- Assess safety implications
- May maintain pattern while removing identifiable elements

---

# **Q4: PERPETRATOR TACTICS SILO**

## **(Full Worked Example)**

---

## **Q4-S1: Domain Definition & Scope**

### **Q4-S1.1 Core Question**

**"What do perpetrators actually DO? What are the observable behaviors?"**

### **Q4-S1.2 In-Scope Evidence**

- Documented perpetrator behaviors (observed, recorded, reported)
- Forensic evidence of tactics
- Practitioner case notes (behavior descriptions)
- Court records (behavior documentation)
- Platform abuse reports (specific actions)
- Darkweb TTPs (how-to guides, forums)
- Survivor descriptions of perpetrator actions (not impact—that's Q3)
- Law enforcement reports (behavior documentation)
- Digital forensics
- Security researcher findings

### **Q4-S1.3 Out-of-Scope Evidence**

- Perpetrator intent or motivation (unknowable)
- Psychological state of perpetrator (not observable behavior)
- Why perpetrator acts (speculation)
- Impact on victim (that's Q3)
- System enablement (that's Q5)
- Prevention strategies (that's Q6)

### **Q4-S1.4 The Intent-Agnostic Rule**

**CRITICAL**: Q4 classifies **what was done**, not why.

"He installed spyware" → Q4 can classify "He wanted to control her" → Q4 cannot classify (intent)

"She sent threatening messages" → Q4 can classify "She's a narcissist" → Q4 cannot classify (diagnosis)

**Rationale**: Intent is unknowable, unreliable, and often used to excuse. Behaviors are observable and documentable.

---

## **Q4-S2: Admissibility Requirements**

### **Q4-S2.1 Mandatory Criteria**

**Must have ALL of:**

1. **Observable behavior described** (not just feelings/impacts)
2. **Sufficient detail to map to TTP taxonomy**
3. **Trust chain exists** (per Module 2)
4. **Not adversarial** (Sandbox exclusion)
5. **Interpersonal harm context** (not corporate fraud, etc.)

### **Q4-S2.2 Specificity Requirement**

**Sufficient detail:**

- "Changed all passwords on joint accounts" ✓
- "Installed GPS tracker on car" ✓
- "Posted intimate images online without consent" ✓

**Insufficient detail:**

- "Was controlling" ✗ (too vague)
- "Manipulated me" ✗ (what specific actions?)
- "Abused me financially" ✗ (what behaviors?)

**If insufficient**: Signal → UNCLASSIFIED, request more detail

### **Q4-S2.3 Source Types**

**High confidence sources:**

- Forensic evidence (device logs, financial records)
- Court documents (behavior documentation)
- Law enforcement reports (factual observations)
- Platform abuse reports (documented actions)
- Digital security audits

**Medium confidence sources:**

- Practitioner case notes (behavior observations)
- Survivor descriptions of specific actions
- Witness statements

**Lower confidence sources:**

- Darkweb TTPs (valuable but adversarial context)
- Anonymous perpetrator self-reports (heavy scrutiny)

---

## **Q4-S3: Prohibited Inputs**

### **Q4-S3.1 Universal Prohibitions**

- No provenance
- Adversarial/Sandbox
- Duplicates
- Out of domain

### **Q4-S3.2 Q4-Specific Prohibitions**

**Intent-based claims:**

- "He wanted to hurt her" ✗
- "She's trying to ruin him" ✗
- "They planned to isolate" ✗

**Diagnostic claims:**

- "He's a narcissist" ✗
- "She has borderline personality disorder" ✗
- "They're psychopaths" ✗

**Speculation:**

- "He probably also..." ✗
- "She might have..." ✗
- "They could be..." ✗

**Victim-blaming framing:**

- "She provoked him to..." ✗ (focus on perpetrator action only)

---

## **Q4-S4: Confidence Assignment Rules**

### **Q4-S4.1 Confidence Factors**

**Primary factors:**

1. **Behavior specificity** — Precise, observable actions?
2. **Evidence type** — Forensic > witnessed > reported
3. **Corroboration** — Multiple independent observations?
4. **Temporal precision** — Clear when it occurred?
5. **Replication** — Pattern observed multiple times?

### **Q4-S4.2 Confidence Bands**

**HIGH:**

- Forensic evidence (device logs, financial records, messages)
- Multiple independent observations
- Precise behavior description
- Strong TTP mapping

**MEDIUM:**

- Single reliable observation
- Clear behavior description
- Reasonable corroboration
- Mappable to TTP

**LOW:**

- Single source
- Less detailed description
- Emerging pattern
- Plausible but unverified

---

## **Q4-S5: Silo Processing Lifecycle**

### **Processing Stages:**

1. **Behavior Extraction** — Pull specific actions from signal
2. **TTP Mapping** — Match to canonical taxonomy (Module 5)
3. **Mechanism Classification** — Force, manipulation, isolation, neglect, violence?
4. **Modality Assignment** — Physical, psychological, financial, sexual, tech?
5. **Confidence Assessment** — Apply Q4 criteria
6. **Bias Check** — Screen for perpetrator minimization, victim-blaming
7. **Status Assignment** — Operational/Emerging/Unclassified
8. **Output to Fusion**

---

## **Q4-S7: Bias & Distortion Controls**

### **Q4-S7.1 Q4-Specific Biases**

**Perpetrator Minimization:**

- **Issue**: Offenders downplay, justify, deny
- **Response**: Focus on documented actions, not perpetrator narrative
- **Adjustment**: Cross-reference with Q3, Q5 for full picture

**Law Enforcement Bias:**

- **Issue**: Police reports may reflect victim-blaming, minimize non-physical abuse
- **Response**: Extract behaviors, ignore framing
- **Adjustment**: Note limitation in confidence rating

**Observability Bias:**

- **Issue**: Covert tactics (psychological, tech) harder to document than physical
- **Response**: Accept lower confidence for harder-to-observe behaviors
- **Adjustment**: Don't penalize covert tactics for being covert

**"Mutual Abuse" False Equivalence:**

- **Issue**: Context-collapse, defensive behaviors framed as abuse
- **Response**: Classify behaviors separately, note context
- **Adjustment**: Q4 doesn't determine "who's the abuser" (pattern-level analysis)

---

## **Q4-S8: Adversarial Detection**

### **Q4-S8.1 Threats**

- Perpetrator bragging (for clout, not truth)
- Fabricated "evidence" against victim
- Darkweb misinformation (teaching fake tactics)
- Victim-perpetrator reversal narratives

### **Q4-S8.2 Detection**

**Red flags:**

- Self-reports that are too detailed (bragging)
- Inconsistent with other evidence
- Serves perpetrator's interests
- Part of coordinated campaign
- Contradicts forensic evidence

---

## **Q4-S10: Fusion Communication Requirements**

```json
{
  "signal_id": "S-00456",
  "silo": "Q4",
  "classified_at": "2024-01-15T11:30:00Z",
  
  "classification": {
    "ttps": ["TECH.SPYWARE.01", "FIN.RESTRICT_ACCESS.02"],
    "behaviour_units": [
      "installed_monitoring_software",
      "changed_bank_passwords_without_consent"
    ],
    "mechanism": ["manipulation", "force"],
    "modality": ["tech", "financial"],
    "observability": "high",
    "actor_capability": "moderate_technical_knowledge"
  },
  
  "confidence": {
    "band": "HIGH",
    "factors": [
      "forensic_evidence_present",
      "specific_behavior_documented",
      "corroborated_by_Q3"
    ]
  },
  
  "status": "OPERATIONAL",
  
  "cross_silo_relevance": {
    "Q3": "survivor_reported_same_behaviors",
    "Q5": "tech_platform_exploit_noted"
  }
}
```

---

## **Q4-S12: Boundary Rules**

### **Q4 MAY NOT:**

- Infer intent
- Diagnose perpetrators
- Predict future actions
- Assess impact (that's Q3)
- Analyze systems (that's Q5)
- Recommend interventions (that's Q6)

### **Q4 MAY:**

- Classify specific behaviors
- Map to TTP taxonomy
- Note behavior patterns
- Identify replication
- Express confidence in classification

---

# **ABBREVIATED SILO SPECIFICATIONS**

## **(Q1, Q2, Q5, Q6 — Template Format)**

For prototype: Q3 and Q4 are most critical. Others can be implemented later.

---

## **Q1: ACADEMIC RESEARCH SILO**

### **Q1-S1: Domain**

**Question**: "What does research say about this harm?"

**In-scope**: Peer-reviewed studies, systematic reviews, meta-analyses, clinical research, epidemiological data

**Out-of-scope**: Op-eds, blogs, non-peer-reviewed, grey literature (unless no alternatives exist)

### **Key Principles:**

- Methodological quality primary confidence factor
- Publication bias screening required
- Replication valued highly
- Lags 3-10 years behind emerging harms (noted as limitation)
- Cannot override Q3 lived experience (different epistemic value)

### **Confidence:**

- HIGH: Systematic reviews, meta-analyses, replicated studies
- MEDIUM: Single strong study, emerging research
- LOW: Pilot studies, small samples, methodological limitations

---

## **Q2: PUBLIC/SOCIAL PERCEPTION SILO**

### **Q2-S1: Domain**

**Question**: "What does society believe or recognize about this harm?"

**In-scope**: News media, social media discourse, public awareness campaigns, cultural narratives, public opinion data

**Out-of-scope**: Academic analysis (Q1), individual experiences (Q3)

### **Key Principles:**

- Tracks social reality and recognition
- Amplification ≠ truth (bias control critical)
- Sensationalism detection required
- Moral panic screening
- Represents "what people think is happening" not "what is happening"

### **Confidence:**

- HIGH: Consistent cross-platform recognition, sustained attention
- MEDIUM: Emerging awareness, some variation
- LOW: Niche discussion, contested recognition

---

## **Q5: SYSTEM ENABLEMENT/EXPLOITATION SILO**

### **Q5-S1: Domain**

**Question**: "How are systems being weaponized or failing to protect?"

**In-scope**: Court system abuse, platform exploitation, institutional failures, policy gaps, structural barriers

**Out-of-scope**: Individual behaviors (Q4), unless system-mediated

### **Key Principles:**

- Focuses on structural harm
- Documents how systems amplify abuse
- Identifies intervention points
- Institutional defensiveness is a known bias

### **Confidence:**

- HIGH: Documented in multiple cases, clear systemic pattern
- MEDIUM: Emerging pattern, some documentation
- LOW: Single case, unclear if systemic

---

## **Q6: PREVENTION/MITIGATION SILO**

### **Q6-S1: Domain**

**Question**: "What works to prevent or reduce harm?"

**In-scope**: Intervention studies, program evaluations, survivor-led initiatives, effective responses

**Out-of-scope**: Untested theories, victim-blaming "prevention"

### **Key Principles:**

- Solution-focused
- Evidence of effectiveness required
- Success bias screening (failures also informative)
- Context-dependence noted
- Survivor-led knowledge valued

### **Confidence:**

- HIGH: Replicated interventions, strong evidence
- MEDIUM: Promising practices, some evidence
- LOW: Emerging approaches, minimal testing

---

## **CROSS-SILO INTEGRATION**

### **Independence Rule** (Module 1, Article 1)

- No silo may override another
- Contradictions preserved
- Each speaks from its domain
- Fusion reconciles (Module 4)

### **Multi-Silo Signals**

```
Signal: "He installed spyware and drained my account"

Q3: Classifies experience/impact
Q4: Classifies TTPs (spyware, financial manipulation)
Q5: Classifies system exploitation (tech + financial)
Q1: Searches for research on combined tech/financial abuse
Q2: Checks if pattern recognized in public discourse
Q6: Identifies relevant interventions

All preserved independently, reconciled by Fusion
```

---

## **IMPLEMENTATION PRIORITY FOR PROTOTYPE**

### **Phase 1 (MVP):**

- [ ] Q3 (Lived Experience) — CRITICAL
- [ ] Q4 (Perpetrator Tactics) — CRITICAL
- [ ] Basic silo routing

### **Phase 2:**

- [ ] Q5 (Systems) — Important for full picture
- [ ] Q1 (Academic) — Adds validation
- [ ] Cross-silo integration

### **Phase 3:**

- [ ] Q2 (Public Perception) — Contextual
- [ ] Q6 (Prevention) — Output-focused

**Start with Q3 + Q4.** That covers survivor testimony + behavior classification, which is your core prototype functionality.

---

## **CONSTITUTIONAL COMPLIANCE**

This module enforces:

- **Module 1, Article 1**: Silo independence
- **Module 1, Article 2**: Multi-silo evidence model
- **Module 1, Article 4**: Convergence without consensus
- **Module 1, Article 16**: Respect for lived evidence
- **Module 2**: Signal governance (all silos must follow)

**Critical**: Silos are the epistemic foundation. If silos are corrupted or biased, patterns become unreliable.

---

**END MODULE 3**

**Next Module**: Module 4 - Fusion Engine (cross-silo reconciliation and pattern maturity)