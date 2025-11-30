# **SAFE Constitution v1.1**


**Purpose**: This module defines how raw evidence becomes structured, admissible signals that flow through SAFE's intelligence pipeline.

**Scope**:

- Signal ingestion and validation
- Decomposition of complex narratives
- Provenance and metadata requirements
- Deduplication and citation chain management
- Signal status lifecycle
- Update, retraction, and correction handling
- Cross-domain signal routing

---

## **SG1 — What Is A Signal?**

### **SG1.1 Definition**

A **signal** is the atomic unit of evidence in SAFE. It represents:

- A single claim
- A single observation
- A single behaviour report
- A single data point
- A single research finding

Signals are:

- **Atomic** — one assertion per signal
- **Immutable** — content never changes (updates create new signals)
- **Traceable** — full provenance chain required
- **Domain-neutral** — classified by silos, not at intake
- **Status-tracked** — lifecycle managed explicitly

### **SG1.2 What Is NOT A Signal**

- Multi-page documents (must be decomposed → multiple signals)
- Opinions without evidence
- Aggregated statistics (unless traceable to source)
- Conclusions drawn by SAFE itself
- Unverifiable claims with no trust chain

### **SG1.3 Signal vs Pattern**

|Signal|Pattern|
|---|---|
|Single data point|Relationship across multiple signals|
|Domain-agnostic at intake|Multi-domain by definition|
|Created externally|Created by SAFE|
|Immutable content|Evolving structure|

---

## **SG2 — Signal Ingestion Requirements**

### **SG2.1 Mandatory Metadata**

Every signal must include:

**TIER 1 - REQUIRED (Signal rejected without these)**

- `signal_id` — Unique identifier (immutable)
- `source_channel` — Where it came from
- `timestamp` — When created/submitted
- `content` — The actual claim/observation
- `content_hash` — For deduplication
- `intake_method` — (manual, API, scrape, upload, etc.)

**TIER 2 - STRONGLY RECOMMENDED (Gaps flagged)**

- `submitter_type` — (survivor, practitioner, researcher, media, public)
- `geographic_context` — If relevant
- `temporal_context` — Event timeframe (distinct from submission time)
- `language` — Original language
- `related_signals` — If part of a cluster

**TIER 3 - OPTIONAL**

- `submitter_id` — If authenticated (survivors can remain anonymous)
- `platform_metadata` — For scraped content
- `legal_context` — Court documents, police reports, etc.

### **SG2.2 Trust Chain Requirements**

SAFE requires **traceability**, not identity.

**Acceptable trust chains:**

- Direct submission with email verification
- Authenticated practitioner upload
- Published research with DOI
- Media article with URL
- Court document with case number
- Platform post with URL and archive
- Anonymous survivor intake with:
    - Intake system metadata
    - Session verification token
    - Timestamp verification

**Unacceptable (rejected at intake):**

- Fully unverified anonymous content with no metadata
- Claims with no source path at all
- Pure speculation
- Spam or bot-generated content

**Critical**: Anonymous survivor testimony IS admissible if trust chain exists.

### **SG2.3 Initial Validation Checks**

At intake, signals undergo:

1. **Metadata completeness check**
    
    - Missing Tier 1 → Rejected
    - Missing Tier 2 → Flagged as "Incomplete"
2. **Spam detection**
    
    - Bot patterns
    - Copy-paste spam
    - Advertising
    - Irrelevant content
3. **Duplicate detection** (preliminary)
    
    - Exact content match
    - Near-duplicate detection
    - Citation chain identification
4. **Domain relevance check** (broad)
    
    - Is this about interpersonal harm?
    - If clearly out of scope → Reject
    - If ambiguous → Pass to silos for determination
5. **Adversarial pre-screening** (basic)
    
    - Known adversarial source signatures
    - Coordinated campaign patterns
    - Fabrication indicators → If flagged → Sandbox (see SG8)

### **SG2.4 Intake Status Assignment**

After validation, signals receive initial status:

- **INGESTED** — Passed validation, ready for processing
- **INCOMPLETE** — Missing metadata, pending clarification
- **REJECTED** — Failed validation (spam, no provenance, out of scope)
- **SANDBOX** — Adversarial suspicion, isolated for review

Only **INGESTED** signals proceed to decomposition.

---

## **SG3 — Signal Decomposition**

### **SG3.1 The Decomposition Principle**

Complex narratives must be broken into atomic signals.

**Why?**

- Prevents false convergence (one story ≠ multiple independent sources)
- Allows domain-specific classification
- Enables precise provenance tracking
- Prevents citation-chain inflation

### **SG3.2 Decomposition Rules**

**Example Input:**

```
"Last week he took my car keys so I couldn't leave. 
Two days later he locked me out of our joint account. 
Yesterday he showed up outside my work."
```

**Decomposed Output:**

```
S-001: "Took car keys to restrict movement"
  - Cluster: C-0007
  - Original: [full narrative]
  
S-002: "Locked out of joint bank account"
  - Cluster: C-0007
  - Original: [full narrative]
  
S-003: "Showed up outside workplace uninvited"
  - Cluster: C-0007
  - Original: [full narrative]
```

**Decomposition Constraints:**

- Each signal = one behaviour or claim
- Original content preserved in full
- All decomposed signals link to:
    - Original submission
    - Cluster ID
    - Sibling signals
- No content duplication (reference, don't copy)

### **SG3.3 Multi-Domain Signals**

A single behaviour may be relevant to multiple silos.

**Example:** "He installed spyware and drained my bank account"

This is:

- **Q3** relevant — Lived experience
- **Q4** relevant — Perpetrator tactics (2 TTPs)
- **Q5** relevant — Tech system + financial system exploitation

**Handling:**

- Store original signal ONCE
- Each silo receives a **reference** to the signal
- Each silo extracts domain-relevant features
- No silo modifies original content
- All silo classifications link back to same signal_id

### **SG3.4 Cluster Management**

**Cluster Rules:**

- Same submitter narrative → same cluster
- Same incident, different reporters → different signals, note relationship
- Citation chain (Media quotes survivor) → separate signals, note derivation

**Cluster Metadata:**

- `cluster_id`
- `cluster_type` — (narrative, event, citation_chain)
- `signal_count`
- `cluster_integrity` — All signals from independent sources? Or derivatives?

---

## **SG4 — Signal Status Lifecycle**

### **SG4.1 Allowed Statuses**

Per Module 1 Article 3, signals may only have these statuses:

**OPERATIONAL STATUSES** (can contribute to patterns)

- **OPERATIONAL** — Classified, confident, pattern-eligible

**NON-OPERATIONAL STATUSES** (preserved but not pattern-eligible)

- **EMERGING** — Early stage, insufficient classification
- **UNCLASSIFIED** — Domain unclear or ambiguous
- **CONTRADICTORY** — Conflicts with other evidence

**ISOLATION STATUSES**

- **SANDBOX** — Adversarial suspicion, under review
- **REJECTED** — Failed validation (spam, duplicate, out-of-scope)

**LIFECYCLE STATUSES**

- **SUPERSEDED** — Replaced by correction or update
- **RETRACTED** — Original source withdrew claim
- **ARCHIVED** — Historical, no longer active

### **SG4.2 Status Transitions**

Valid transitions:

```
INGESTED → [Silo Classification] → OPERATIONAL
INGESTED → [Insufficient data] → EMERGING
INGESTED → [Domain unclear] → UNCLASSIFIED
INGESTED → [Adversarial flag] → SANDBOX

OPERATIONAL → [New contradictions] → CONTRADICTORY
OPERATIONAL → [Source retracts] → RETRACTED
OPERATIONAL → [Correction issued] → SUPERSEDED

SANDBOX → [Cleared] → Re-INGESTED
SANDBOX → [Confirmed adversarial] → REJECTED

EMERGING → [Silos classify] → OPERATIONAL
UNCLASSIFIED → [Domain determined] → OPERATIONAL
CONTRADICTORY → [Resolved] → OPERATIONAL
```

Invalid transitions:

- REJECTED cannot become OPERATIONAL (must re-ingest as new signal)
- RETRACTED cannot be un-retracted (audit trail integrity)
- Status cannot be changed without documented justification

### **SG4.3 Status Impact on Patterns**

**Operational signals:**

- Eligible for pattern membership
- Contribute to confidence scoring
- Feed risk geometry

**Non-operational signals:**

- Not eligible for patterns
- Monitored for status change
- Preserved for audit
- May inform gap analysis

**Sandbox/Rejected signals:**

- Completely isolated
- Never influence patterns or outputs
- Preserved for adversarial analysis
- Reviewed periodically

---

## **SG5 — Provenance & Traceability**

### **SG5.1 Immutable Provenance Chain**

Every signal must maintain:

**SOURCE LAYER**

- Original submission record
- Submitter type (if known)
- Intake timestamp
- Intake method
- Source verification

**TRANSFORMATION LAYER**

- Decomposition record (if applicable)
- Original cluster ID
- Parent signal ID (if derived)
- Modification history (none except updates/retractions)

**CLASSIFICATION LAYER**

- Which silos classified it
- When each classification occurred
- Confidence assigned by each silo
- Classification version

**PATTERN LAYER**

- Which patterns reference it
- When it joined each pattern
- Why it was included
- Pattern membership history

### **SG5.2 Provenance Query Requirements**

The system must answer:

- "Where did this signal come from?"
- "What signals came from this source?"
- "How was this signal processed?"
- "Which patterns use this signal?"
- "Has this signal been updated or retracted?"
- "Are there related signals?"

All queries must return complete audit trail.

### **SG5.3 Provenance Integrity**

**Prohibited Actions:**

- Breaking provenance chain
- Editing original content
- Hiding transformation steps
- Obscuring source information
- Linking signals falsely

**Required Actions:**

- Log every transformation
- Timestamp every action
- Link all related signals
- Preserve original metadata
- Maintain immutable audit trail

---

## **SG6 — Deduplication**

### **SG6.1 Why Deduplication Matters**

**Problem**: False convergence

- One survivor story → retold by 5 media outlets → appears as 6 independent signals
- Creates illusion of multi-source validation
- Inflates pattern confidence incorrectly

**Solution**: Detect and mark duplicates while preserving original

### **SG6.2 Duplicate Detection**

**Exact Duplicates:**

- Identical content_hash
- Same behaviour description
- Same source → Keep first, mark others as "duplicate_of: S-XXXX"

**Near Duplicates:**

- Similar content (>90% overlap)
- Clearly derived from same source
- Citation chain to same origin → Mark relationship, preserve both, note derivation

**Citation Chains:** Media quotes survivor → Court document cites media → Report cites court doc

```
S-001 [Original survivor statement]
  ↓ cited_by
S-002 [Media article] — marked as "derived"
  ↓ cited_by  
S-003 [Court filing] — marked as "derived"
  ↓ cited_by
S-004 [Research report] — marked as "derived"
```

**Deduplication Rule:**

- Only S-001 counts as independent evidence
- S-002, S-003, S-004 preserved for context
- Patterns use only S-001
- Audit trail shows full citation chain

### **SG6.3 Duplicate Status**

**Primary Signal:**

- Status: OPERATIONAL (if classified)
- Pattern-eligible: YES
- Confidence: Based on content

**Duplicate Signals:**

- Status: REJECTED (duplicate_of: S-XXXX)
- Pattern-eligible: NO
- Preserved: YES (for audit)
- Link to primary: YES

### **SG6.4 Deduplication Edge Cases**

**Multiple independent survivors describing same perpetrator:**

- NOT duplicates
- Separate signals
- Corroborating evidence
- Cluster as "related_incident"

**Same survivor, multiple submissions over time:**

- NOT duplicates (temporal progression)
- Mark as "update" or "follow-up"
- Link signals: continuation_of: S-XXXX

**Coordinated adversarial campaign:**

- Appears as many "independent" signals
- Actually coordinated/copy-paste
- → SANDBOX entire cluster
- Deduplication + adversarial investigation

---

## **SG7 — Updates, Corrections, Retractions**

### **SG7.1 The Immutability Principle**

**Core Rule**: Original signals NEVER change.

Why?

- Preserves audit trail
- Prevents historical revision
- Maintains provenance integrity
- Protects against tampering

### **SG7.2 Signal Updates**

**When:** Submitter provides additional information

**Process:**

1. Create NEW signal
2. Link: `updates: S-XXXX`
3. Mark original: `updated_by: S-YYYY`
4. Original status → SUPERSEDED
5. New signal → full classification process

**Example:**

```
S-100: "He took my phone" [SUPERSEDED]
  ↓ updated_by
S-101: "He took my phone and installed tracking app" [OPERATIONAL]
```

Patterns:

- Replace S-100 with S-101
- Maintain pattern version history
- Log the update reason

### **SG7.3 Signal Corrections**

**When:** Error in original signal (transcription, misclassification, etc.)

**Process:**

1. Create correction signal
2. Link: `corrects: S-XXXX`
3. Original → SUPERSEDED
4. Correction → OPERATIONAL
5. Log correction type and reason

**Correction Types:**

- Factual error
- Misattribution
- Transcription error
- Translation error
- Metadata correction

### **SG7.4 Signal Retractions**

**When:** Original source withdraws claim

**Process:**

1. Create retraction signal (records the retraction event)
2. Link: `retracts: S-XXXX`
3. Original → RETRACTED
4. Remove from all patterns
5. Preserve for audit trail
6. Flag related patterns for review

**Retraction Metadata:**

- Reason (if provided)
- Retraction source
- Retraction date
- Impact assessment

**Critical**: Retractions must be verified (not just because someone asks for it to be removed)

### **SG7.5 Survivor Data Withdrawal**

**Special Case**: Survivor requests their testimony be removed

**Process:**

1. Verify request (authenticated if possible)
2. Assess safety implications
3. If legitimate withdrawal:
    - Signal → RETRACTED
    - Remove from patterns
    - Preserve audit entry (anonymized)
    - Do NOT preserve content if survivor requests deletion
4. Update affected patterns
5. Log as "Survivor-requested withdrawal"

**Exception to "never deleted"**: Survivor testimony may be fully deleted if requested and verified.

---

## **SG8 — Adversarial Signal Detection**

### **SG8.1 Adversarial Threats**

SAFE must detect:

- **False victim testimonies** — Fabricated abuse claims
- **Coordinated campaigns** — Organized groups submitting false evidence
- **Citation laundering** — Creating fake "independent" sources
- **Manipulated media** — Deepfakes, edited recordings
- **Fabricated research** — Fake academic credentials/citations
- **Bot networks** — Automated submission of similar narratives
- **Perpetrator counter-narratives** — Abusers submitting false exonerating "evidence"

### **SG8.2 Detection Indicators**

**Content-Level:**

- Identical phrasing across "independent" submissions
- Suspiciously uniform language
- Inconsistent details within narrative
- Contradicts established facts
- Too perfectly aligned with ideology/agenda

**Metadata-Level:**

- Coordinated submission timing
- Linked accounts
- Similar IP patterns (if tracked)
- Bot-like behavior
- Fake credentials

**Source-Level:**

- Known adversarial groups
- History of manipulation
- Inauthentic amplification
- Sock puppet networks

**Context-Level:**

- Appears during specific campaign
- Targets specific person/group
- Contradicts multi-source evidence
- Serves documented adversarial interest

### **SG8.3 Adversarial Response Protocol**

**Level 1 — Automatic Sandbox:** If strong adversarial indicators:

1. Signal → SANDBOX immediately
2. Do not process further
3. Flag for human review
4. Log detection reason
5. Isolate related signals

**Level 2 — Cluster Investigation:** If coordinated campaign suspected:

1. Identify related signals
2. Sandbox entire cluster
3. Trigger Review Council notification
4. Conduct provenance audit
5. Assess campaign scope

**Level 3 — Source Audit:** If source itself is compromised:

1. Review all signals from source
2. Assess historical reliability
3. Quarantine if necessary
4. Update source reputation metadata

### **SG8.4 Sandbox Review Process**

**Timeline:**

- Initial review: Within 7 days
- Full investigation: Within 30 days
- Periodic re-review: Every 90 days

**Review Outcomes:**

- **CLEARED** — Re-ingest as new signal, full classification
- **CONFIRMED ADVERSARIAL** — Status → REJECTED, preserve for research
- **UNCERTAIN** — Remain in SANDBOX, extended review
- **PARTIALLY VALID** — Extract legitimate components, sandbox rest

**Reviewer Requirements:**

- Must include adversarial intelligence specialist
- Must document rationale
- Must apply consistent criteria
- May NOT reject solely for ideology/unpopularity

### **SG8.5 False Positive Protection**

**Risk**: Legitimate survivor testimony flagged as adversarial

**Safeguards:**

- Multi-factor detection (never single indicator)
- Human review required
- Survivor advocate on review team
- Appeals process available
- Bias audit of detection patterns
- Regular false positive rate assessment

**Appeal Process:**

- Submitter may appeal (if authenticated)
- Survivor advocates may appeal on behalf
- External advisors may flag concerns
- Review Council reviews appeals
- Decision logged and explained

---

## **SG9 — Signal Metadata Schema (Implementation)**

### **SG9.1 Core Signal Object**

```json
{
  "signal_id": "S-00001",
  "version": "1.0",
  "status": "OPERATIONAL",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  
  "content": {
    "text": "Original claim or observation",
    "content_hash": "sha256:...",
    "language": "en",
    "length_chars": 150
  },
  
  "source": {
    "channel": "survivor_intake",
    "submitter_type": "survivor_anonymous",
    "intake_method": "web_form",
    "timestamp": "2024-01-15T10:25:00Z",
    "geographic_context": "AU-NSW",
    "trust_chain": {
      "type": "intake_verification",
      "token": "verified_session_abc123",
      "verification_level": "medium"
    }
  },
  
  "decomposition": {
    "is_decomposed": false,
    "parent_signal": null,
    "cluster_id": null,
    "sibling_signals": []
  },
  
  "relationships": {
    "updates": null,
    "updated_by": null,
    "corrects": null,
    "retracts": null,
    "duplicate_of": null,
    "related_signals": [],
    "citation_chain": []
  },
  
  "silo_classifications": {
    "Q1": null,
    "Q2": null,
    "Q3": {
      "classified_at": "2024-01-15T10:35:00Z",
      "confidence": "HIGH",
      "domain_relevance": ["lived_experience", "safety_concern"],
      "behaviour_units": ["restricted_movement"]
    },
    "Q4": {
      "classified_at": "2024-01-15T10:36:00Z",
      "confidence": "MEDIUM",
      "ttps": ["ISOL.RESTRICT_MOVEMENT.01"],
      "behaviour_units": ["key_confiscation"]
    },
    "Q5": null,
    "Q6": null
  },
  
  "pattern_membership": [
    {
      "pattern_id": "P-0341",
      "joined_at": "2024-01-15T11:00:00Z",
      "role": "supporting_evidence"
    }
  ],
  
  "flags": {
    "adversarial_score": 0.1,
    "adversarial_indicators": [],
    "bias_notes": [],
    "quality_issues": []
  },
  
  "audit": {
    "ingested_by": "system",
    "classified_by": ["Q3_engine", "Q4_engine"],
    "modifications": [],
    "access_log": []
  }
}
```

### **SG9.2 Required vs Optional Fields**

**ALWAYS REQUIRED:**

- signal_id
- version
- status
- created_at
- content.text
- content.content_hash
- source.channel
- source.timestamp

**REQUIRED FOR OPERATIONAL:**

- At least one silo classification
- Trust chain verification
- No adversarial flags

**OPTIONAL BUT RECOMMENDED:**

- Geographic context
- Temporal context
- Submitter type
- Related signals

---

## **SG10 — Signal Governance Enforcement**

### **SG10.1 Validation Gates**

Signals must pass checkpoints:

**GATE 1: Intake Validation**

- Metadata complete?
- Trust chain exists?
- Not spam?
- Not obvious duplicate? → FAIL = REJECTED

**GATE 2: Adversarial Screening**

- Not from known bad actors?
- Not part of coordinated campaign?
- No manipulation indicators? → FAIL = SANDBOX

**GATE 3: Domain Routing**

- Relevant to at least one silo?
- Not out of scope? → FAIL = REJECTED (out_of_domain)

**GATE 4: Classification**

- At least one silo can classify?
- Sufficient metadata for classification? → FAIL = UNCLASSIFIED (pending)

**GATE 5: Pattern Eligibility**

- Status = OPERATIONAL?
- Not SANDBOX/REJECTED?
- Has silo classifications? → FAIL = Preserved but not pattern-eligible

### **SG10.2 Enforcement Mechanisms**

**Automated:**

- Metadata validation (required fields)
- Duplicate detection (hash matching)
- Basic spam filtering
- Status transition validation

**Human Review Required:**

- Adversarial investigation
- Complex deduplication
- Retraction verification
- Survivor data withdrawal
- Appeals
- Edge cases

**Review Council Oversight:**

- Adversarial detection audit
- False positive review
- Signal governance rule changes
- Systemic issues

---

## **SG11 — Integration With Other Modules**

### **Signal Flow:**

```
1. Raw Evidence
   ↓
2. SG2: Intake & Validation
   ↓
3. SG3: Decomposition (if needed)
   ↓
4. SG4: Status Assignment
   ↓
5. Module 3: Silo Classification
   ↓
6. SG4: Status Update (→ OPERATIONAL)
   ↓
7. Module 5: Pattern Formation
   ↓
8. Module 6: Risk Geometry (uses operational signals)
   ↓
9. Module 7: Output Safety (filters for audience)
```

### **Feedback Loops:**

- **From Module 5 (Patterns):** Request missing silo classifications
- **From Module 4 (Fusion):** Flag contradictions requiring signal review
- **From Module 9 (Review Council):** Order signal re-review
- **From Module 3 (Silos):** Request additional metadata

---

## **SG12 — Implementation Checklist for Prototype**

### **MVP Phase (Must Have):**

- [ ] Signal ingestion API
- [ ] Core metadata schema (SG9.1)
- [ ] Basic validation (GATE 1)
- [ ] Simple deduplication (exact matches)
- [ ] Status tracking (OPERATIONAL/REJECTED at minimum)
- [ ] Provenance logging
- [ ] Signal-to-silo routing

### **Phase 2 (Should Have Soon):**

- [ ] Decomposition engine
- [ ] Citation chain detection
- [ ] Adversarial pre-screening (basic)
- [ ] Update/retraction handling
- [ ] Sandbox system
- [ ] Appeal process

### **Phase 3 (Nice to Have):**

- [ ] Advanced adversarial detection
- [ ] Automated similarity detection
- [ ] Multi-language support
- [ ] Bias detection
- [ ] Comprehensive audit UI

---

## **SG13 — Constitutional Compliance**

This module enforces:

- **Module 1, Article 3**: Evidence preservation (signals never deleted except survivor withdrawal)
- **Module 1, Article 7**: Provenance & transparency
- **Module 1, Article 12**: Inclusive ingestion (survivor testimony admissible)
- **Module 1, Article 18**: Adversarial protection
- **Module 1, Article 22**: Immutable audit trail

**Critical**: Signal Governance is the foundation of constitutional integrity. If signals are compromised, everything downstream is invalid.

---

**END MODULE 2**

**Next Module**: Module 3 - Silo Constitutions (defines how Q1-Q6 classify signals)