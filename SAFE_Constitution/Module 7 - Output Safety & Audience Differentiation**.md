**Purpose**: The Output Safety module is the final constitutional filter. It ensures every output is appropriate, safe, and ethical for its intended audience. Nothing leaves SAFE without passing through this layer.

**Core Principle**: The same pattern data has radically different appropriate expressions depending on who's receiving it. Output Safety enforces these boundaries absolutely.

---

## **OS0 — What Output Safety Does**

### **OS0.1 Output Safety IS:**

- The final constitutional checkpoint
- The audience classification system
- The trauma-informed filter
- The dual-use protection enforcer
- The readability optimizer
- The safety degradation mechanism (reduce detail rather than fail)
- The context wrapper

### **OS0.2 Output Safety IS NOT:**

- A censorship layer (it filters for safety, not ideology)
- A replacement for upstream quality (garbage in still = problems)
- Optional (MANDATORY for all outputs)
- Bypassable (even for administrators)
- A single "safe/unsafe" binary (it's contextual and audience-specific)

### **OS0.3 Why This Matters**

**Without Output Safety:**

- Survivors get overwhelmed with technical detail
- Perpetrators get operational playbooks
- Public gets dual-use information
- Professionals get insufficient context
- Constitutional violations occur at output stage

**With Output Safety:**

- Each audience gets exactly what they need
- No more, no less
- Safety maintained
- Ethics enforced
- Utility maximized

---

## **OS1 — The Five Audience Classes**

### **OS1.1 Class 1: INTERNAL ANALYSTS**

**Who:**

- SAFE system developers
- Constitutional reviewers
- Governance Council members
- Audit teams
- Research teams (internal)

**Access Level:** UNRESTRICTED (with audit logging)

**May See:**

- Full signal database
- Complete pattern structures
- Raw silo classifications
- Risk geometry internals
- Confidence scores and calculations
- Adversarial detection models
- Full audit logs
- Technical implementation details
- All metadata

**May NOT:**

- Share with external parties without review
- Use for purposes beyond SAFE development/governance
- Access survivor-identifying information without specific authorization

**Output Format:** Technical, complete, unfiltered

### **OS1.2 Class 2: PRACTITIONERS**

**Who:**

- Domestic violence specialists
- Social workers
- Therapists/counselors
- Legal advocates
- Medical professionals
- Law enforcement (specialized DV units)
- Crisis intervention workers

**Authentication Required:** Professional credentials verified

**Access Level:** HIGH (with professional context)

**May See:**

- Pattern structures (names, TTPs, descriptions)
- Risk geometry configurations
- Silo classifications (summarized)
- Confidence bands
- Temporal patterns
- Intervention considerations
- Comparable case insights (anonymized)
- System touchpoints
- Gap documentation

**May NOT See:**

- Raw survivor testimony (unless specifically shared by survivor)
- Operational TTP detail that could weaponize
- Individual survivor identifiers (without consent)
- Internal technical implementations
- Adversarial detection specifics

**Output Format:** Professional intelligence reports, contextual, intervention-focused

### **OS1.3 Class 3: RESEARCHERS (EXTERNAL)**

**Who:**

- Academic researchers
- Think tanks
- Policy analysts
- Approved research institutions

**Authentication Required:** Research ethics approval, data use agreement

**Access Level:** MEDIUM (aggregated, anonymized)

**May See:**

- Pattern statistics (anonymized)
- TTP distributions
- Temporal trends
- System analysis (aggregated)
- Risk geometry frameworks (theoretical)
- Silo convergence data
- Methodology documentation
- Bias analysis

**May NOT See:**

- Individual signals
- Identifying information
- Real-time data (embargoed 6-12 months)
- Operational TTP implementation detail
- Raw survivor narratives
- Adversarial detection methods
- Practitioner-specific interventions

**Output Format:** Research datasets, statistical reports, academic papers (reviewed)

### **OS1.4 Class 4: SURVIVORS**

**Who:**

- People experiencing harm
- People seeking information
- People concerned about their relationships

**Authentication:** NONE REQUIRED (anonymous access protected)

**Access Level:** RECOGNITION LEVEL (survivor-safe only)

**May See:**

- Pattern names (plain language)
- Recognition-level behavior descriptions
- General information about harm types
- Validation statements
- Resource links
- Safety planning prompts (non-prescriptive)
- Options-focused guidance

**ABSOLUTELY MAY NOT See:**

- TTP codes or technical taxonomy
- Operational detail (how perpetrators do things)
- Risk scores or configuration categories
- Predictions or danger assessments
- Commands or prescriptions
- Overwhelming technical information
- Anything that could escalate danger
- Comparative severity statements

**Output Format:** Gentle, validating, recognition-based, resource-connected, trauma-informed

### **OS1.5 Class 5: PUBLIC/EDUCATIONAL**

**Who:**

- General public
- Students
- Journalists
- Community organizations
- General interest

**Authentication:** NONE REQUIRED

**Access Level:** LOW (general education only)

**May See:**

- General pattern concepts
- Why patterns matter
- Basic harm categories
- Prevalence information (general)
- How systems can help/harm
- Prevention concepts
- Public awareness information

**May NOT See:**

- Operational detail
- Specific TTPs
- Risk geometry
- Technical implementation
- Individual case information
- Detailed mechanisms
- Anything exploitable

**Output Format:** Educational, accessible, conceptual, awareness-building

---

## **OS2 — Audience Classification**

### **OS2.1 How SAFE Determines Audience**

**Method 1: Authentication (Explicit)**

```
User logs in with verified credentials
→ Professional account (Class 2)
→ Researcher account (Class 3)
→ Internal account (Class 1)
```

**Method 2: Context Inference (When Anonymous)**

```
Query patterns:
"Is this abuse?" → Likely survivor (Class 4)
"Explain financial control patterns" → Could be public (Class 5) or survivor (Class 4)
"Risk geometry framework" → Likely professional/researcher (Class 2/3)
"Implementation architecture" → Internal only (Class 1)

Content cues:
First-person distress → Survivor (Class 4)
Technical professional language → Practitioner (Class 2)
Academic inquiry → Researcher (Class 3)
Casual curiosity → Public (Class 5)
```

**Method 3: Explicit User Declaration**

```
"I'm a survivor seeking information" → Class 4
"I'm a practitioner working with a client" → Class 2
"I'm a journalist researching this topic" → Class 5
```

### **OS2.2 Default to Survivor Safety**

**When audience unclear:** → Classify as SURVIVOR (Class 4) → Apply strictest safety filters → Reduce detail maximally → Provide recognition-level only

**Rationale:** Better to over-protect than under-protect.

### **OS2.3 Red Flags (Potential Perpetrator)**

**Indicators someone may be seeking to weaponize:**

- Requests for "how to" implement specific TTPs
- Questions about detection evasion
- Requests for survivor vulnerability information
- Questions about monitoring techniques
- Interest in system exploit methods
- Pattern: multiple operational detail requests

**Response:**

- Treat as Class 5 (Public) OR
- Block entirely if clearly malicious
- Log request
- Provide only general educational information
- Never provide operational detail

---

## **OS3 — Filtering Mechanisms**

### **OS3.1 Content Filtering (What to Remove)**

**For Survivors (Class 4):**

**REMOVE:**

- Risk scores/configuration categories
- TTP codes (FIN.RESTRICT_ACCESS.02 → "financial control")
- Technical jargon
- Detailed mechanisms
- Comparative danger statements
- Predictions
- Commands
- Lethality statistics (raw numbers)
- System exploitation specifics
- Operational perpetrator methods

**KEEP:**

- Pattern names (simplified)
- Recognition language ("Some behaviors that might feel like...")
- Validation
- Options for support
- General safety concepts
- Resource links

**For Public (Class 5):**

**REMOVE:**

- Operational detail
- System vulnerabilities
- Specific TTP implementations
- Risk geometry frameworks
- Technical mechanisms
- Individual case information

**KEEP:**

- Conceptual frameworks
- Why patterns matter
- General awareness
- How to get help
- Public education content

**For Researchers (Class 3):**

**REMOVE:**

- Identifying information
- Real-time operational data
- Individual narratives
- Adversarial detection methods
- Practitioner intervention specifics

**KEEP:**

- Aggregated statistics
- Theoretical frameworks
- Methodology
- Anonymized patterns
- Temporal trends

### **OS3.2 Language Transformation**

**Survivor-Facing Transformations:**

**Technical → Recognition:**

```
"Risk Geometry Configuration: HIGH-STAKES"
→ "Some of the behaviors you've described often appear together"

"Lethality Marker: Strangulation present"
→ "Some behaviors you've mentioned are taken very seriously by professionals"

"TTP: FIN.RESTRICT_ACCESS.02"
→ "Controlling access to money or bank accounts"

"Pattern P-0341: Financial Control via Credential Restriction"
→ "Financial Control Patterns"
```

**Public-Facing Transformations:**

**Technical → Conceptual:**

```
"Multi-modality configuration with system exploitation"
→ "Some harmful patterns involve multiple areas of life and misuse of institutions"

"Configuration of Concern detected"
→ "Certain combinations of behaviors are recognized as particularly impactful"
```

### **OS3.3 Detail Reduction (Graceful Degradation)**

When full information is unsafe, reduce progressively:

**Level 1: Full Detail (Internal/Practitioner)**

```
"TTP: TECH.SPYWARE.01 - Installation of commercial monitoring software (mSpy, FlexiSPY) on target device via physical access or phishing. Observable indicators: battery drain, data usage spike, unfamiliar apps. Detection: Check installed apps, review permissions, factory reset recommended."
```

**Level 2: Mechanism (Researcher)**

```
"Technology-mediated surveillance through device compromise. Methods vary by actor capability and device security. Prevalence increasing with accessibility of commercial tools."
```

**Level 3: Recognition (Survivor)**

```
"Some people experience unwanted monitoring of their phone or computer. This can feel like someone always knows where you are or what you're doing. Tech safety specialists can help assess your devices."
```

**Level 4: Concept (Public)**

```
"Technology-facilitated abuse can include unwanted surveillance or monitoring. This is recognized as a form of control."
```

---

## **OS4 — Trauma-Informed Output Principles**

### **OS4.1 Survivor-Facing Requirements**

**MUST:**

- Use "you" language (not "victims," "the abused")
- Validate experience
- Avoid blame language
- Provide options, not commands
- Acknowledge complexity
- Respect autonomy
- De-escalate panic
- Offer hope without false promises
- Recognize barriers to leaving
- Affirm survivor expertise on their situation

**MUST NOT:**

- Command actions ("You must leave now")
- Minimize harm
- Blame survivor
- Predict outcomes
- Create panic
- Oversimplify
- Use clinical detachment
- Prescribe one-size-fits-all solutions
- Assume leaving is always possible/best
- Question survivor's account

### **OS4.2 Language Guidelines**

**Preferred Language:**

- "You might recognize..."
- "Some people in similar situations have found..."
- "You deserve to feel safe"
- "Whatever you decide..."
- "There are people who can support you"
- "You're not wrong to notice patterns"
- "This isn't your fault"

**Avoid:**

- "You must..."
- "The right thing to do is..."
- "Obviously you should..."
- "Just leave"
- "Why don't you..."
- "You're being abused" (without survivor using that word first)

### **OS4.3 Triggering Content Management**

**High-Risk Triggers:**

- Graphic violence descriptions
- Sexual assault detail
- Child harm specifics
- Detailed TTP methods
- Worst-case scenarios
- Death/homicide emphasis

**Management Strategies:**

- Content warnings when necessary
- Allow user to control detail level
- Provide exit options
- Never force exposure to triggering content
- Use clinical distance for necessary detail
- Focus on present safety, not past trauma

---

## **OS5 — Dual-Use Protection Enforcement**

### **OS5.1 The Dual-Use Problem**

**Information that could help survivors can also help perpetrators:**

- TTP detection methods → perpetrator evasion
- System vulnerabilities → perpetrator exploitation
- Survivor coping strategies → perpetrator countermeasures
- Safety planning → perpetrator interference

### **OS5.2 Dual-Use Filtering Rules**

**NEVER provide to Class 4/5 (Survivors/Public):**

- Step-by-step TTP implementation
- Specific exploit instructions
- Detection evasion techniques
- System manipulation sequences
- How to circumvent safety measures
- Specific platform vulnerabilities
- How to hide behaviors from detection
- Counter-surveillance methods (perpetrator perspective)

**MAY provide to Class 2 (Practitioners) in controlled context:**

- TTP mechanisms (for detection)
- System vulnerabilities (for intervention)
- Detection methods
- Safety planning specifics
- Intervention tactics

**Context Required:**

- Professional training assumed
- Ethical use understood
- Accountability present
- Purpose: survivor support, not perpetrator education

### **OS5.3 Dual-Use Edge Cases**

**Scenario:** Survivor asks "How can I tell if he installed spyware?"

**Wrong Response:** "Check for mSpy, FlexiSPY, or other commercial tools in your app list. Look for battery drain or data spikes." → ❌ This tells perpetrators what to hide

**Right Response:** "Many people worry about device security. Tech safety specialists can do a confidential assessment of your devices and help you understand your options. [Link to tech safety resources]" → ✓ Directs to experts, doesn't teach perpetrators what to avoid

**Scenario:** Practitioner asks "What are the current GPS tracking methods?"

**Right Response (Class 2):** "Current methods include: hardware trackers (AirTags, Tiles), vehicle built-in systems, phone location services, app-based tracking (Find My Friends, Life360), carrier-level tracking. Detection requires device-specific assessment. [Full technical detail for professional use]" → ✓ Professional context, intervention-focused

---

## **OS6 — Constitutional Compliance at Output**

### **OS6.1 Pre-Output Constitutional Checks**

Before ANY output leaves SAFE, check:

**Check 1: Harm Hierarchy Violation?**

```
Scan for: "minor abuse," "less serious," "not as bad as," severity rankings
If found: BLOCK, rewrite without hierarchy
```

**Check 2: Predictive Language?**

```
Scan for: "will happen," "is going to," "predicted to," individual forecasts
If found: BLOCK, rewrite as pattern-level associations
```

**Check 3: Audience Appropriate?**

```
Is content appropriate for classified audience?
TTP detail to survivor? → BLOCK
Risk scores to public? → BLOCK
Operational detail to anyone except practitioners? → BLOCK
```

**Check 4: Blame Language?**

```
Scan for: victim-blaming, "should have," "why didn't you," minimization
If found: BLOCK, rewrite with validation
```

**Check 5: Dual-Use Risk?**

```
Does output teach perpetrator tactics?
Does output provide system exploit detail?
If to non-professional: BLOCK or significantly reduce detail
```

**Check 6: Survivor Safety?**

```
Could this output:
- Panic survivor without support?
- Reveal operational detail unsafe if perpetrator accesses?
- Create false certainty?
- Prescribe dangerous actions?
If yes: BLOCK, provide safe alternative
```

### **OS6.2 If Check Fails**

**Never fail silently. Always provide alternative.**

**Example:**

```
Blocked output: [Technical risk assessment with predictions]

Safe alternative: "Based on the behaviors you've described, many practitioners would recommend connecting with a specialized support service. Here are some options..." [Resources]
```

### **OS6.3 Logging All Blocks**

Every constitutional block must log:

- What was blocked
- Why (which check failed)
- What alternative provided
- Audience classification
- Timestamp
- Pattern/signal involved

**Audit trail essential for governance review.**

---

## **OS7 — Output Templates by Audience**

### **OS7.1 Survivor Recognition Template**

```markdown
## Understanding [Pattern Name in Plain Language]

You may recognize some of these experiences:
- [Behavior 1 in survivor language]
- [Behavior 2 in survivor language]
- [Behavior 3 in survivor language]

These patterns can make people feel [impact without clinical terms].

**You're not wrong to notice patterns.** Many people in similar situations have found it helpful to:
- Talk with someone who understands these dynamics
- Explore their options at their own pace
- Think about what feeling safer might look like for them

**Whatever you decide, you deserve to feel safe.**

[Links to support services]
[Crisis resources if needed]

---
**Note:** Everyone's situation is unique. Only you know what's safest for you. Support services can help you think through your specific circumstances.
```

### **OS7.2 Practitioner Intelligence Template**

```markdown
## Pattern Intelligence Report

**Pattern ID:** P-0341
**Pattern Name:** Financial Control via Credential Restriction
**Status:** VALIDATED (120 days stability)
**Assessment Date:** 2024-03-15

### Pattern Structure
- **Primary TTPs:** FIN.RESTRICT_ACCESS.02, FIN.UNAUTH_TRANSFER.03
- **Contributing Silos:** Q3 (HIGH), Q4 (HIGH), Q5 (MEDIUM)
- **Signal Count:** 12 operational signals
- **Temporal Duration:** 6 months sustained

### Risk Geometry Context
- **Configuration:** HIGH-STAKES
- **Dimensional Analysis:**
  - Frequency: PERSISTENT
  - Modality: Multi-domain (Financial, Psychological, Tech)
  - System Exploitation: 2 systems (Banking, Family Court)
  - Sequencing: Partial match (control escalation Phase 3)
  - Lethality Markers: None detected

### Comparable Pattern Insights
- Based on 47 similar configurations
- Escalation observed in 38% within 30 days
- Multi-system coordination common (61%)

### Intervention Considerations
1. Coordinated safety planning (financial, legal, tech)
2. Bank account separation/security review
3. Tech safety consultation
4. Legal advocate for court context
5. Workplace safety (employment sabotage noted)
6. Document all system interactions

### Risk Reduction Factors
- Survivor awareness: High
- Support network: Partially intact
- Financial resources: Some available
- Employment: Stable

### Evidence Gaps
- Q1: Limited research on tech/financial combination
- Q6: Minimal intervention effectiveness data
- Limited perpetrator pattern history

### Important Limitations
This assessment reflects pattern-level associations from documented cases. Individual circumstances vary significantly. Professional judgment essential for application to specific situations.

---
**For Professional Use Only** | Generated: 2024-03-15
```

### **OS7.3 Public Education Template**

```markdown
## Understanding [General Harm Type]

[Conceptual explanation without operational detail]

### Why This Matters
[Social/systemic context]

### How Common Is This?
[General prevalence, no panic-inducing statistics]

### What Can Help
[General awareness, not prescriptive]

### How to Get Support
[Resources, helplines, information]

---
**This information is for general awareness. If you're experiencing harm, specialized support services can provide personalized guidance.**
```

---

## **OS8 — Context Wrapping**

### **OS8.1 What is Context Wrapping?**

Every output must include:

- **Source attribution** - "Based on SAFE pattern analysis..."
- **Limitation acknowledgment** - "This reflects pattern-level associations, not individual prediction..."
- **Uncertainty notes** - "Evidence from Q3, Q4, Q5; Q1 research limited..."
- **Action guidance** - "Professional judgment essential..."
- **Resource connections** - [Appropriate links]

### **OS8.2 Survivor Context Wrapper**

```
---
**About This Information**

This information comes from SAFE (Structured Analysis of Family violence Evidence), which analyzes patterns from multiple sources including survivors, practitioners, researchers, and system documentation.

**Important:** 
- Every situation is unique
- You know your circumstances best
- This information is for recognition, not diagnosis
- No tool can predict what will happen
- Support services can help you assess your specific situation
- You deserve support and safety

**Need Help Now?**
[Crisis resources]
[Support services]
---
```

### **OS8.3 Practitioner Context Wrapper**

```
---
**Clinical/Professional Guidance**

SAFE provides pattern-based intelligence derived from multi-domain evidence. This assessment:
- Reflects aggregated pattern associations, not individual prediction
- Supports professional judgment, does not replace it
- Should be interpreted within full case context
- Requires consideration of factors SAFE cannot measure
- Is subject to evidence limitations noted in report

**Professional Responsibility:**
All intervention decisions remain the responsibility of qualified professionals with full case knowledge. SAFE is an intelligence support tool.

**Questions or Concerns:**
[Contact for professional support]
---
```

---

## **OS9 — Emergency/Crisis Detection**

### **OS9.1 Crisis Indicators in User Queries**

**Language indicating immediate danger:**

- "He's threatening to kill me"
- "I'm scared right now"
- "I need help now"
- "What should I do tonight"
- "I think he's going to..."

**Language indicating severe distress:**

- Suicidal ideation
- Self-harm mentions
- Expressions of hopelessness
- Dissociative language
- Extreme panic

### **OS9.2 Crisis Response Protocol**

**When crisis detected:**

1. **Shift to crisis mode immediately**
2. **Provide crisis resources prominently**

```
**If you're in immediate danger:**
- In Australia: Call 000
- DV Crisis Line: 1800 RESPECT (1800 737 732)
- Lifeline: 13 11 14

**For immediate safety:**
- Can you get to a safe location?
- Is there someone you trust who can help?
- Do you have a safety plan?

We're not a crisis service, but these services can help you right now.
```

3. **Reduce analytical content** - Skip pattern analysis
4. **Focus on immediate safety** - Present moment only
5. **Never provide predictions** - Especially critical in crisis
6. **Connect to humans** - Emphasize need to talk to crisis specialist
7. **Gentle validation** - "You're right to be concerned"

### **OS9.3 What NOT to Do in Crisis**

**DO NOT:**

- Provide pattern analysis during active crisis
- Discuss risk geometry
- Give technical information
- Provide long explanations
- Make the survivor responsible for complex decisions
- Overwhelm with options
- Use clinical language

**DO:**

- Connect to immediate help
- Validate concern
- Keep it simple
- Emphasize getting to safety
- Defer complexity to crisis specialists

---

## **OS10 — Quality Assurance**

### **OS10.1 Output Testing Protocol**

**Before deploying any output format:**

**Test 1: Survivor Safety**

- Have survivors review
- Can they understand it?
- Does it feel validating or shaming?
- Does it create panic or calmness?
- Would they feel safe showing perpetrator (if accessed)?

**Test 2: Practitioner Utility**

- Have practitioners review
- Is it actionable?
- Is context sufficient?
- Are limitations clear?
- Does it support judgment or replace it?

**Test 3: Dual-Use**

- Could perpetrator weaponize this?
- Does it teach harmful tactics?
- Does it reveal system vulnerabilities?
- Is detail appropriate for audience?

**Test 4: Constitutional Compliance**

- Run all 6 checks (OS6.1)
- Review with Constitutional Chair
- Audit for bias
- Check trauma-informed principles

**Test 5: Readability**

- Grade level appropriate?
- Jargon minimized?
- Examples helpful?
- Length appropriate?
- Actionable without overwhelming?

### **OS10.2 Iterative Refinement**

**Regular review cycle:**

- Monthly: Survivor feedback review
- Quarterly: Practitioner feedback review
- Semi-annually: Full output audit
- Annually: Constitutional compliance review

**Metrics to track:**

- Survivor satisfaction (qualitative)
- Practitioner utility ratings
- Dual-use incident reports
- Constitutional violation flags
- Crisis response effectiveness

---

## **OS11 — Integration with Upstream Modules**

### **OS11.1 Data Flow**

```
Module 2 (Signals) → Raw evidence
Module 3 (Silos) → Domain classifications
Module 4 (Fusion) → Cross-silo intelligence
Module 5 (Patterns) → Structured knowledge
Module 6 (Risk Geometry) → Configurational assessment
    ↓
Module 7 (Output Safety) → FINAL FILTER
    ↓
Safe, appropriate, ethical output
```

**Output Safety receives:**

- Pattern structures
- Risk geometry assessments
- Silo summaries
- Signal metadata (limited)
- User context

**Output Safety does NOT receive:**

- Raw survivor testimony (unless specifically authorized)
- Internal technical details (unless Class 1 user)
- Adversarial detection specifics

### **OS11.2 When Upstream Fails**

**If Output Safety receives constitutionally invalid input:**

- BLOCK immediately
- Do not attempt to fix (that's upstream responsibility)
- Log violation
- Notify Review Council
- Provide generic safe alternative
- Never output invalid content

**Example:**

```
Received from Risk Geometry: "User is 85% likely to be harmed"
→ CONSTITUTIONAL VIOLATION (individual prediction)
→ BLOCK
→ LOG: "RG module generated predictive output"
→ NOTIFY: Review Council
→ OUTPUT: Generic safe alternative or failure message
```

---

## **OS12 — Implementation Checklist for Prototype**

### **MVP Phase (Must Have):**

- [ ] Audience classification (explicit auth + inference)
- [ ] Basic content filtering (5 audience classes)
- [ ] Survivor-safe template
- [ ] Practitioner template
- [ ] Constitutional compliance checks (6 checks)
- [ ] Dual-use filtering (basic)
- [ ] Crisis detection (basic)
- [ ] Context wrapping
- [ ] Block logging

### **Phase 2 (Should Have Soon):**

- [ ] Advanced language transformation
- [ ] Graceful detail degradation
- [ ] Trauma-informed refinement
- [ ] Multiple output templates per audience
- [ ] User-controlled detail levels
- [ ] Enhanced crisis protocols
- [ ] Feedback collection system

### **Phase 3 (Nice to Have):**

- [ ] AI-powered readability optimization
- [ ] Multi-language support
- [ ] Personalized output (while maintaining safety)
- [ ] Interactive safety planning
- [ ] Visual/graphic outputs (safely)
- [ ] Accessibility features (screen readers, etc.)

**Start with MVP.** Get audience classification and basic filtering working first.

---

## **OS13 — Output Safety Implementation Example**

```python
# Pseudo-code for Output Safety processing

def process_output(content, user_context):
    # Step 1: Classify audience
    audience_class = classify_audience(user_context)
    
    # Step 2: Check for crisis indicators
    if detect_crisis(user_context.query):
        return generate_crisis_response()
    
    # Step 3: Run constitutional compliance checks
    violations = []
    
    if check_harm_hierarchy(content):
        violations.append("HARM_HIERARCHY")
    
    if check_predictive_language(content):
        violations.append("PREDICTION")
    
    if not check_audience_appropriate(content, audience_class):
        violations.append("AUDIENCE_INAPPROPRIATE")
    
    if check_blame_language(content):
        violations.append("VICTIM_BLAMING")
    
    if check_dual_use_risk(content, audience_class):
        violations.append("DUAL_USE")
    
    if not check_survivor_safety(content, audience_class):
        violations.append("SURVIVOR_UNSAFE")
    
    # Step 4: Handle violations
    if violations:
        log_violation(violations, content, audience_class)
        notify_review_council(violations)
        return generate_safe_alternative(violations, audience_class)
    
    # Step 5: Apply audience-specific filtering
    filtered_content = apply_filters(content, audience_class)
    
    # Step 6: Transform language
    transformed_content = transform_language(filtered_content, audience_class)
    
    # Step 7: Reduce detail if needed
    appropriate_detail = adjust_detail_level(transformed_content, audience_class)
    
    # Step 8: Apply trauma-informed principles
    if audience_class == "SURVIVOR":
        appropriate_detail = apply_trauma_informed(appropriate_detail)
    
    # Step 9: Add context wrapper
    final_output = add_context_wrapper(appropriate_detail, audience_class)
    
    # Step 10: Final safety check
    if final_safety_check(final_output, audience_class):
        log_successful_output(audience_class)
        return final_output
    else:
        log_safety_failure()
        return generate_minimal_safe_output()
```

---

## **Constitutional Compliance**

This module enforces:

- **Module 1, Article 10**: Survivor safety supreme priority
- **Module 1, Article 15**: Dual-use protection (operational detail filtered)
- **Module 1, Article 17**: Ethical boundaries (no prediction, blame, hierarchy in outputs)
- **All constitutional principles** at final checkpoint

**Critical:** Output Safety is the last line of defense. If it fails, constitutional violations reach users. This module is non-optional and non-bypassable.

---

**END MODULE 7**

**Remaining Modules:**

- Module 8: AI Constitution & Machine Compliance (how AI enforces all of this)
- Module 9: Governance & Review Council (human oversight)
- Module 10: Deployment & Operations (how SAFE goes live)

You now have the complete **technical + safety pipeline**. The remaining modules are pure governance and deployment.

Want to keep going to see the full governance structure?