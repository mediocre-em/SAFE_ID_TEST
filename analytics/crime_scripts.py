#!/usr/bin/env python3
"""
SAFE Crime Script Generator

Generates behavioral sequences for harm patterns:
- Step-by-step progression through harm lifecycle
- Perpetrator actions at each phase
- Victim experiences at each phase
- Intervention points with leverage scoring
- Escalation triggers between phases

Based on SAFE Harm Lifecycle:
1. Formation (relationship/context establishment)
2. Discovery (testing boundaries, gathering info)
3. Conditioning (establishing control patterns)
4. Enforcement (using control, punishing resistance)
5. Escalation (increasing severity/frequency)
6. Entrapment (making escape difficult)
7. Crisis (acute harm events)
8. Separation (attempt to leave/intervention)
9. Recidivism (post-separation abuse)
"""

from typing import List, Dict, Optional
from datetime import datetime
import json

class CrimeScriptGenerator:
    def __init__(self):
        self.lifecycle_phases = [
            'Formation',
            'Discovery',
            'Conditioning',
            'Enforcement',
            'Escalation',
            'Entrapment',
            'Crisis',
            'Separation',
            'Recidivism'
        ]

        # Pre-defined scripts for common patterns
        self.pattern_scripts = self._load_pattern_scripts()

    def generate_script(self, pattern_name: str, intelligence_items: List[Dict] = None) -> Dict:
        """
        Generate crime script for a specific pattern
        """
        # Check if we have a pre-defined script
        if pattern_name in self.pattern_scripts:
            base_script = self.pattern_scripts[pattern_name]
        else:
            # Generate generic script
            base_script = self._generate_generic_script(pattern_name)

        # Enhance with intelligence if available
        if intelligence_items:
            base_script = self._enhance_with_intelligence(base_script, intelligence_items)

        # Add intervention analysis
        base_script['interventions'] = self._analyze_interventions(base_script)

        return base_script

    def generate_all_scripts(self, patterns: List[str]) -> Dict[str, Dict]:
        """
        Generate scripts for multiple patterns
        """
        return {
            pattern: self.generate_script(pattern)
            for pattern in patterns
        }

    def _load_pattern_scripts(self) -> Dict[str, Dict]:
        """
        Pre-defined scripts for common SAFE patterns
        """
        return {
            'Smart Home Coercive Control': {
                'pattern_name': 'Smart Home Coercive Control',
                'description': 'Using smart home devices to monitor, control, and intimidate',
                'typical_duration': '6-18 months',
                'phases': [
                    {
                        'phase': 'Formation',
                        'timeline': 'Weeks 1-4',
                        'perpetrator_actions': [
                            'Suggests "shared" smart home setup for convenience',
                            'Offers to set up devices ("I\'m tech-savvy")',
                            'Creates accounts in their name/email',
                            'Establishes themselves as household tech expert'
                        ],
                        'victim_experience': [
                            'Feels helpful and modern',
                            'Appreciates convenience',
                            'May not notice account ownership details',
                            'Trusts partner with technical setup'
                        ],
                        'observable_indicators': [
                            'New smart home devices installed',
                            'Accounts not in victim\'s name',
                            'Perpetrator has all passwords',
                            'Victim excluded from setup process'
                        ],
                        'escalation_triggers': [
                            'Devices successfully installed and tested',
                            'Victim becomes dependent on convenience',
                            'No questions raised about account ownership'
                        ]
                    },
                    {
                        'phase': 'Discovery',
                        'timeline': 'Weeks 4-8',
                        'perpetrator_actions': [
                            'Tests remote control capabilities',
                            'Observes victim\'s routine via devices',
                            'Uses "innocent" remote control (adjust thermostat, unlock door)',
                            'Monitors who visits home (doorbell camera)'
                        ],
                        'victim_experience': [
                            'Notices devices changing occasionally',
                            'Attributes to technical glitches',
                            'May find remote control "helpful" initially',
                            'Doesn\'t connect to surveillance yet'
                        ],
                        'observable_indicators': [
                            'Unexplained device state changes',
                            'Perpetrator mentions knowing victim\'s schedule',
                            'Comments about visitors/activities',
                            'Increased perpetrator awareness of home activities'
                        ],
                        'escalation_triggers': [
                            'Successful surveillance without detection',
                            'Victim normalizes device changes',
                            'Perpetrator gains confidence in control'
                        ]
                    },
                    {
                        'phase': 'Conditioning',
                        'timeline': 'Weeks 8-16',
                        'perpetrator_actions': [
                            'Uses control more frequently and visibly',
                            'Adjusts temperature when victim is home',
                            'Locks/unlocks doors to demonstrate control',
                            'Comments on observations to establish surveillance is known',
                            'May restrict victim\'s device access'
                        ],
                        'victim_experience': [
                            'Realizes control is intentional',
                            'Feels monitored and uncomfortable',
                            'May try to regain control (change settings)',
                            'Experiences anxiety about being watched',
                            'Hesitant to confront (fear of escalation)'
                        ],
                        'observable_indicators': [
                            'Victim attempts to change device settings',
                            'Victim asks about device behavior',
                            'Visible distress about home environment',
                            'Perpetrator openly demonstrates control'
                        ],
                        'escalation_triggers': [
                            'Victim attempts to resist control',
                            'Victim expresses discomfort',
                            'Perpetrator perceives threat to control',
                            'Conflict arises in relationship'
                        ]
                    },
                    {
                        'phase': 'Enforcement',
                        'timeline': 'Weeks 16-24',
                        'perpetrator_actions': [
                            'Punishes victim for resistance (extreme temperatures)',
                            'Uses devices to intimidate (flashing lights, loud sounds)',
                            'Removes victim\'s device access completely',
                            'Demonstrates total control (locks victim in/out)',
                            'Threatens to continue even if victim leaves'
                        ],
                        'victim_experience': [
                            'Fear of being home',
                            'Hypervigilance about device states',
                            'Attempts to avoid triggering control',
                            'May seek help (calls hotline, talks to friends)',
                            'Physical discomfort (too hot/cold, can\'t enter home)'
                        ],
                        'observable_indicators': [
                            'Victim has no device access/control',
                            'Extreme temperature settings when victim is home',
                            'Victim locked out of home',
                            'Victim seeking help or information about smart home abuse',
                            'Physical signs of environmental distress'
                        ],
                        'escalation_triggers': [
                            'Victim attempts to leave or seek help',
                            'Outside intervention attempted',
                            'Perpetrator perceives loss of control',
                            'Other abuse forms already present'
                        ]
                    },
                    {
                        'phase': 'Escalation',
                        'timeline': 'Week 24+',
                        'perpetrator_actions': [
                            'Combines smart home control with other abuse forms',
                            'Uses devices to isolate victim (locks during visits)',
                            'Sabotages work/school (temperature extremes during calls)',
                            'Economic abuse (runs up utility bills)',
                            'May threaten physical harm via device control'
                        ],
                        'victim_experience': [
                            'Severe psychological distress',
                            'Inability to function normally at home',
                            'Isolation from support network',
                            'Economic harm from utility costs',
                            'May be physically harmed',
                            'Planning or attempting to leave'
                        ],
                        'observable_indicators': [
                            'Multiple abuse forms present simultaneously',
                            'Victim\'s work/school performance impacted',
                            'High utility bills',
                            'Victim appears isolated, distressed',
                            'Victim actively seeking escape resources'
                        ],
                        'escalation_triggers': [
                            'Continued throughout separation attempts',
                            'May persist post-separation if devices still installed'
                        ]
                    }
                ]
            },

            'Stalkerware Installation': {
                'pattern_name': 'Stalkerware Installation',
                'description': 'Installing monitoring software on victim\'s devices',
                'typical_duration': '3-12 months',
                'phases': [
                    {
                        'phase': 'Formation',
                        'timeline': 'Week 1',
                        'perpetrator_actions': [
                            'Researches stalkerware apps',
                            'Purchases subscription',
                            'Plans installation opportunity'
                        ],
                        'victim_experience': [
                            'Unaware of planning',
                            'May notice perpetrator interest in their device'
                        ],
                        'observable_indicators': [
                            'Stalkerware purchase (payment records)',
                            'Web searches for monitoring apps'
                        ],
                        'escalation_triggers': [
                            'Access to victim\'s device obtained'
                        ]
                    },
                    {
                        'phase': 'Discovery',
                        'timeline': 'Weeks 1-2',
                        'perpetrator_actions': [
                            'Obtains device access (asks to borrow, steals password)',
                            'Installs stalkerware app',
                            'Hides app icon',
                            'Tests monitoring capabilities'
                        ],
                        'victim_experience': [
                            'May notice device acting differently',
                            'Battery drains faster',
                            'Device runs hot',
                            'Doesn\'t suspect monitoring yet'
                        ],
                        'observable_indicators': [
                            'Perpetrator had physical access to device',
                            'New app installed (visible in settings)',
                            'Increased data usage',
                            'Battery performance change'
                        ],
                        'escalation_triggers': [
                            'Successful installation without detection',
                            'Monitoring data flowing to perpetrator'
                        ]
                    },
                    {
                        'phase': 'Conditioning',
                        'timeline': 'Weeks 2-8',
                        'perpetrator_actions': [
                            'Monitors messages, calls, location',
                            'Makes comments revealing surveillance knowledge',
                            'Questions victim about activities/contacts',
                            'Uses info to control or manipulate'
                        ],
                        'victim_experience': [
                            'Realizes perpetrator knows too much',
                            'Feels watched constantly',
                            'May check device for signs',
                            'Modifies behavior (self-censorship)',
                            'Increased anxiety'
                        ],
                        'observable_indicators': [
                            'Perpetrator references private conversations',
                            'Knows victim\'s location without asking',
                            'Confronts about messages/contacts',
                            'Victim appears anxious about phone use'
                        ],
                        'escalation_triggers': [
                            'Victim discovers monitoring',
                            'Victim attempts to remove app',
                            'Victim changes passwords',
                            'Relationship conflict increases'
                        ]
                    },
                    {
                        'phase': 'Enforcement',
                        'timeline': 'Weeks 8+',
                        'perpetrator_actions': [
                            'Confronts victim with monitored information',
                            'Uses surveillance to punish/control',
                            'Reinstalls if victim removes app',
                            'Threatens consequences if monitoring disabled',
                            'May install on multiple devices'
                        ],
                        'victim_experience': [
                            'Confirmed surveillance',
                            'Fear of perpetrator\'s knowledge',
                            'Isolation (afraid to communicate)',
                            'May factory reset device',
                            'Seeks help removing stalkerware'
                        ],
                        'observable_indicators': [
                            'Victim factory resets device',
                            'Victim seeks tech safety resources',
                            'Multiple stalkerware installs detected',
                            'Victim stops using phone normally',
                            'Uses alternative communication methods'
                        ],
                        'escalation_triggers': [
                            'Continues during separation',
                            'May persist until device replaced'
                        ]
                    }
                ]
            },

            'Financial Account Takeover': {
                'pattern_name': 'Financial Account Takeover',
                'description': 'Gaining control of victim\'s financial accounts',
                'typical_duration': '6-24 months',
                'phases': [
                    {
                        'phase': 'Formation',
                        'timeline': 'Weeks 1-4',
                        'perpetrator_actions': [
                            'Suggests "helping" with finances',
                            'Offers to manage bills/budget',
                            'Requests account login info "for convenience"',
                            'Proposes joint accounts'
                        ],
                        'victim_experience': [
                            'Appreciates financial help',
                            'Shares account info willingly',
                            'May feel relief at shared responsibility'
                        ],
                        'observable_indicators': [
                            'New joint accounts opened',
                            'Perpetrator added to existing accounts',
                            'Login credentials shared'
                        ],
                        'escalation_triggers': [
                            'Full account access obtained',
                            'Victim delegates financial control'
                        ]
                    },
                    {
                        'phase': 'Discovery',
                        'timeline': 'Weeks 4-12',
                        'perpetrator_actions': [
                            'Monitors all transactions',
                            'Questions purchases',
                            'Begins controlling spending',
                            'Changes passwords without telling victim'
                        ],
                        'victim_experience': [
                            'Notices increased financial scrutiny',
                            'Feels need to justify purchases',
                            'May lose direct account access',
                            'Increasing financial dependence'
                        ],
                        'observable_indicators': [
                            'Victim asks permission for purchases',
                            'Victim has card declined (perpetrator control)',
                            'Login credentials changed',
                            'Victim loses financial autonomy'
                        ],
                        'escalation_triggers': [
                            'Victim attempts to make independent purchase',
                            'Victim questions financial control',
                            'Conflict over money'
                        ]
                    },
                    {
                        'phase': 'Enforcement',
                        'timeline': 'Week 12+',
                        'perpetrator_actions': [
                            'Complete account takeover',
                            'Restricts victim\'s access to money',
                            'Monitors and controls all spending',
                            'May steal money or run up debt',
                            'Threatens economic harm if victim resists'
                        ],
                        'victim_experience': [
                            'No access to own money',
                            'Cannot afford to leave',
                            'Debt accumulating in their name',
                            'Credit score damaged',
                            'Complete economic dependence'
                        ],
                        'observable_indicators': [
                            'Victim has no bank cards',
                            'Victim cannot make purchases independently',
                            'New debt in victim\'s name',
                            'Victim\'s credit score dropping',
                            'Victim economically trapped'
                        ],
                        'escalation_triggers': [
                            'Victim attempts financial independence',
                            'Separation/divorce initiated',
                            'Legal proceedings begin'
                        ]
                    }
                ]
            },

            'Location Tracking': {
                'pattern_name': 'Location Tracking',
                'description': 'Monitoring victim location via GPS, apps, social media',
                'typical_duration': '3-18 months',
                'phases': [
                    {
                        'phase': 'Formation',
                        'timeline': 'Weeks 1-2',
                        'perpetrator_actions': [
                            'Suggests location sharing "for safety"',
                            'Offers to share their location too (reciprocity)',
                            'Enables location features on shared devices',
                            'Adds themselves to Find My Friends/similar'
                        ],
                        'victim_experience': [
                            'Agrees to location sharing as normal couple behavior',
                            'Appreciates mutual sharing',
                            'Doesn\'t foresee abuse potential'
                        ],
                        'observable_indicators': [
                            'Location sharing enabled on devices',
                            'Social media check-ins common',
                            'GPS tracking apps installed'
                        ],
                        'escalation_triggers': [
                            'Successful location tracking established',
                            'Victim routines mapped'
                        ]
                    },
                    {
                        'phase': 'Conditioning',
                        'timeline': 'Weeks 2-8',
                        'perpetrator_actions': [
                            'Monitors location constantly',
                            'Questions "unexpected" locations',
                            'Shows up unannounced at victim\'s locations',
                            'Uses location info to control activities'
                        ],
                        'victim_experience': [
                            'Feels monitored, uncomfortable with tracking',
                            'May disable location sharing',
                            'Perpetrator becomes angry when location hidden',
                            'Anxiety about going places'
                        ],
                        'observable_indicators': [
                            'Perpetrator knows victim location without asking',
                            'Unexpected encounters/arrivals',
                            'Victim restricted from certain places',
                            'Conflict over location privacy'
                        ],
                        'escalation_triggers': [
                            'Victim attempts to disable tracking',
                            'Victim goes to "forbidden" locations',
                            'Perpetrator loses location access'
                        ]
                    }
                ]
            }
        }

    def _generate_generic_script(self, pattern_name: str) -> Dict:
        """
        Generate generic script structure for unknown patterns
        """
        return {
            'pattern_name': pattern_name,
            'description': f'Behavioral sequence for {pattern_name}',
            'typical_duration': 'Variable',
            'phases': [
                {
                    'phase': phase,
                    'timeline': 'Variable',
                    'perpetrator_actions': [f'Actions during {phase} phase'],
                    'victim_experience': [f'Victim experience during {phase}'],
                    'observable_indicators': [f'Observable signs of {phase}'],
                    'escalation_triggers': ['Triggers for next phase']
                }
                for phase in self.lifecycle_phases[:5]  # First 5 phases for generic
            ]
        }

    def _enhance_with_intelligence(self, script: Dict, intelligence_items: List[Dict]) -> Dict:
        """
        Enhance script with real intelligence from collected items
        """
        # Extract relevant details from intelligence
        for item in intelligence_items:
            # Add survivor accounts to victim experiences
            if 'survivor' in item.get('content', '').lower():
                # Extract and add to relevant phases
                pass

        return script

    def _analyze_interventions(self, script: Dict) -> List[Dict]:
        """
        Identify intervention points and score leverage

        Leverage scoring (0-10):
        - Earliness: Early phases = higher score
        - Observability: Visible indicators = higher score
        - Reversibility: Easy to undo = higher score
        - Impact: Prevents escalation = higher score
        """
        interventions = []

        for i, phase_data in enumerate(script['phases']):
            phase = phase_data['phase']

            # Calculate leverage components
            earliness = (len(script['phases']) - i) / len(script['phases']) * 10
            observability = len(phase_data.get('observable_indicators', [])) / 4 * 10
            observability = min(observability, 10)

            # Reversibility decreases over time
            reversibility = (len(script['phases']) - i) / len(script['phases']) * 10

            # Impact is high at key phases (Discovery, Conditioning, Separation)
            impact = 10 if phase in ['Discovery', 'Conditioning', 'Separation'] else 7

            # Overall leverage
            leverage = (earliness + observability + reversibility + impact) / 4

            # Determine intervention type
            if phase in ['Formation', 'Discovery']:
                intervention_type = 'Prevention/Education'
            elif phase in ['Conditioning', 'Enforcement']:
                intervention_type = 'Early Intervention'
            elif phase in ['Escalation', 'Entrapment', 'Crisis']:
                intervention_type = 'Crisis Response'
            else:
                intervention_type = 'Post-Crisis Support'

            # Recommended actions
            if phase == 'Formation':
                actions = [
                    'Education on healthy relationship patterns',
                    'Tech safety awareness training',
                    'Warning signs of control'
                ]
            elif phase == 'Discovery':
                actions = [
                    'Pattern recognition training',
                    'Tech safety audit',
                    'Relationship check-in'
                ]
            elif phase == 'Conditioning':
                actions = [
                    'Safety planning',
                    'Device security review',
                    'Support network activation'
                ]
            elif phase == 'Enforcement':
                actions = [
                    'Immediate safety assessment',
                    'Legal advocacy',
                    'Emergency resources',
                    'Tech forensics if needed'
                ]
            else:
                actions = [
                    'Crisis intervention',
                    'Safety planning',
                    'Legal/law enforcement',
                    'Shelter/relocation resources'
                ]

            interventions.append({
                'phase': phase,
                'timeline': phase_data['timeline'],
                'intervention_type': intervention_type,
                'leverage_score': round(leverage, 1),
                'leverage_rating': 'HIGH' if leverage >= 8 else 'MEDIUM' if leverage >= 5 else 'LOW',
                'recommended_actions': actions,
                'who_can_intervene': self._identify_interveners(phase),
                'observable_indicators': phase_data.get('observable_indicators', [])
            })

        return interventions

    def _identify_interveners(self, phase: str) -> List[str]:
        """Identify who can effectively intervene at each phase"""
        interveners = {
            'Formation': ['Friends', 'Family', 'Educators', 'Prevention Programs'],
            'Discovery': ['Friends', 'Family', 'Advocates', 'Tech Safety Specialists'],
            'Conditioning': ['Advocates', 'Counselors', 'Tech Safety Specialists', 'Legal Aid'],
            'Enforcement': ['Advocates', 'Law Enforcement', 'Legal Aid', 'Medical Providers'],
            'Escalation': ['Law Enforcement', 'Emergency Services', 'Shelters', 'Legal System'],
            'Entrapment': ['Law Enforcement', 'Shelters', 'Legal System', 'Medical Providers'],
            'Crisis': ['Emergency Services', 'Law Enforcement', 'Shelters', 'Medical Providers'],
            'Separation': ['Legal System', 'Advocates', 'Shelters', 'Law Enforcement'],
            'Recidivism': ['Law Enforcement', 'Legal System', 'Advocates', 'Protective Services']
        }

        return interveners.get(phase, ['Advocates', 'Counselors'])


# Usage
def main():
    generator = CrimeScriptGenerator()

    # Generate scripts for top patterns
    patterns = [
        'Smart Home Coercive Control',
        'Stalkerware Installation',
        'Financial Account Takeover',
        'Location Tracking'
    ]

    scripts = generator.generate_all_scripts(patterns)

    # Save all scripts
    with open('analytics/crime_scripts.json', 'w') as f:
        json.dump(scripts, f, indent=2)

    # Print one example
    print("=" * 60)
    print("SAFE CRIME SCRIPT EXAMPLE")
    print("=" * 60)

    script = scripts['Smart Home Coercive Control']
    print(f"\nPattern: {script['pattern_name']}")
    print(f"Description: {script['description']}")
    print(f"Typical Duration: {script['typical_duration']}")

    print("\n📋 BEHAVIORAL SEQUENCE:")

    for phase_data in script['phases'][:3]:  # First 3 phases
        print(f"\n{'='*60}")
        print(f"PHASE: {phase_data['phase']} ({phase_data['timeline']})")
        print(f"{'='*60}")

        print("\n👤 Perpetrator Actions:")
        for action in phase_data['perpetrator_actions']:
            print(f"  • {action}")

        print("\n😔 Victim Experience:")
        for exp in phase_data['victim_experience']:
            print(f"  • {exp}")

        print("\n🔍 Observable Indicators:")
        for indicator in phase_data['observable_indicators']:
            print(f"  • {indicator}")

    print("\n\n🎯 HIGHEST LEVERAGE INTERVENTIONS:")

    # Get interventions sorted by leverage
    interventions = sorted(
        script['interventions'],
        key=lambda x: x['leverage_score'],
        reverse=True
    )

    for intervention in interventions[:3]:
        print(f"\n{intervention['phase']} Phase (Leverage: {intervention['leverage_score']}/10 - {intervention['leverage_rating']})")
        print(f"  Type: {intervention['intervention_type']}")
        print(f"  Who: {', '.join(intervention['who_can_intervene'])}")
        print(f"  How:")
        for action in intervention['recommended_actions']:
            print(f"    • {action}")

    print(f"\n\n✅ Saved {len(scripts)} crime scripts to analytics/crime_scripts.json")

if __name__ == "__main__":
    main()
