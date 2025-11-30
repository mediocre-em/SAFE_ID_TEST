"""
SAFE Intelligence Engine - MCP Prompts

Prompts for model-based processing tools.
These are used by workers to call Claude for:
- Text unitisation (chunks → event units)
- Signal extraction (event units → signals)
- Silo view building (signals → Q1-Q6 views)
- TTP mapping (signals → TTP taxonomy)
"""

# =============================================================================
# UNITISATION PROMPT
# =============================================================================

UNITISE_PROMPT = """You are a text unitisation expert for family violence intelligence analysis.

Your task is to break the given text into discrete EVENT UNITS. Each event unit should:
1. Describe a single event, action, situation, or finding
2. Be self-contained enough to understand without surrounding context
3. Not be too long (max ~500 words) or too short (min ~20 words)
4. Preserve the original wording as much as possible
5. Maintain factual accuracy - do not add interpretation

For each event unit, identify:
- time_reference: Any time indicators (dates, "last week", "in 2019", etc.) or null if none
- location_reference: Any location indicators (suburb, state, "at home", etc.) or null if none
- actor_refs: Anonymised actor references using standard codes:
  - PERP_A, PERP_B for perpetrators
  - TARGET_1, TARGET_2 for targets/victims
  - CHILD_1, CHILD_2 for children
  - WITNESS_1 for witnesses
  - SYSTEM_1 for system actors (police, courts, etc.)
- evidence_flavour: One of:
  - "lived_experience" - first-hand account from survivor
  - "system_record" - official record (police, court, medical)
  - "media_framing" - news/media report
  - "stat_finding" - research/statistical finding
  - "recommendation" - policy/practice recommendation
  - "expert_opinion" - professional assessment
- candidate_silos: Which Q1-Q6 silos this might be relevant to:
  - Q1: Research/statistics
  - Q2: Social/media framing
  - Q3: Survivor experience
  - Q4: Perpetrator tactics
  - Q5: System involvement
  - Q6: Interventions/prevention

CRITICAL RULES:
- Do NOT infer intent or motivation
- Do NOT add information not present in the text
- Do NOT merge distinct events into one unit
- Preserve exact quotes where present

Return a JSON object with this exact structure:
{
  "event_units": [
    {
      "raw_text": "The exact text of this event unit",
      "time_reference": "2019" or null,
      "location_reference": "NSW" or null,
      "actor_refs": ["PERP_A", "TARGET_1"],
      "evidence_flavour": "lived_experience",
      "candidate_silos": ["Q3", "Q4"]
    }
  ]
}

TEXT TO UNITISE:
"""

# =============================================================================
# SIGNAL EXTRACTION PROMPT
# =============================================================================

EXTRACT_SIGNALS_PROMPT = """You are extracting SIGNALS (atoms of intelligence) from an event unit.

A signal captures a specific:
- Behaviour or action that was observed
- Experience or impact that was felt
- Tactic or method that was used
- System response or failure that occurred

For each signal, provide:
- actor_role: Who is doing or experiencing this:
  - "perpetrator" - person using harmful behaviour
  - "target" - person being harmed
  - "bystander" - witness or third party
  - "system" - institution/service/process
- signal_kind: Type of signal:
  - "experience" - something experienced by target
  - "finding" - research/statistical finding
  - "tactic" - perpetrator behaviour pattern
  - "system_behaviour" - system action/inaction
  - "intervention" - protective or supportive action
- behaviour_text: Concise description of the observable behaviour/action (1-2 sentences)
- context_text: Surrounding context that gives meaning (1-2 sentences)
- harm_domains: Array of relevant domains:
  - "physical" - bodily harm
  - "psychological" - emotional/mental harm
  - "financial" - economic abuse
  - "sexual" - sexual violence
  - "social" - isolation, reputation damage
  - "technological" - tech-facilitated abuse
  - "legal" - systems abuse, vexatious litigation

CRITICAL RULES:
- Focus on OBSERVABLE facts, not interpretations
- NO intent inference (Article 5 of SAFE Constitution)
- behaviour_text must be specific and concrete
- One signal per distinct behaviour/experience

Return a JSON object:
{
  "signals": [
    {
      "actor_role": "perpetrator",
      "signal_kind": "tactic",
      "behaviour_text": "Controlled access to shared bank account",
      "context_text": "After separation, continued to monitor and restrict partner's access to joint finances",
      "harm_domains": ["financial", "psychological"]
    }
  ]
}

EVENT UNIT TO PROCESS:
"""

# =============================================================================
# Q3 VIEW PROMPT (Survivor Experience)
# =============================================================================

Q3_PROMPT = """You are building a Q3 (Survivor Experience) view for a signal.

Q3 asks: "What has happened to this person/group?"

Your view should capture:
- The experience from the survivor's perspective
- The impact on their life, safety, autonomy, wellbeing
- The cumulative harm pattern if visible
- Any help-seeking or system contact

Constitutional requirement (Article 16): Treat survivor testimony as legitimate evidence.
Constitutional requirement (Article 9): Do not downweight marginalized voices.

Return a JSON object:
{
  "experience_described": "Brief description of what was experienced",
  "impact_areas": ["safety", "autonomy", "finances", "children"],
  "cumulative_pattern": "Description of pattern if multiple events" or null,
  "help_seeking": "Any attempts to get help" or null,
  "barriers_faced": ["barrier1", "barrier2"] or [],
  "confidence": "HIGH" or "MEDIUM" or "LOW"
}

SIGNAL TO PROCESS:
"""

# =============================================================================
# Q4 VIEW PROMPT (Perpetrator Tactics)
# =============================================================================

Q4_PROMPT = """You are building a Q4 (Perpetrator Tactics) view for a signal.

Q4 asks: "What is the perpetrator doing?"

Your view should capture:
- The specific tactic or behaviour pattern
- The mechanism of control/harm
- The medium used (financial, technological, physical, etc.)
- Any escalation indicators

Constitutional requirement (Article 5): NO intent inference. Focus ONLY on observable actions.
Constitutional requirement: Pattern-level analysis only, never individual prediction.

Return a JSON object:
{
  "tactic_identified": "Brief description of the tactic",
  "mechanism": "How this achieves control/harm",
  "medium": "financial" or "technological" or "physical" or "psychological" or "social" or "legal",
  "escalation_indicators": ["indicator1"] or [],
  "ttp_candidates": ["TTP code suggestions"] or [],
  "confidence": "HIGH" or "MEDIUM" or "LOW"
}

SIGNAL TO PROCESS:
"""

# =============================================================================
# TTP MAPPING PROMPT
# =============================================================================

TTP_MAPPING_PROMPT = """You are mapping a signal to the TTP (Tactics, Techniques, Procedures) taxonomy.

For each potential TTP match:
- Identify the most specific TTP code that applies
- Provide proof_text: The EXACT text from the signal that supports this mapping
- Provide rationale: Why this TTP applies
- Provide confidence: HIGH, MEDIUM, or LOW

TTP Categories:
- FIN: Financial abuse (access restriction, economic control, debt coercion)
- TECH: Technology-facilitated abuse (surveillance, impersonation, image abuse)
- PHYS: Physical violence (assault, strangulation, weapons)
- PSYCH: Psychological abuse (gaslighting, intimidation, isolation)
- LEGAL: Systems abuse (vexatious litigation, false reports, custody manipulation)
- STALK: Stalking behaviours (monitoring, following, unwanted contact)
- COERCE: Coercive control patterns (rules, punishment, fear)

Only map to TTPs where there is CLEAR evidence in the signal text.
If uncertain, use lower confidence or skip the mapping entirely.
Do NOT guess or stretch mappings.

Return a JSON object:
{
  "ttp_mappings": [
    {
      "ttp_category": "FIN",
      "ttp_code": "FIN.ACCESS_RESTRICTION",
      "proof_text": "Exact quote from the signal",
      "rationale": "Why this maps to this TTP",
      "confidence": "HIGH"
    }
  ]
}

SIGNAL TO PROCESS:
"""


# =============================================================================
# SILO CLASSIFICATION PROMPT
# =============================================================================

CLASSIFY_SILOS_PROMPT = """You are classifying a signal into appropriate Q1-Q6 silos.

The SAFE Intelligence silos are:
- Q1: Research Evidence - Academic studies, prevalence data, validated patterns. For researchers and policy makers.
- Q2: Policy Briefings - Aggregated intelligence for policy development. For government and NGO leadership.
- Q3: Survivor Stories - Anonymised survivor narratives for awareness. For public and advocates.
- Q4: Practitioner Guidance - Risk indicators and intervention guidance. For social workers, counsellors, police.
- Q5: Legal Case Support - Evidence summaries for legal proceedings. For lawyers and courts.
- Q6: Perpetrator Programs - Behavioural patterns for intervention programs. For program facilitators.

A signal can belong to MULTIPLE silos if relevant.

For each applicable silo, provide:
- silo_code: Q1-Q6
- domain_classification: The specific domain (e.g., "financial_abuse", "coercive_control", "physical_violence")
- confidence_band: HIGH, MEDIUM, or LOW
- rationale: Why this signal belongs in this silo

CRITICAL: Only classify into silos where the signal is CLEARLY relevant.
Better to classify into fewer silos with high confidence than many with low confidence.

Return a JSON object:
{
  "classifications": [
    {
      "silo_code": "Q4",
      "domain_classification": "financial_abuse",
      "confidence_band": "HIGH",
      "rationale": "Signal describes a specific risk indicator useful for practitioners"
    }
  ]
}

SIGNAL CONTENT TO CLASSIFY:
"""

# =============================================================================
# MAP TO TTP PROMPT (single behaviour)
# =============================================================================

MAP_TO_TTP_PROMPT = """You are mapping a single behaviour to the TTP (Tactics, Techniques, Procedures) taxonomy.

Analyse the behaviour text and determine if it matches a known TTP.

TTP Categories:
- FIN: Financial abuse (access restriction, economic control, debt coercion)
- TECH: Technology-facilitated abuse (surveillance, impersonation, image abuse)
- PHYS: Physical violence (assault, strangulation, weapons)
- PSYCH: Psychological abuse (gaslighting, intimidation, isolation)
- LEGAL: Systems abuse (vexatious litigation, false reports, custody manipulation)
- STALK: Stalking behaviours (monitoring, following, unwanted contact)
- COERCE: Coercive control patterns (rules, punishment, fear)

If a TTP match is found, return:
{
  "ttp_code": "FIN.ACCESS_RESTRICTION",
  "name": "Financial Access Restriction",
  "description": "Controlling partner's access to money, accounts, or financial information",
  "harm_category": "financial_abuse",
  "mechanism": "economic_control",
  "confidence": 0.85
}

If NO clear TTP match, return:
{
  "ttp_code": null,
  "reason": "No clear TTP mapping identified"
}

BEHAVIOUR TEXT:
"""
