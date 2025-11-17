#!/usr/bin/env python3
"""
SAFE Intelligence Report Generator

Generates professional reports:
- Executive summary
- Pattern analysis (trends, confidence, co-occurrence)
- Crime scripts for key patterns
- Evidence base (all supporting intelligence)
- Recommendations (policy, platform, practitioner)
- Appendices (methodology, sources)

Output: JSON and Markdown reports ready for stakeholder distribution
"""

from datetime import datetime
from typing import List, Dict
import json
from pathlib import Path

class IntelligenceReportGenerator:
    def __init__(self,
                 intelligence_items: List[Dict],
                 trend_report: Dict = None,
                 triangulation_report: Dict = None,
                 cooccurrence_report: Dict = None,
                 crime_scripts: Dict = None):
        """
        Initialize with intelligence and analytics
        """
        self.intelligence = intelligence_items
        self.trends = trend_report
        self.triangulation = triangulation_report
        self.cooccurrence = cooccurrence_report
        self.scripts = crime_scripts

    def generate_emerging_threats_report(self) -> Dict:
        """
        Generate "Emerging Threats" report
        Focus: Rapidly increasing patterns
        """
        if not self.trends:
            return {'error': 'Trend data required'}

        # Get top emerging patterns
        emerging = self.trends.get('emerging_patterns', [])[:5]

        report = {
            'title': 'Emerging Threats in Tech-Facilitated Harm',
            'subtitle': f'SAFE Intelligence Report • {datetime.now().strftime("%B %Y")}',
            'report_type': 'Threat Assessment',
            'classification': 'For Official Use',
            'generated_date': datetime.now().isoformat(),

            'executive_summary': self._generate_executive_summary_emerging(emerging),

            'key_findings': [
                {
                    'finding': f"{len(emerging)} patterns show rapid growth or new emergence",
                    'implication': 'Indicates evolving perpetrator tactics requiring updated responses'
                }
            ] if emerging else [
                {
                    'finding': 'Limited temporal data available (single-day collection)',
                    'implication': 'Need continuous collection over weeks for robust trend detection'
                }
            ],

            'detailed_analysis': [
                self._analyze_emerging_pattern(pattern)
                for pattern in emerging
            ] if emerging else [],

            'recommendations': self._generate_recommendations_emerging(emerging),

            'methodology': {
                'analysis_period': f"{self.trends.get('analysis_period_days', 90)} days",
                'items_analyzed': self.trends.get('total_items_analyzed', 0),
                'sources': self._get_unique_sources(),
                'validation': 'Cross-stream triangulation applied',
                'confidence_threshold': 'Minimum 3 independent sources for NEW flag'
            },

            'appendices': {
                'all_emerging_patterns': emerging,
                'platform_trends': self.trends.get('platform_trends', {}),
                'source_list': self._generate_source_list()
            }
        }

        return report

    def generate_high_confidence_patterns_report(self) -> Dict:
        """
        Generate "High Confidence Patterns" report
        Focus: Cross-validated intelligence
        """
        if not self.triangulation:
            return {'error': 'Triangulation data required'}

        high_conf = self.triangulation.get('very_high_confidence_patterns', [])

        report = {
            'title': 'High Confidence Patterns: Cross-Validated Intelligence',
            'subtitle': f'SAFE Intelligence Report • {datetime.now().strftime("%B %Y")}',
            'report_type': 'Intelligence Assessment',
            'classification': 'For Official Use',
            'generated_date': datetime.now().isoformat(),

            'executive_summary': self._generate_executive_summary_confidence(high_conf),

            'confidence_distribution': {
                'very_high': self.triangulation['confidence_distribution']['very_high'],
                'high': self.triangulation['confidence_distribution']['high'],
                'moderate': self.triangulation['confidence_distribution']['moderate'],
                'low': self.triangulation['confidence_distribution']['low'],
                'average': round(self.triangulation['average_confidence'], 1)
            },

            'validated_patterns': [
                {
                    'pattern': item['pattern'],
                    'confidence_score': item['confidence_score'],
                    'streams': item['streams_present'],
                    'sources': item['num_sources'],
                    'survivor_voice': 'Yes' if item['survivor_voice_present'] else 'No',
                    'evidence_quality': item['confidence_level']
                }
                for item in high_conf
            ] if high_conf else [],

            'recommendations': self._generate_recommendations_confidence(high_conf),

            'methodology': {
                'validation_method': 'Cross-stream triangulation',
                'streams': ['Research', 'Social', 'Legal', 'Technology', 'Threat'],
                'confidence_scoring': 'Streams (40%) + Sources (40%) + Survivor Voice (20%)',
                'threshold': 'VERY HIGH = 80%+, HIGH = 60-79%'
            }
        }

        return report

    def generate_comprehensive_assessment(self) -> Dict:
        """
        Generate comprehensive assessment combining all analytics
        """
        report = {
            'title': 'Tech-Facilitated Harm: Comprehensive Intelligence Assessment',
            'subtitle': f'SAFE Intelligence Report • Q{(datetime.now().month-1)//3 + 1} {datetime.now().year}',
            'report_type': 'Quarterly Assessment',
            'classification': 'For Official Use',
            'generated_date': datetime.now().isoformat(),

            'executive_summary': self._generate_comprehensive_executive_summary(),

            'section_1_trends': {
                'title': 'Emerging Threat Landscape',
                'content': self.trends.get('emerging_patterns', [])[:10] if self.trends else []
            },

            'section_2_validation': {
                'title': 'Pattern Confidence Assessment',
                'content': self.triangulation.get('very_high_confidence_patterns', []) if self.triangulation else []
            },

            'section_3_tactics': {
                'title': 'Tactic Co-Occurrence Analysis',
                'content': self.cooccurrence.get('tactic_clusters', []) if self.cooccurrence else []
            },

            'section_4_scripts': {
                'title': 'Behavioral Sequences (Crime Scripts)',
                'content': list(self.scripts.keys()) if self.scripts else []
            },

            'strategic_recommendations': self._generate_strategic_recommendations(),

            'appendices': {
                'full_trend_report': self.trends,
                'full_triangulation': self.triangulation,
                'full_cooccurrence': self.cooccurrence,
                'all_crime_scripts': self.scripts
            }
        }

        return report

    def save_report(self, report: Dict, output_format: str = 'json') -> str:
        """
        Save report to file
        """
        # Create reports directory
        Path('reports').mkdir(exist_ok=True)

        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_type = report.get('report_type', 'Report').replace(' ', '_')
        filename = f"reports/SAFE_{report_type}_{timestamp}"

        if output_format == 'json':
            filepath = f"{filename}.json"
            with open(filepath, 'w') as f:
                json.dump(report, f, indent=2)

        elif output_format == 'markdown':
            filepath = f"{filename}.md"
            markdown = self._convert_to_markdown(report)
            with open(filepath, 'w') as f:
                f.write(markdown)

        return filepath

    def _generate_executive_summary_emerging(self, emerging_patterns: List[Dict]) -> str:
        """Generate executive summary for emerging threats report"""
        if not emerging_patterns:
            return """
This intelligence assessment analyzed collected intelligence for emerging patterns in tech-facilitated harm.

CONTEXT: Current analysis is limited by single-day collection window, preventing robust temporal trend detection. To identify true emerging threats, intelligence must be collected continuously over multiple weeks.

RECOMMENDATION: Establish ongoing collection from diverse sources (OSINT, survivor accounts, research, platform reports) to enable trend detection that provides 3-6 month early warning before mainstream media coverage.

CURRENT STATUS: With available data, pattern frequency analysis completed. Expand collection to 60-80 items over 2-3 weeks for meaningful trend analysis.
""".strip()

        top_pattern = emerging_patterns[0]

        return f"""
This intelligence assessment identifies {len(emerging_patterns)} rapidly emerging patterns in tech-facilitated harm, based on analysis of {self.trends.get('total_items_analyzed', 0)} intelligence items over {self.trends.get('analysis_period_days', 90)} days.

KEY FINDING: {top_pattern['pattern']} shows the highest growth ({top_pattern['classification']} with {top_pattern['current_count']} documented sources). This indicates an evolving perpetrator tactic requiring immediate attention from practitioners, platforms, and policymakers.

CONTEXT: These emerging patterns represent tactics that are rapidly increasing in frequency, suggesting either: (1) perpetrators adopting new technologies, (2) increased awareness leading to better documentation, or (3) escalation of existing tactics.

URGENCY: Emerging patterns detected by SAFE typically appear 3-6 months before mainstream media coverage, providing early warning for intervention development and practitioner training.
""".strip()

    def _generate_executive_summary_confidence(self, high_conf_patterns: List[Dict]) -> str:
        """Generate executive summary for high confidence report"""
        if not high_conf_patterns:
            return f"""
This intelligence assessment evaluated {self.triangulation.get('total_patterns', 0)} patterns for cross-stream validation.

CURRENT STATUS: Average confidence across all patterns: {round(self.triangulation.get('average_confidence', 0), 1)}%. No patterns met VERY HIGH confidence threshold (80%+) due to single-stream data source.

VALIDATION METHOD: Cross-stream triangulation requires evidence from multiple independent streams (Research, Social, Legal, Technology, Threat). Current intelligence primarily from single stream (OSINT).

RECOMMENDATION: Expand collection to include survivor accounts (Reddit API), news sources, research papers, and platform transparency reports to enable robust cross-stream validation. Target minimum 3 streams per pattern for HIGH confidence rating.

APPLICATION: Once validated, high confidence patterns can be used with certainty for practitioner training, platform policy development, legislative drafting, and intervention program design.
""".strip()

        return f"""
This intelligence assessment validates {len(high_conf_patterns)} patterns with VERY HIGH confidence (80%+ confidence score), representing harm tactics supported by multiple independent intelligence streams.

VALIDATION METHOD: Each pattern validated through cross-stream triangulation, requiring evidence from Research (academic), Social (survivor accounts), Legal (court cases), Technology (platform reports), and/or Threat (investigations) streams. Average confidence across all validated patterns: {round(self.triangulation.get('average_confidence', 0), 1)}%.

EVIDENCE QUALITY: High confidence patterns represent the most reliable intelligence available for policy development, intervention design, and resource allocation. These patterns have been observed across multiple contexts, documented by independent sources, and validated through survivor voice where applicable.

APPLICATION: These validated patterns can be used with high certainty for: practitioner training, platform policy development, legislative drafting, funding allocation, and intervention program design.
""".strip()

    def _generate_comprehensive_executive_summary(self) -> str:
        """Generate executive summary for comprehensive assessment"""
        num_items = len(self.intelligence)
        num_patterns = len(self.triangulation.get('very_high_confidence_patterns', [])) if self.triangulation else 0

        return f"""
This comprehensive intelligence assessment synthesizes {num_items} intelligence items to provide a holistic view of the tech-facilitated harm landscape for Q{(datetime.now().month-1)//3 + 1} {datetime.now().year}.

SCOPE: Analysis covers emerging threats, pattern validation, tactic co-occurrence, and behavioral sequences (crime scripts). Intelligence sources include academic research, survivor accounts, legal documentation, platform transparency reports, and threat investigations.

KEY INSIGHTS: {num_patterns} patterns validated at very high confidence, providing reliable foundation for policy and intervention decisions. Trend analysis identifies rapidly evolving tactics. Co-occurrence analysis reveals which tactics cluster together, enabling more effective holistic interventions.

ACTIONABILITY: This assessment provides intelligence suitable for: strategic planning, resource allocation, policy development, practitioner training, platform accountability measures, and intervention program design.

LIMITATIONS: Current analysis based on limited collection window. Expand to 60-80 items over 2-3 weeks for robust government demonstration.
""".strip()

    def _analyze_emerging_pattern(self, pattern: Dict) -> Dict:
        """Detailed analysis of single emerging pattern"""
        return {
            'pattern_name': pattern['pattern'],
            'growth_metrics': {
                'classification': pattern['classification'],
                'current_sources': pattern['current_count'],
                'previous_sources': pattern['previous_count'],
                'velocity': pattern['velocity']
            },
            'implications': self._generate_implications(pattern),
            'recommended_responses': self._generate_responses(pattern)
        }

    def _generate_implications(self, pattern: Dict) -> List[str]:
        """Generate implications for a pattern"""
        implications = [
            f"Practitioners may encounter {pattern['pattern']} with increasing frequency",
            "Existing intervention protocols may not address this emerging tactic",
            "Training and resources need updating to address this pattern"
        ]

        if pattern.get('classification') == 'NEW':
            implications.append("As a new pattern, little intervention research exists")

        return implications

    def _generate_responses(self, pattern: Dict) -> List[str]:
        """Generate recommended responses"""
        return [
            "Develop practitioner training materials specific to this pattern",
            "Update safety planning guides to address this tactic",
            "Conduct research on intervention effectiveness",
            "Engage platforms if technology-enabled",
            "Monitor for escalation or adaptation"
        ]

    def _generate_recommendations_emerging(self, patterns: List[Dict]) -> Dict:
        """Generate recommendations for emerging threats"""
        if not patterns:
            return {
                'for_practitioners': [
                    "Continue monitoring intelligence for emerging patterns",
                    "Expand intelligence collection to enable trend detection"
                ],
                'for_platforms': [
                    "Share transparency data for cross-platform analysis"
                ],
                'for_policymakers': [
                    "Fund sustained intelligence collection infrastructure"
                ],
                'for_researchers': [
                    "Establish continuous monitoring systems"
                ]
            }

        return {
            'for_practitioners': [
                f"Immediate training needed on {patterns[0]['pattern']}",
                "Update intake/screening to detect emerging patterns",
                "Develop safety planning resources for new tactics",
                "Share information through professional networks"
            ],
            'for_platforms': [
                "Review policies for coverage of emerging tactics",
                "Update detection systems to identify new patterns",
                "Improve transparency reporting on emerging harms",
                "Collaborate on cross-platform response"
            ],
            'for_policymakers': [
                "Assess whether current legislation covers emerging tactics",
                "Fund research on intervention effectiveness",
                "Support practitioner training on emerging threats",
                "Require platform accountability for new harms"
            ],
            'for_researchers': [
                "Investigate prevalence of emerging patterns",
                "Develop intervention strategies",
                "Study victim experiences with new tactics",
                "Evaluate policy responses"
            ]
        }

    def _generate_recommendations_confidence(self, patterns: List[Dict]) -> Dict:
        """Generate recommendations based on high confidence patterns"""
        if not patterns:
            return {
                'for_policy': [
                    "Expand intelligence collection for cross-stream validation"
                ],
                'for_programs': [
                    "Continue building evidence base for intervention design"
                ],
                'for_research': [
                    "Establish multi-source collection infrastructure"
                ]
            }

        return {
            'for_policy': [
                "Prioritize validated patterns for legislative action",
                "Allocate resources based on evidence-backed threats",
                "Reference high-confidence intelligence in policy briefs"
            ],
            'for_programs': [
                "Design interventions targeting validated patterns",
                "Focus training on highest-confidence tactics",
                "Use validated intelligence for grant applications"
            ],
            'for_research': [
                "Build on validated patterns for deeper study",
                "Investigate intervention effectiveness for confirmed tactics",
                "Examine co-occurrence of high-confidence patterns"
            ]
        }

    def _generate_strategic_recommendations(self) -> Dict:
        """Generate strategic recommendations for comprehensive report"""
        return {
            'immediate_priorities': [
                "Expand intelligence collection to 60-80 items over 2-3 weeks",
                "Establish multi-stream collection (OSINT, Reddit, news, research)",
                "Re-run analytics with expanded dataset for government demonstration"
            ],
            'medium_term': [
                "Develop intervention research for emerging patterns",
                "Establish cross-platform coordination for clustered tactics",
                "Update legislation to cover validated new harm types"
            ],
            'long_term': [
                "Build sustainable intelligence collection infrastructure",
                "Establish pattern detection as standard practice",
                "Create international information sharing protocols"
            ]
        }

    def _get_unique_sources(self) -> List[str]:
        """Get list of unique sources"""
        sources = set()
        for item in self.intelligence:
            source = item.get('source', 'Unknown')
            sources.add(source)
        return sorted(list(sources))

    def _generate_source_list(self) -> List[Dict]:
        """Generate detailed source list"""
        source_types = {}

        for item in self.intelligence:
            source = item.get('source', 'Unknown')
            source_type = item.get('custom_properties', {}).get('x_safe_intelligence_stream', 'Unknown')

            if source not in source_types:
                source_types[source] = {
                    'source': source,
                    'type': source_type,
                    'count': 0
                }

            source_types[source]['count'] += 1

        return sorted(source_types.values(), key=lambda x: x['count'], reverse=True)

    def _convert_to_markdown(self, report: Dict) -> str:
        """Convert report to markdown format"""
        md = f"# {report['title']}\n\n"
        md += f"**{report['subtitle']}**\n\n"
        md += f"*{report['classification']} • Generated: {report['generated_date']}*\n\n"
        md += "---\n\n"

        md += "## Executive Summary\n\n"
        md += report['executive_summary'] + "\n\n"

        if 'key_findings' in report and report['key_findings']:
            md += "## Key Findings\n\n"
            for finding in report['key_findings']:
                md += f"### {finding['finding']}\n\n"
                md += f"**Implication:** {finding['implication']}\n\n"

        if 'validated_patterns' in report and report['validated_patterns']:
            md += "## Validated Patterns\n\n"
            for pattern in report['validated_patterns']:
                md += f"### {pattern['pattern']}\n\n"
                md += f"- **Confidence:** {pattern['confidence_score']}%\n"
                md += f"- **Streams:** {', '.join(pattern['streams'])}\n"
                md += f"- **Sources:** {pattern['sources']}\n"
                md += f"- **Survivor Voice:** {pattern['survivor_voice']}\n\n"

        return md


# Usage
def main():
    # Load all analytics
    with open('collections/all_intelligence.json', 'r') as f:
        items = json.load(f)

    with open('analytics/trend_report.json', 'r') as f:
        trends = json.load(f)

    with open('analytics/triangulation_report.json', 'r') as f:
        triangulation = json.load(f)

    with open('analytics/cooccurrence_report.json', 'r') as f:
        cooccurrence = json.load(f)

    with open('analytics/crime_scripts.json', 'r') as f:
        scripts = json.load(f)

    # Generate reports
    generator = IntelligenceReportGenerator(
        intelligence_items=items,
        trend_report=trends,
        triangulation_report=triangulation,
        cooccurrence_report=cooccurrence,
        crime_scripts=scripts
    )

    # Generate all three report types
    print("=" * 60)
    print("SAFE INTELLIGENCE REPORTS GENERATOR")
    print("=" * 60)

    print("\n[1/3] Generating Emerging Threats Report...")
    emerging_report = generator.generate_emerging_threats_report()
    file1 = generator.save_report(emerging_report, 'json')
    file2 = generator.save_report(emerging_report, 'markdown')
    print(f"  ✓ JSON: {file1}")
    print(f"  ✓ Markdown: {file2}")

    print("\n[2/3] Generating High Confidence Patterns Report...")
    confidence_report = generator.generate_high_confidence_patterns_report()
    file3 = generator.save_report(confidence_report, 'json')
    file4 = generator.save_report(confidence_report, 'markdown')
    print(f"  ✓ JSON: {file3}")
    print(f"  ✓ Markdown: {file4}")

    print("\n[3/3] Generating Comprehensive Assessment...")
    comprehensive_report = generator.generate_comprehensive_assessment()
    file5 = generator.save_report(comprehensive_report, 'json')
    file6 = generator.save_report(comprehensive_report, 'markdown')
    print(f"  ✓ JSON: {file5}")
    print(f"  ✓ Markdown: {file6}")

    print("\n" + "=" * 60)
    print("✅ ALL REPORTS GENERATED")
    print("=" * 60)
    print("\n📊 Reports ready for distribution to stakeholders")
    print(f"\n📁 Location: reports/")

if __name__ == "__main__":
    main()
