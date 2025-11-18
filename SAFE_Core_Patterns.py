"""
SAFE Core Harm Patterns
15-20 most common interpersonal harm patterns for case law detection
"""

from SAFE_Harm_Pattern_Schema_v1 import *
from datetime import datetime

# Import example patterns (GPS tracking, Gaslighting, Strangulation already defined)
from SAFE_Example_Patterns import gps_tracking, gaslighting, strangulation


# =============================================================================
# PATTERN 1: PHYSICAL ASSAULT
# =============================================================================

physical_assault = create_harm_pattern(
    id="SAFE-HP-0003",
    name="Physical Assault and Violence",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.FORCE,

    aliases=["Physical violence", "Assault", "Battery", "Physical abuse", "Beating"],

    summary="Perpetrator uses physical force to cause harm, pain, or injury to target",

    description="""
    Physical assault encompasses any intentional use of physical force to cause harm.
    This includes hitting, punching, kicking, pushing, slapping, hair pulling, burning,
    weapon use, and other forms of physical violence. Physical assault often escalates
    in frequency and severity over time.
    """,

    domains=[HarmDomain.PHYSICAL, HarmDomain.PSYCHOLOGICAL],
    vector="Face-to-face physical contact",
    objective="Punish, control, intimidate, cause pain",

    lifecycle_phases=[
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ESCALATION,
        LifecyclePhase.CRISIS
    ],
    typical_emergence=LifecyclePhase.ENFORCEMENT,
    escalation_indicator=True,
    gateway_pattern=True,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=True,
    lethality_multiplier=3.5,

    primary_impacts=["Physical injury", "Fear", "Loss of safety", "Pain"],
    secondary_impacts=["Medical costs", "Loss of work", "Disability"],
    psychological_impact=["PTSD", "Fear", "Hypervigilance", "Depression"],

    visibility=Visibility.OVERT,
    observability="Medium to High - often leaves visible injuries",
    victim_awareness="High",

    keywords=[
        "assault", "hit", "punch", "kick", "slap", "beat", "strike", "violence",
        "physical", "injury", "bruise", "wound", "bleeding", "fracture", "broken",
        "attack", "shove", "push", "grab", "threw", "weapon", "harm", "hurt"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD,
        RelationshipType.FAMILY_ELDER_ABUSE
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Hitting, punching, slapping during arguments",
                "Pushing or shoving",
                "Hair pulling, scratching",
                "Use of objects as weapons",
                "Restraining or preventing from leaving"
            ],
            power_dynamic="Direct physical domination and control",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.OVERT,
            legal_recognition=LegalRecognition.EXPLICIT,
            legal_framework=["Crimes Act - Assault provisions", "DV legislation"],
            escalation_risk=0.8,
            intervention_actors=["Police", "Medical services", "DV services"],
            intervention_leverage={
                LifecyclePhase.ENFORCEMENT: InterventionLeverage.HIGH,
                LifecyclePhase.ESCALATION: InterventionLeverage.CRITICAL
            }
        )
    ],

    evidence_sources={
        "legal": ["Extensive Australian case law", "Assault legislation"],
        "medical": ["Emergency department records", "Injury documentation"],
        "research": ["AIC violence statistics", "DV research"]
    },
    confidence_score=0.95,

    escalates_to=[
        EscalationPath(
            from_pattern_id="SAFE-HP-0003",
            to_pattern_id="SAFE-HP-0004",  # Strangulation
            probability=0.4,
            typical_timeframe="Months to years",
            triggering_factors=["Separation threat", "Escalating control needs"],
            warning_signs=["Increased frequency", "Increased severity", "Neck grabbing"],
            intervention_opportunities=["Medical contact", "Police intervention"],
            evidence_sources=["DV escalation research"]
        )
    ],

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 2: SEXUAL VIOLENCE
# =============================================================================

sexual_violence = create_harm_pattern(
    id="SAFE-HP-0005",
    name="Sexual Violence and Coercion",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.FORCE,

    aliases=["Sexual assault", "Rape", "Sexual abuse", "Sexual coercion"],

    summary="Perpetrator forces or coerces target into unwanted sexual activity",

    description="""
    Sexual violence includes rape, sexual assault, coerced sexual acts, reproductive
    coercion, and any sexual activity without consent. In intimate relationships, this
    often involves marital rape, coerced sex after arguments, or sexual acts as 'proof'
    of reconciliation. May involve physical force, threats, or psychological coercion.
    """,

    domains=[HarmDomain.SEXUAL, HarmDomain.PHYSICAL, HarmDomain.PSYCHOLOGICAL],
    vector="Physical contact, coercion, force",
    objective="Sexual gratification, humiliation, control, punishment",

    lifecycle_phases=[
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ESCALATION,
        LifecyclePhase.ENTRAPMENT
    ],
    typical_emergence=LifecyclePhase.ENFORCEMENT,
    escalation_indicator=True,

    base_severity=HarmSeverity.CRITICAL,
    lethality_indicator=True,
    lethality_multiplier=4.0,

    primary_impacts=["Severe trauma", "Physical injury", "Pregnancy risk", "STI risk"],
    psychological_impact=["PTSD", "Depression", "Dissociation", "Sexual dysfunction"],

    visibility=Visibility.HIDDEN,
    observability="Low - usually private, often no visible injuries",
    victim_awareness="High but often not disclosed",

    keywords=[
        "sexual assault", "rape", "sexual violence", "forced sex", "coerced",
        "sexual abuse", "unwanted sexual", "consent", "marital rape",
        "sexual coercion", "reproductive coercion", "sexual", "intercourse"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD,
        RelationshipType.INSTITUTIONAL_CARE
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Forced sexual activity",
                "Coerced sex after violence",
                "Marital rape",
                "Reproductive coercion",
                "Sexual humiliation"
            ],
            power_dynamic="Sexual domination and control over body autonomy",
            harm_severity=HarmSeverity.CRITICAL,
            detectability=Visibility.HIDDEN,
            legal_recognition=LegalRecognition.EXPLICIT,
            legal_framework=["Crimes Act - Sexual assault provisions", "Consent laws"],
            escalation_risk=0.7,
            intervention_actors=["Sexual assault services", "Police", "Medical", "Crisis counseling"],
            intervention_leverage={
                LifecyclePhase.ENFORCEMENT: InterventionLeverage.CRITICAL,
                LifecyclePhase.ESCALATION: InterventionLeverage.CRITICAL
            },
            systemic_barriers=[
                "Marital rape often not recognized historically",
                "High barriers to disclosure",
                "Difficult to prove",
                "Victim blame"
            ]
        )
    ],

    evidence_sources={
        "legal": ["Sexual assault case law", "Marital rape legislation reform"],
        "medical": ["Sexual assault forensic examination protocols"],
        "research": ["Sexual violence in IPV research", "AIC data"]
    },
    confidence_score=0.9,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 3: FINANCIAL CONTROL
# =============================================================================

financial_control = create_harm_pattern(
    id="SAFE-HP-0006",
    name="Financial Control and Economic Abuse",
    mode=HarmMode.EXPLOITATION,
    mechanism=HarmMechanism.WITHHOLDING,

    aliases=["Economic abuse", "Financial abuse", "Financial control", "Economic coercion"],

    summary="Perpetrator controls target's access to economic resources to enforce dependence",

    description="""
    Financial control involves controlling the target's access to money, employment,
    credit, and economic resources. This creates economic dependence and prevents
    the target from leaving the relationship. Common patterns include:
    - Controlling all money and providing minimal 'allowance'
    - Preventing employment or sabotaging job
    - Running up debt in target's name
    - Stealing money or assets
    - Refusing to contribute to household expenses
    """,

    domains=[HarmDomain.FINANCIAL, HarmDomain.PSYCHOLOGICAL],
    vector="Control of economic resources, employment sabotage",
    objective="Create dependence, prevent escape, exploit resources",

    lifecycle_phases=[
        LifecyclePhase.CONDITIONING,
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ENTRAPMENT
    ],
    typical_emergence=LifecyclePhase.CONDITIONING,
    escalation_indicator=False,
    gateway_pattern=False,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=False,
    lethality_multiplier=1.3,  # Prevents escape, increasing overall risk

    primary_impacts=["Economic dependence", "Inability to leave", "Poverty", "Debt"],
    secondary_impacts=["Loss of housing", "Children's wellbeing", "Credit damage"],
    psychological_impact=["Helplessness", "Stress", "Anxiety", "Loss of autonomy"],

    visibility=Visibility.COVERT,
    observability="Low to Medium - may appear as 'traditional' financial arrangements",
    victim_awareness="Sometimes - may be normalized or gradual",

    keywords=[
        "financial control", "money", "financial abuse", "economic abuse",
        "allowance", "bank account", "employment", "job", "credit", "debt",
        "prevented from working", "financial", "economic", "funds", "assets"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_ELDER_ABUSE,
        RelationshipType.FAMILY_PARENT_CHILD
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Controlling all bank accounts and money",
                "Providing minimal allowance with accountability demands",
                "Preventing or sabotaging employment",
                "Running up debt in target's name",
                "Refusing access to joint accounts",
                "Stealing benefits or wages"
            ],
            power_dynamic="Economic dependence prevents escape",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.COVERT,
            legal_recognition=LegalRecognition.EMERGING,
            legal_framework=[
                "Family law property provisions",
                "Theft and fraud offenses",
                "Coercive control legislation (where applicable)"
            ],
            escalation_risk=0.5,
            intervention_actors=[
                "Financial counseling services",
                "DV services",
                "Legal aid",
                "Centrelink social workers"
            ],
            intervention_leverage={
                LifecyclePhase.CONDITIONING: InterventionLeverage.MEDIUM,
                LifecyclePhase.ENTRAPMENT: InterventionLeverage.HIGH
            },
            systemic_barriers=[
                "Often framed as 'traditional' gender roles",
                "Difficult to detect from outside",
                "Limited legal remedies",
                "Requires financial resources to escape"
            ]
        )
    ],

    evidence_sources={
        "research": ["Economic abuse research", "Good Shepherd microfinance"],
        "legal": ["Family court cases", "Fraud and theft cases"],
        "survivor": ["DV service documentation", "Financial counseling records"]
    },
    confidence_score=0.85,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 4: SOCIAL ISOLATION
# =============================================================================

social_isolation = create_harm_pattern(
    id="SAFE-HP-0007",
    name="Social Isolation",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.WITHHOLDING,

    aliases=["Isolation", "Social control", "Cutting off support"],

    summary="Perpetrator systematically separates target from family, friends, and support networks",

    description="""
    Social isolation involves cutting the target off from external relationships and
    support. This is achieved through:
    - Criticizing or creating conflict with target's family/friends
    - Monitoring or preventing contact
    - Moving to remote location
    - Creating scenes when target tries to socialize
    - Demanding all time and attention
    - Framing isolation as 'us against the world' romance
    """,

    domains=[HarmDomain.SOCIAL, HarmDomain.PSYCHOLOGICAL],
    vector="Relationship control, manufactured conflicts, geographic isolation",
    objective="Eliminate support, increase dependence, prevent help-seeking",

    lifecycle_phases=[
        LifecyclePhase.CONDITIONING,
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ENTRAPMENT
    ],
    typical_emergence=LifecyclePhase.CONDITIONING,
    escalation_indicator=True,
    gateway_pattern=True,

    base_severity=HarmSeverity.MEDIUM,
    lethality_indicator=True,
    lethality_multiplier=2.0,  # Isolation prevents help-seeking, increases risk

    primary_impacts=["Loss of support network", "Social dependence", "Loneliness"],
    secondary_impacts=["Inability to get help", "Loss of external reality check"],
    psychological_impact=["Depression", "Anxiety", "Dependence", "Distorted reality"],

    visibility=Visibility.COVERT,
    observability="Low - appears as relationship preference or circumstances",
    victim_awareness="Low to Medium - often gradual and rationalized",

    keywords=[
        "isolated", "isolation", "cut off", "no contact", "friends", "family",
        "alone", "prevented from seeing", "controlled contact", "social",
        "support network", "separated from", "moved away", "remote"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_ELDER_ABUSE,
        RelationshipType.INSTITUTIONAL_CARE
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Criticizing family and friends until contact ceases",
                "Creating conflict or scenes when target socializes",
                "Moving to isolated location",
                "Monitoring or preventing phone/email contact",
                "Demanding account of all time spent",
                "Framing as 'we only need each other'"
            ],
            power_dynamic="Elimination of alternative perspectives and support",
            harm_severity=HarmSeverity.MEDIUM,
            detectability=Visibility.COVERT,
            legal_recognition=LegalRecognition.IMPLIED,
            legal_framework=["Coercive control provisions (where applicable)"],
            escalation_risk=0.75,
            intervention_actors=[
                "Family and friends (if still in contact)",
                "DV services",
                "Community connections"
            ],
            intervention_leverage={
                LifecyclePhase.CONDITIONING: InterventionLeverage.HIGH,
                LifecyclePhase.ENTRAPMENT: InterventionLeverage.MEDIUM
            },
            systemic_barriers=[
                "Friends and family may give up trying to help",
                "Appears as relationship choice",
                "Target defends perpetrator to others"
            ]
        )
    ],

    evidence_sources={
        "research": ["Coercive control research", "IPV isolation patterns"],
        "legal": ["Documented in DV cases", "Coercive control frameworks"],
        "survivor": ["Common survivor testimony"]
    },
    confidence_score=0.9,

    co_occurs_with=["SAFE-HP-0002", "SAFE-HP-0006"],  # Gaslighting, Financial control

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 5: STALKERWARE / SPYWARE
# =============================================================================

stalkerware = create_harm_pattern(
    id="SAFE-HP-0008",
    name="Stalkerware and Spyware Installation",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Spyware", "Monitoring software", "Stalkerware", "Phone surveillance"],

    summary="Perpetrator installs covert surveillance software on target's devices to monitor all activity",

    description="""
    Stalkerware involves installing software on the target's phone or computer that
    secretly monitors calls, texts, emails, location, photos, social media, and browsing.
    Unlike legitimate tracking apps, stalkerware runs hidden and sends data to the
    perpetrator without the target's knowledge. Common apps include mSpy, FlexiSpy,
    and others marketed as 'catch a cheating spouse' tools.
    """,

    domains=[HarmDomain.TECHNOLOGICAL, HarmDomain.PSYCHOLOGICAL],
    vector="Covert software installation on digital devices",
    objective="Total surveillance, control, evidence gathering, intimidation",

    lifecycle_phases=[
        LifecyclePhase.CONDITIONING,
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ESCALATION,
        LifecyclePhase.SEPARATION
    ],
    typical_emergence=LifecyclePhase.CONDITIONING,
    escalation_indicator=True,
    gateway_pattern=True,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=True,
    lethality_multiplier=2.0,

    primary_impacts=["Total privacy invasion", "Loss of safety", "Inability to seek help"],
    secondary_impacts=["Can't contact DV services safely", "Stalking facilitation"],
    psychological_impact=["Paranoia", "Hypervigilance", "PTSD", "Loss of autonomy"],

    visibility=Visibility.HIDDEN,
    observability="Very low - designed to be undetectable",
    victim_awareness="Rarely - perpetrator demonstrates knowledge but source unclear",

    keywords=[
        "spyware", "stalkerware", "monitoring", "surveillance", "mspy", "flexispy",
        "phone monitoring", "installed software", "tracking app", "spy app",
        "monitored", "intercepted", "surveillance software"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Installing mSpy, FlexiSpy, or similar apps",
                "Reading all texts and emails",
                "Listening to phone calls",
                "Tracking location continuously",
                "Accessing photos and social media",
                "Confronting with information from surveillance"
            ],
            power_dynamic="Total surveillance state, no privacy",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.HIDDEN,
            legal_recognition=LegalRecognition.PARTIAL,
            legal_framework=[
                "Surveillance Devices Acts",
                "Privacy legislation",
                "Stalking and intimidation offenses"
            ],
            escalation_risk=0.85,
            intervention_actors=[
                "Technology safety specialists",
                "WESNET, Safety Net",
                "Device forensics",
                "Police cyber crime units"
            ],
            intervention_leverage={
                LifecyclePhase.CONDITIONING: InterventionLeverage.HIGH,
                LifecyclePhase.SEPARATION: InterventionLeverage.CRITICAL
            },
            documentation_requirements="Device forensic analysis",
            systemic_barriers=[
                "Very difficult to detect",
                "Requires technical expertise",
                "Apps marketed as legitimate",
                "Removal alerts perpetrator"
            ]
        )
    ],

    platforms=["mSpy", "FlexiSpy", "Spyzie", "Highster Mobile", "Android", "iOS"],

    technical_requirements=["Physical access to device", "Device unlock code"],

    technical_mitigations=[
        "Factory reset device",
        "Forensic scan for spyware",
        "Use separate safe device",
        "Change all passwords"
    ],

    evidence_sources={
        "research": ["Coalition Against Stalkerware", "WESNET research"],
        "legal": ["Surveillance device cases", "Stalking prosecutions"],
        "technical": ["Security research on stalkerware apps"]
    },
    confidence_score=0.9,

    co_occurs_with=["SAFE-HP-0001", "SAFE-HP-0009", "SAFE-HP-0010"],

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 6: SMART HOME CONTROL
# =============================================================================

smart_home_control = create_harm_pattern(
    id="SAFE-HP-0009",
    name="Smart Home Technology Abuse",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["IoT abuse", "Smart home abuse", "Connected device abuse"],

    summary="Perpetrator uses smart home devices (thermostats, locks, cameras, speakers) to harass, monitor, and control target",

    description="""
    Smart home abuse involves using IoT devices to harass and control. Examples include:
    - Remotely adjusting thermostats to uncomfortable temperatures
    - Locking/unlocking smart locks to trap or monitor entry
    - Using smart speakers to listen or broadcast messages
    - Controlling lights to harass or frighten
    - Accessing security cameras to monitor movements
    - Remotely controlling appliances
    """,

    domains=[HarmDomain.TECHNOLOGICAL, HarmDomain.PSYCHOLOGICAL, HarmDomain.ENVIRONMENTAL],
    vector="Remote control of IoT devices",
    objective="Harass, intimidate, monitor, demonstrate control",

    lifecycle_phases=[
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ESCALATION,
        LifecyclePhase.SEPARATION
    ],
    typical_emergence=LifecyclePhase.ENFORCEMENT,
    escalation_indicator=True,

    base_severity=HarmSeverity.MEDIUM,
    lethality_indicator=False,
    lethality_multiplier=1.3,

    primary_impacts=["Loss of safety in home", "Harassment", "Psychological distress"],
    psychological_impact=["Anxiety", "Hypervigilance", "Fear", "Loss of safety"],

    visibility=Visibility.HIDDEN,
    observability="Low - appears as device malfunction",
    victim_awareness="Medium - knows devices acting strangely but may not know why",

    keywords=[
        "smart home", "thermostat", "nest", "alexa", "smart lock", "camera",
        "iot", "remote control", "smart device", "home automation", "ring",
        "google home", "lights", "temperature"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Remotely changing thermostat temperature",
                "Locking/unlocking doors remotely",
                "Playing music or messages through smart speakers",
                "Turning lights on/off to frighten",
                "Monitoring via security cameras",
                "Controlling when target can enter/leave"
            ],
            power_dynamic="Control over home environment and safety",
            harm_severity=HarmSeverity.MEDIUM,
            detectability=Visibility.HIDDEN,
            legal_recognition=LegalRecognition.EMERGING,
            legal_framework=["Stalking and intimidation", "Harassment provisions"],
            escalation_risk=0.6,
            intervention_actors=["Tech safety specialists", "DV services"],
            intervention_leverage={
                LifecyclePhase.ENFORCEMENT: InterventionLeverage.MEDIUM,
                LifecyclePhase.SEPARATION: InterventionLeverage.MEDIUM
            },
            systemic_barriers=[
                "Difficult to prove",
                "Appears as device malfunction",
                "Shared ownership of devices"
            ]
        )
    ],

    platforms=["Nest", "Ring", "Alexa", "Google Home", "Smart locks", "Phillips Hue"],

    technical_mitigations=[
        "Factory reset devices",
        "Change account passwords",
        "Revoke device sharing",
        "Disconnect devices from network"
    ],

    evidence_sources={
        "research": ["NPR smart home abuse reporting", "Tech safety research"],
        "survivor": ["DV service case documentation"]
    },
    confidence_score=0.75,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 7: ACCOUNT TAKEOVER
# =============================================================================

account_takeover = create_harm_pattern(
    id="SAFE-HP-0010",
    name="Account Takeover and Digital Identity Theft",
    mode=HarmMode.EXPLOITATION,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Identity theft", "Account hijacking", "Digital impersonation"],

    summary="Perpetrator takes control of target's email, social media, banking, or other online accounts",

    description="""
    Account takeover involves the perpetrator controlling the target's digital accounts
    without consent. This can be achieved through:
    - Knowing or guessing passwords
    - Installing keyloggers
    - Using 'forgot password' to reset credentials
    - Exploiting shared devices or accounts
    - Social engineering account recovery
    """,

    domains=[HarmDomain.TECHNOLOGICAL, HarmDomain.FINANCIAL, HarmDomain.SOCIAL],
    vector="Password access, social engineering, technical exploitation",
    objective="Control identity, isolate, steal money, gather information, impersonate",

    lifecycle_phases=[
        LifecyclePhase.CONDITIONING,
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ENTRAPMENT,
        LifecyclePhase.SEPARATION
    ],
    typical_emergence=LifecyclePhase.CONDITIONING,
    escalation_indicator=False,
    gateway_pattern=True,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=False,
    lethality_multiplier=1.4,

    primary_impacts=["Loss of digital identity", "Financial theft", "Social isolation"],
    secondary_impacts=["Credit damage", "Loss of employment", "Legal issues"],
    psychological_impact=["Violation", "Helplessness", "Anxiety"],

    visibility=Visibility.HIDDEN,
    observability="Low initially, becomes apparent when access is blocked",
    victim_awareness="Eventually - when locked out or unusual activity noticed",

    keywords=[
        "account", "password", "locked out", "email", "social media", "facebook",
        "bank account", "hacked", "hijacked", "access", "login", "identity",
        "impersonation", "changed password"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Accessing email and changing password",
                "Taking over social media accounts",
                "Accessing bank accounts and stealing money",
                "Impersonating target to friends/family",
                "Monitoring email and messages",
                "Using accounts to damage reputation"
            ],
            power_dynamic="Control over digital identity and social connections",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.HIDDEN,
            legal_recognition=LegalRecognition.PARTIAL,
            legal_framework=[
                "Computer crime legislation",
                "Fraud and identity theft laws",
                "Privacy laws"
            ],
            escalation_risk=0.5,
            intervention_actors=["Tech safety specialists", "Police cyber units", "Banks"],
            intervention_leverage={
                LifecyclePhase.ENFORCEMENT: InterventionLeverage.MEDIUM
            }
        )
    ],

    technical_mitigations=[
        "Password manager with strong unique passwords",
        "Two-factor authentication",
        "Separate email unknown to perpetrator",
        "Account recovery information update"
    ],

    evidence_sources={
        "research": ["Tech safety research", "Identity theft statistics"],
        "legal": ["Computer crime cases", "Identity theft prosecutions"]
    },
    confidence_score=0.85,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 8: THREATS AND INTIMIDATION
# =============================================================================

threats_intimidation = create_harm_pattern(
    id="SAFE-HP-0011",
    name="Threats and Intimidation",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Threatening behavior", "Intimidation", "Coercive threats"],

    summary="Perpetrator uses threats of harm to target, children, pets, or others to control and intimidate",

    description="""
    Threats and intimidation involve using the fear of future harm to control behavior.
    This includes threats to:
    - Kill or seriously harm target
    - Harm children, pets, or family members
    - Commit suicide
    - Report to authorities (immigration, child protection)
    - Distribute intimate images
    - Destroy property or possessions
    """,

    domains=[HarmDomain.PSYCHOLOGICAL],
    vector="Verbal, written, implied threats",
    objective="Control through fear, prevent leaving, enforce compliance",

    lifecycle_phases=[
        LifecyclePhase.CONDITIONING,
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ESCALATION,
        LifecyclePhase.SEPARATION
    ],
    typical_emergence=LifecyclePhase.CONDITIONING,
    escalation_indicator=True,
    gateway_pattern=True,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=True,
    lethality_multiplier=3.0,

    primary_impacts=["Fear", "Loss of autonomy", "Compliance through terror"],
    psychological_impact=["PTSD", "Anxiety", "Hypervigilance", "Fear"],

    visibility=Visibility.COVERT,
    observability="Low - often private, may be implied rather than explicit",
    victim_awareness="High",

    keywords=[
        "threat", "threatened", "kill", "harm", "hurt", "intimidation", "scare",
        "frightened", "suicide", "weapon", "violence", "promised to", "warned",
        "consequences", "you'll regret", "terrorize"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD,
        RelationshipType.WORKPLACE_SUPERIOR
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Threats to kill target",
                "Threats to harm children",
                "Threats to harm pets",
                "Suicide threats as control",
                "Threats to distribute intimate images",
                "Immigration threats"
            ],
            power_dynamic="Control through fear of future harm",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.COVERT,
            legal_recognition=LegalRecognition.EXPLICIT,
            legal_framework=[
                "Stalking and intimidation offenses",
                "Threats to kill or harm",
                "Breach of AVO provisions"
            ],
            escalation_risk=0.8,
            intervention_actors=["Police", "DV services", "Legal protection"],
            intervention_leverage={
                LifecyclePhase.ESCALATION: InterventionLeverage.CRITICAL,
                LifecyclePhase.SEPARATION: InterventionLeverage.CRITICAL
            }
        )
    ],

    evidence_sources={
        "legal": ["Extensive case law", "Threat offenses legislation"],
        "research": ["Lethality assessment research"],
        "survivor": ["DV service documentation"]
    },
    confidence_score=0.95,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 9: PROPERTY DAMAGE
# =============================================================================

property_damage = create_harm_pattern(
    id="SAFE-HP-0012",
    name="Property Damage and Destruction",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.FORCE,

    aliases=["Property destruction", "Vandalism", "Damaging belongings"],

    summary="Perpetrator damages or destroys target's property, possessions, or home to intimidate and control",

    description="""
    Property damage includes destroying the target's belongings, damaging the home,
    killing pets, or damaging vehicles. This serves multiple purposes:
    - Intimidation and demonstration of capacity for violence
    - Economic harm
    - Punishment
    - Isolation (destroying phone, car preventing escape/contact)
    """,

    domains=[HarmDomain.PHYSICAL, HarmDomain.PSYCHOLOGICAL, HarmDomain.FINANCIAL],
    vector="Physical destruction of objects",
    objective="Intimidate, punish, demonstrate capacity for violence, isolate",

    lifecycle_phases=[
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ESCALATION,
        LifecyclePhase.SEPARATION
    ],
    typical_emergence=LifecyclePhase.ENFORCEMENT,
    escalation_indicator=True,

    base_severity=HarmSeverity.MEDIUM,
    lethality_indicator=True,
    lethality_multiplier=2.5,  # Property damage predicts violence to persons

    primary_impacts=["Economic loss", "Fear", "Intimidation", "Loss of possessions"],
    psychological_impact=["Fear", "Anxiety", "Recognition of violence capacity"],

    visibility=Visibility.OVERT,
    observability="High - usually visible damage",
    victim_awareness="High",

    keywords=[
        "property damage", "destroyed", "broke", "smashed", "damaged", "vandalism",
        "belongings", "possessions", "car", "phone", "furniture", "walls",
        "punched wall", "threw", "shattered"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Punching walls or doors",
                "Destroying target's possessions",
                "Damaging phone or communication devices",
                "Damaging vehicle",
                "Breaking furniture",
                "Destroying sentimental items"
            ],
            power_dynamic="Demonstration of violence capacity and willingness to harm",
            harm_severity=HarmSeverity.MEDIUM,
            detectability=Visibility.OVERT,
            legal_recognition=LegalRecognition.EXPLICIT,
            legal_framework=["Property damage offenses", "DV context aggravation"],
            escalation_risk=0.7,
            intervention_actors=["Police", "DV services"],
            intervention_leverage={
                LifecyclePhase.ESCALATION: InterventionLeverage.HIGH
            }
        )
    ],

    evidence_sources={
        "legal": ["Property damage case law"],
        "research": ["Property violence as lethality predictor"]
    },
    confidence_score=0.85,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 10: CHILD-RELATED COERCION
# =============================================================================

child_coercion = create_harm_pattern(
    id="SAFE-HP-0013",
    name="Child-Related Coercion and Abuse",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Using children", "Parental alienation", "Child manipulation"],

    summary="Perpetrator uses children to control target, including threats, custody manipulation, or involving children in abuse",

    description="""
    Child-related coercion involves using the target's children as tools of abuse:
    - Threatening to harm children
    - Threatening to take children
    - Threatening to report to child protection
    - Using custody/access as control
    - Forcing children to participate in abuse
    - Turning children against target (parental alienation)
    """,

    domains=[HarmDomain.PSYCHOLOGICAL, HarmDomain.LEGAL, HarmDomain.SOCIAL],
    vector="Threats, custody manipulation, involving children in abuse",
    objective="Control through fear for children, prevent leaving",

    lifecycle_phases=[
        LifecyclePhase.ENTRAPMENT,
        LifecyclePhase.SEPARATION
    ],
    typical_emergence=LifecyclePhase.ENTRAPMENT,
    escalation_indicator=False,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=True,
    lethality_multiplier=2.0,

    primary_impacts=["Fear for children's safety", "Inability to leave", "Parenting undermined"],
    psychological_impact=["Extreme distress", "Guilt", "Fear"],

    visibility=Visibility.COVERT,
    observability="Low to Medium",
    victim_awareness="High",

    keywords=[
        "children", "kids", "custody", "child protection", "take the children",
        "harm children", "parenting", "access", "family court", "alienation"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Threatening to harm children",
                "Threatening to take children",
                "False child protection reports",
                "Using custody as control",
                "Undermining parenting",
                "Turning children against target"
            ],
            power_dynamic="Using children as leverage to control target",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.COVERT,
            legal_recognition=LegalRecognition.IMPLIED,
            legal_framework=["Family court", "Child protection", "DV in family law"],
            escalation_risk=0.6,
            intervention_actors=["Family court", "Child protection", "Legal aid"],
            intervention_leverage={
                LifecyclePhase.SEPARATION: InterventionLeverage.MEDIUM
            }
        )
    ],

    evidence_sources={
        "legal": ["Family court cases", "DV and parenting orders"],
        "research": ["Children exposed to DV research"]
    },
    confidence_score=0.85,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 11: EMPLOYMENT SABOTAGE
# =============================================================================

employment_sabotage = create_harm_pattern(
    id="SAFE-HP-0014",
    name="Employment Sabotage",
    mode=HarmMode.EXPLOITATION,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Work sabotage", "Job interference", "Career sabotage"],

    summary="Perpetrator prevents target from working or sabotages their employment to create dependence",

    description="""
    Employment sabotage involves preventing the target from working or causing them
    to lose jobs. Methods include:
    - Preventing from attending work
    - Causing scenes at workplace
    - Repeatedly calling/texting during work
    - Harming target before work shifts
    - Damaging work equipment or transportation
    - Contacting employer with false allegations
    """,

    domains=[HarmDomain.FINANCIAL, HarmDomain.SOCIAL, HarmDomain.PSYCHOLOGICAL],
    vector="Direct interference with employment",
    objective="Create economic dependence, isolate, control time",

    lifecycle_phases=[
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ENTRAPMENT
    ],
    typical_emergence=LifecyclePhase.ENFORCEMENT,
    escalation_indicator=False,

    base_severity=HarmSeverity.MEDIUM,
    lethality_indicator=False,
    lethality_multiplier=1.3,

    primary_impacts=["Loss of employment", "Economic dependence", "Career damage"],
    psychological_impact=["Stress", "Loss of autonomy", "Isolation"],

    visibility=Visibility.COVERT,
    observability="Medium - workplace may witness",
    victim_awareness="High",

    keywords=[
        "employment", "job", "work", "workplace", "prevented from working",
        "sabotage", "fired", "lost job", "employer", "career", "attendance"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Preventing attendance at work",
                "Harassing at workplace",
                "Damaging car before shifts",
                "Causing injury before work",
                "Constant calls/texts during work",
                "Showing up at workplace"
            ],
            power_dynamic="Economic dependence through job loss",
            harm_severity=HarmSeverity.MEDIUM,
            detectability=Visibility.COVERT,
            legal_recognition=LegalRecognition.IMPLIED,
            legal_framework=["Economic abuse provisions", "Stalking"],
            escalation_risk=0.4,
            intervention_actors=["Employers", "DV workplace programs"],
            intervention_leverage={
                LifecyclePhase.ENFORCEMENT: InterventionLeverage.MEDIUM
            }
        )
    ],

    evidence_sources={
        "research": ["Economic abuse research", "Employment and DV studies"],
        "survivor": ["DV service documentation"]
    },
    confidence_score=0.75,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 12: IMAGE-BASED ABUSE
# =============================================================================

image_based_abuse = create_harm_pattern(
    id="SAFE-HP-0015",
    name="Image-Based Abuse and Revenge Porn",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Revenge porn", "Non-consensual image sharing", "Intimate image abuse"],

    summary="Perpetrator shares or threatens to share intimate images without consent to humiliate and control",

    description="""
    Image-based abuse involves:
    - Sharing intimate/sexual images without consent
    - Threatening to share images to control behavior
    - Creating fake intimate images
    - Sharing images to humiliate or damage reputation
    - Using images to prevent leaving or reporting abuse
    """,

    domains=[HarmDomain.TECHNOLOGICAL, HarmDomain.PSYCHOLOGICAL, HarmDomain.SOCIAL],
    vector="Digital distribution of images",
    objective="Humiliate, control, prevent leaving, punish, extort",

    lifecycle_phases=[
        LifecyclePhase.ENTRAPMENT,
        LifecyclePhase.SEPARATION,
        LifecyclePhase.RECIDIVISM
    ],
    typical_emergence=LifecyclePhase.ENTRAPMENT,
    escalation_indicator=False,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=False,
    lethality_multiplier=1.5,

    primary_impacts=["Humiliation", "Reputation damage", "Social isolation", "Employment loss"],
    psychological_impact=["Shame", "PTSD", "Depression", "Suicidal ideation"],

    visibility=Visibility.OVERT,
    observability="High once distributed",
    victim_awareness="High",

    keywords=[
        "intimate images", "photos", "pictures", "revenge porn", "naked",
        "sexual images", "distribute", "share", "threatened to share",
        "non-consensual", "image-based abuse"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.ONLINE_ANONYMOUS
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Threatening to share intimate images if target leaves",
                "Sharing images to humiliate after separation",
                "Sending images to target's family/employer",
                "Posting images online",
                "Creating fake intimate images"
            ],
            power_dynamic="Control through threat of humiliation and reputation damage",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.OVERT,
            legal_recognition=LegalRecognition.EXPLICIT,
            legal_framework=[
                "Non-consensual sharing of intimate images laws",
                "Harassment and stalking provisions"
            ],
            escalation_risk=0.5,
            intervention_actors=["Police", "eSafety Commissioner", "Legal services"],
            intervention_leverage={
                LifecyclePhase.SEPARATION: InterventionLeverage.MEDIUM
            }
        )
    ],

    platforms=["Social media", "Porn sites", "Email", "Messaging apps"],

    technical_mitigations=[
        "eSafety Commissioner takedown",
        "Platform reporting",
        "Legal action"
    ],

    evidence_sources={
        "legal": ["Revenge porn legislation", "Case law"],
        "research": ["eSafety Commissioner data"]
    },
    confidence_score=0.9,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 13: STALKING
# =============================================================================

stalking = create_harm_pattern(
    id="SAFE-HP-0016",
    name="Stalking",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Following", "Surveillance", "Unwanted contact"],

    summary="Perpetrator engages in persistent unwanted contact, following, or surveillance of target",

    description="""
    Stalking involves a pattern of behavior directed at a person that would cause
    a reasonable person to fear for their safety. Includes:
    - Following or appearing at target's locations
    - Unwanted contact (calls, texts, emails, messages)
    - Surveillance and monitoring
    - Loitering near home, work, or frequented places
    - Enlisting others to monitor or contact target
    """,

    domains=[HarmDomain.PHYSICAL, HarmDomain.PSYCHOLOGICAL, HarmDomain.TECHNOLOGICAL],
    vector="Physical following, unwanted contact, surveillance",
    objective="Intimidate, control, prevent moving on, re-establish contact",

    lifecycle_phases=[
        LifecyclePhase.ESCALATION,
        LifecyclePhase.SEPARATION,
        LifecyclePhase.RECIDIVISM
    ],
    typical_emergence=LifecyclePhase.SEPARATION,
    escalation_indicator=True,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=True,
    lethality_multiplier=4.0,

    primary_impacts=["Fear", "Loss of safety", "Hypervigilance", "Isolation"],
    psychological_impact=["PTSD", "Anxiety", "Fear", "Hypervigilance"],

    visibility=Visibility.OVERT,
    observability="Medium to High - target aware, others may not be",
    victim_awareness="High",

    keywords=[
        "stalking", "following", "followed", "surveillance", "watching", "appeared",
        "showed up", "waiting", "contact", "messages", "calls", "texts",
        "unwanted contact", "harassment", "loitering"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.STRANGER,
        RelationshipType.COMMUNITY_ACQUAINTANCE
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Following target",
                "Showing up at work, home, social places",
                "Constant unwanted calls, texts, messages",
                "Monitoring movements",
                "Using others to monitor target",
                "Drive-bys of home/work"
            ],
            power_dynamic="Persistent intrusion preventing escape and safety",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.OVERT,
            legal_recognition=LegalRecognition.EXPLICIT,
            legal_framework=["Stalking and intimidation offenses", "AVOs"],
            escalation_risk=0.85,
            intervention_actors=["Police", "DV services", "Courts"],
            intervention_leverage={
                LifecyclePhase.SEPARATION: InterventionLeverage.CRITICAL
            }
        )
    ],

    evidence_sources={
        "legal": ["Extensive stalking case law"],
        "research": ["Stalking as lethality predictor"]
    },
    confidence_score=0.95,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 14: EMOTIONAL AND VERBAL ABUSE
# =============================================================================

emotional_verbal_abuse = create_harm_pattern(
    id="SAFE-HP-0017",
    name="Emotional and Verbal Abuse",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Verbal abuse", "Emotional abuse", "Psychological abuse", "Name-calling"],

    summary="Perpetrator uses words and emotional manipulation to demean, humiliate, and control target",

    description="""
    Emotional and verbal abuse involves:
    - Name-calling, insults, put-downs
    - Humiliation (public or private)
    - Criticism and belittling
    - Blaming target for everything
    - Yelling and screaming
    - Silent treatment
    - Withholding affection
    """,

    domains=[HarmDomain.PSYCHOLOGICAL],
    vector="Verbal communication, emotional manipulation",
    objective="Undermine self-worth, create dependence, control",

    lifecycle_phases=[
        LifecyclePhase.CONDITIONING,
        LifecyclePhase.ENFORCEMENT
    ],
    typical_emergence=LifecyclePhase.CONDITIONING,
    escalation_indicator=False,
    gateway_pattern=True,

    base_severity=HarmSeverity.MEDIUM,
    lethality_indicator=False,
    lethality_multiplier=1.2,

    primary_impacts=["Damaged self-esteem", "Psychological harm", "Dependence"],
    psychological_impact=["Depression", "Anxiety", "Low self-worth", "PTSD"],

    visibility=Visibility.COVERT,
    observability="Low - often private",
    victim_awareness="Medium - may be normalized",

    keywords=[
        "verbal abuse", "insults", "name-calling", "yelling", "screaming",
        "belittling", "humiliation", "degrading", "emotional abuse",
        "criticism", "worthless", "stupid", "useless", "fat", "ugly"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD,
        RelationshipType.WORKPLACE_SUPERIOR
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Constant criticism and put-downs",
                "Name-calling and insults",
                "Public humiliation",
                "Blaming for all problems",
                "Yelling and screaming",
                "Silent treatment"
            ],
            power_dynamic="Erosion of self-worth creates dependence",
            harm_severity=HarmSeverity.MEDIUM,
            detectability=Visibility.COVERT,
            legal_recognition=LegalRecognition.IMPLIED,
            legal_framework=["Psychological abuse provisions in DV law"],
            escalation_risk=0.6,
            intervention_actors=["Counseling", "DV services"],
            intervention_leverage={
                LifecyclePhase.CONDITIONING: InterventionLeverage.MEDIUM
            }
        )
    ],

    evidence_sources={
        "research": ["Psychological abuse research"],
        "clinical": ["Therapy and counseling documentation"],
        "survivor": ["Survivor testimony"]
    },
    confidence_score=0.9,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 15: REPRODUCTIVE COERCION
# =============================================================================

reproductive_coercion = create_harm_pattern(
    id="SAFE-HP-0018",
    name="Reproductive Coercion",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.MANIPULATION,

    aliases=["Birth control sabotage", "Pregnancy coercion", "Reproductive control"],

    summary="Perpetrator interferes with target's reproductive autonomy through birth control sabotage or pregnancy coercion",

    description="""
    Reproductive coercion involves controlling reproductive choices:
    - Sabotaging birth control (removing IUD, tampering with pills/condoms)
    - Forcing pregnancy
    - Forcing abortion or preventing wanted abortion
    - Refusing to use contraception
    - Threatening violence related to pregnancy decisions
    """,

    domains=[HarmDomain.SEXUAL, HarmDomain.PHYSICAL, HarmDomain.PSYCHOLOGICAL],
    vector="Birth control interference, pregnancy coercion",
    objective="Entrap through pregnancy, control body autonomy",

    lifecycle_phases=[
        LifecyclePhase.ENTRAPMENT
    ],
    typical_emergence=LifecyclePhase.ENTRAPMENT,
    escalation_indicator=False,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=True,
    lethality_multiplier=2.0,

    primary_impacts=["Loss of reproductive autonomy", "Unwanted pregnancy", "Entrapment"],
    psychological_impact=["Violation", "Powerlessness", "Trauma"],

    visibility=Visibility.HIDDEN,
    observability="Very low - extremely private",
    victim_awareness="High",

    keywords=[
        "reproductive", "birth control", "pregnancy", "abortion", "contraception",
        "condom", "pill", "iud", "forced pregnancy", "sabotage", "pregnant"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Tampering with birth control pills",
                "Removing or damaging condoms",
                "Forcibly removing IUD",
                "Forcing pregnancy",
                "Forcing abortion or preventing wanted abortion",
                "Refusing contraception"
            ],
            power_dynamic="Control over reproductive autonomy and entrapment through pregnancy",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.HIDDEN,
            legal_recognition=LegalRecognition.EMERGING,
            legal_framework=["Sexual assault provisions", "Reproductive coercion research"],
            escalation_risk=0.6,
            intervention_actors=["Sexual health services", "DV services", "Medical"],
            intervention_leverage={
                LifecyclePhase.ENTRAPMENT: InterventionLeverage.MEDIUM
            }
        )
    ],

    evidence_sources={
        "research": ["Reproductive coercion research", "Women's health studies"],
        "clinical": ["Sexual health provider reports"],
        "survivor": ["DV service documentation"]
    },
    confidence_score=0.8,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 16: ANIMAL ABUSE
# =============================================================================

animal_abuse = create_harm_pattern(
    id="SAFE-HP-0019",
    name="Animal Abuse and Pet Harm",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.FORCE,

    aliases=["Pet abuse", "Harming animals", "Killing pets"],

    summary="Perpetrator harms or threatens to harm pets or animals to intimidate and control target",

    description="""
    Animal abuse involves:
    - Harming or killing pets
    - Threatening to harm pets
    - Using pets as bargaining chips
    - Preventing access to pets
    - Forcing target to watch animal abuse
    """,

    domains=[HarmDomain.PHYSICAL, HarmDomain.PSYCHOLOGICAL],
    vector="Violence toward animals",
    objective="Intimidate, demonstrate capacity for violence, control, punish",

    lifecycle_phases=[
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ESCALATION
    ],
    typical_emergence=LifecyclePhase.ENFORCEMENT,
    escalation_indicator=True,

    base_severity=HarmSeverity.MEDIUM,
    lethality_indicator=True,
    lethality_multiplier=3.0,

    primary_impacts=["Trauma", "Fear", "Grief", "Loss of companion"],
    psychological_impact=["PTSD", "Grief", "Fear for own safety"],

    visibility=Visibility.COVERT,
    observability="Medium - target aware, often hidden from others",
    victim_awareness="High",

    keywords=[
        "pet", "animal", "dog", "cat", "killed", "harmed", "hurt animal",
        "threatened pet", "abuse animal", "veterinary"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_PARENT_CHILD
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Harming or killing pets",
                "Threatening to harm pets if target leaves",
                "Forcing target to witness animal abuse",
                "Using pets as control leverage",
                "Preventing veterinary care"
            ],
            power_dynamic="Demonstration of violence capacity and willingness to cause pain",
            harm_severity=HarmSeverity.MEDIUM,
            detectability=Visibility.COVERT,
            legal_recognition=LegalRecognition.EXPLICIT,
            legal_framework=["Animal cruelty laws", "DV context consideration"],
            escalation_risk=0.8,
            intervention_actors=["Police", "Animal welfare", "DV services"],
            intervention_leverage={
                LifecyclePhase.ESCALATION: InterventionLeverage.HIGH
            }
        )
    ],

    evidence_sources={
        "research": ["Link between animal abuse and IPV"],
        "legal": ["Animal cruelty cases"],
        "survivor": ["DV service reports"]
    },
    confidence_score=0.85,

    created_by="SAFE Framework"
)


# =============================================================================
# PATTERN 17: MEDICATION TAMPERING
# =============================================================================

medication_tampering = create_harm_pattern(
    id="SAFE-HP-0020",
    name="Medication Tampering and Medical Sabotage",
    mode=HarmMode.ABUSE,
    mechanism=HarmMechanism.WITHHOLDING,

    aliases=["Medical abuse", "Medication sabotage", "Health control"],

    summary="Perpetrator interferes with target's medication, medical care, or health management",

    description="""
    Medication tampering includes:
    - Hiding or disposing of medication
    - Preventing access to medical care
    - Sabotaging medical treatment
    - Forcing unwanted medication
    - Preventing from taking prescribed medication
    """,

    domains=[HarmDomain.PHYSICAL, HarmDomain.PSYCHOLOGICAL],
    vector="Interference with medical care",
    objective="Control, create vulnerability, cause harm",

    lifecycle_phases=[
        LifecyclePhase.ENFORCEMENT,
        LifecyclePhase.ENTRAPMENT
    ],
    typical_emergence=LifecyclePhase.ENFORCEMENT,
    escalation_indicator=False,

    base_severity=HarmSeverity.HIGH,
    lethality_indicator=True,
    lethality_multiplier=2.5,

    primary_impacts=["Health deterioration", "Medical crisis", "Vulnerability"],
    psychological_impact=["Fear", "Dependency", "Helplessness"],

    visibility=Visibility.HIDDEN,
    observability="Very low",
    victim_awareness="High",

    keywords=[
        "medication", "medicine", "pills", "prescription", "medical care",
        "doctor", "treatment", "health", "prevented from", "withheld"
    ],

    primary_contexts=[
        RelationshipType.INTIMATE_PARTNER,
        RelationshipType.FAMILY_ELDER_ABUSE,
        RelationshipType.INSTITUTIONAL_CARE
    ],

    contextual_manifestations=[
        ContextualManifestation(
            relationship_type=RelationshipType.INTIMATE_PARTNER,
            typical_behaviors=[
                "Hiding or throwing away medication",
                "Preventing medical appointments",
                "Refusing to allow medical care",
                "Sabotaging treatment plans"
            ],
            power_dynamic="Control through health vulnerability",
            harm_severity=HarmSeverity.HIGH,
            detectability=Visibility.HIDDEN,
            legal_recognition=LegalRecognition.IMPLIED,
            legal_framework=["Assault", "Endangerment"],
            escalation_risk=0.6,
            intervention_actors=["Medical professionals", "Police"],
            intervention_leverage={
                LifecyclePhase.ENFORCEMENT: InterventionLeverage.MEDIUM
            }
        )
    ],

    evidence_sources={
        "clinical": ["Medical professional reports"],
        "legal": ["Some case law"],
        "survivor": ["DV service reports"]
    },
    confidence_score=0.7,

    created_by="SAFE Framework"
)


# =============================================================================
# EXPORT ALL CORE PATTERNS
# =============================================================================

all_patterns = [
    # Example patterns
    gps_tracking,      # SAFE-HP-0001
    gaslighting,       # SAFE-HP-0002

    # Core patterns
    physical_assault,         # SAFE-HP-0003
    strangulation,           # SAFE-HP-0004
    sexual_violence,         # SAFE-HP-0005
    financial_control,       # SAFE-HP-0006
    social_isolation,        # SAFE-HP-0007
    stalkerware,            # SAFE-HP-0008
    smart_home_control,     # SAFE-HP-0009
    account_takeover,       # SAFE-HP-0010
    threats_intimidation,   # SAFE-HP-0011
    property_damage,        # SAFE-HP-0012
    child_coercion,         # SAFE-HP-0013
    employment_sabotage,    # SAFE-HP-0014
    image_based_abuse,      # SAFE-HP-0015
    stalking,               # SAFE-HP-0016
    emotional_verbal_abuse, # SAFE-HP-0017
    reproductive_coercion,  # SAFE-HP-0018
    animal_abuse,           # SAFE-HP-0019
    medication_tampering    # SAFE-HP-0020
]


if __name__ == "__main__":
    print("="*70)
    print("SAFE CORE HARM PATTERNS")
    print("="*70)
    print()
    print(f"Total patterns: {len(all_patterns)}")
    print()

    # Summary by category
    by_mode = {}
    by_severity = {}
    lethality_count = 0

    for pattern in all_patterns:
        # By mode
        mode = pattern.mode.value
        by_mode[mode] = by_mode.get(mode, 0) + 1

        # By severity
        sev = pattern.base_severity.value
        by_severity[sev] = by_severity.get(sev, 0) + 1

        # Lethality indicators
        if pattern.lethality_indicator:
            lethality_count += 1

    print("By Mode:")
    for mode, count in by_mode.items():
        print(f"  {mode}: {count}")
    print()

    print("By Severity:")
    for sev, count in sorted(by_severity.items(), reverse=True):
        print(f"  {sev}: {count}")
    print()

    print(f"Lethality indicators: {lethality_count}")
    print()

    # List all patterns
    print("All Patterns:")
    for i, pattern in enumerate(all_patterns, 1):
        lethal = " [LETHAL]" if pattern.lethality_indicator else ""
        print(f"  {i:2}. {pattern.id}: {pattern.name}{lethal}")
        print(f"      {pattern.base_severity.value} | {pattern.mode.value} | {len(pattern.keywords)} keywords")
    print()

    print("Ready for PDF detection!")
