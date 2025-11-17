#!/usr/bin/env python3
"""
SAFE Master Analytics Runner

Runs complete Phase 4B analytics pipeline:
1. Trend Detection
2. Cross-Stream Triangulation
3. Pattern Co-Occurrence
4. Crime Scripts Generation
5. Intelligence Report Generation

All rule-based analytics in one command.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from analytics.trend_detection import TrendDetectionEngine
from analytics.triangulation import TriangulationEngine
from analytics.cooccurrence import CooccurrenceEngine
from analytics.crime_scripts import CrimeScriptGenerator
from analytics.report_generator import IntelligenceReportGenerator
import json

def main():
    print("=" * 70)
    print("SAFE PHASE 4B ADVANCED ANALYTICS - MASTER RUNNER")
    print("=" * 70)
    print("\n🚀 Running complete analytics pipeline...\n")

    # Load intelligence
    print("[Step 1/6] Loading intelligence items...")
    try:
        with open('collections/all_intelligence.json', 'r') as f:
            items = json.load(f)
        print(f"           ✓ Loaded {len(items)} intelligence items\n")
    except FileNotFoundError:
        print("           ✗ Error: No intelligence data found")
        print("           Run: ./venv/bin/python3 analytics/data_loader.py first")
        return

    # Run Trend Detection
    print("[Step 2/6] Running Trend Detection...")
    trend_engine = TrendDetectionEngine(items)
    trend_report = trend_engine.generate_trend_report()
    with open('analytics/trend_report.json', 'w') as f:
        json.dump(trend_report, f, indent=2)
    print(f"           ✓ Detected {len(trend_report['emerging_patterns'])} emerging patterns")
    print(f"           ✓ Saved: analytics/trend_report.json\n")

    # Run Triangulation
    print("[Step 3/6] Running Cross-Stream Triangulation...")
    triangulation_engine = TriangulationEngine(items)
    triangulation_report = triangulation_engine.generate_validation_report()
    with open('analytics/triangulation_report.json', 'w') as f:
        json.dump(triangulation_report, f, indent=2)
    print(f"           ✓ Validated {triangulation_report['total_patterns']} patterns")
    print(f"           ✓ Average confidence: {triangulation_report['average_confidence']:.0f}%")
    print(f"           ✓ Saved: analytics/triangulation_report.json\n")

    # Run Co-Occurrence
    print("[Step 4/6] Running Pattern Co-Occurrence Analysis...")
    cooccurrence_engine = CooccurrenceEngine(items)
    cooccurrence_report = cooccurrence_engine.generate_cooccurrence_report()
    with open('analytics/cooccurrence_report.json', 'w') as f:
        json.dump(cooccurrence_report, f, indent=2)
    print(f"           ✓ Found {len(cooccurrence_report['tactic_clusters'])} tactic clusters")
    print(f"           ✓ Identified {len(cooccurrence_report['gateway_patterns'])} gateway patterns")
    print(f"           ✓ Saved: analytics/cooccurrence_report.json\n")

    # Generate Crime Scripts
    print("[Step 5/6] Generating Crime Scripts...")
    script_generator = CrimeScriptGenerator()
    patterns = [
        'Smart Home Coercive Control',
        'Stalkerware Installation',
        'Financial Account Takeover',
        'Location Tracking'
    ]
    crime_scripts = script_generator.generate_all_scripts(patterns)
    with open('analytics/crime_scripts.json', 'w') as f:
        json.dump(crime_scripts, f, indent=2)
    print(f"           ✓ Generated {len(crime_scripts)} behavioral sequences")
    print(f"           ✓ Saved: analytics/crime_scripts.json\n")

    # Generate Intelligence Reports
    print("[Step 6/6] Generating Intelligence Reports...")
    report_generator = IntelligenceReportGenerator(
        intelligence_items=items,
        trend_report=trend_report,
        triangulation_report=triangulation_report,
        cooccurrence_report=cooccurrence_report,
        crime_scripts=crime_scripts
    )

    # Generate all three report types
    emerging_report = report_generator.generate_emerging_threats_report()
    file1 = report_generator.save_report(emerging_report, 'json')
    file2 = report_generator.save_report(emerging_report, 'markdown')

    confidence_report = report_generator.generate_high_confidence_patterns_report()
    file3 = report_generator.save_report(confidence_report, 'json')
    file4 = report_generator.save_report(confidence_report, 'markdown')

    comprehensive_report = report_generator.generate_comprehensive_assessment()
    file5 = report_generator.save_report(comprehensive_report, 'json')
    file6 = report_generator.save_report(comprehensive_report, 'markdown')

    print(f"           ✓ Emerging Threats Report (JSON + Markdown)")
    print(f"           ✓ High Confidence Patterns Report (JSON + Markdown)")
    print(f"           ✓ Comprehensive Assessment (JSON + Markdown)")
    print(f"           ✓ Saved: reports/\n")

    # Summary
    print("=" * 70)
    print("✅ ANALYTICS PIPELINE COMPLETE")
    print("=" * 70)
    print(f"\n📊 RESULTS:")
    print(f"   Intelligence Items: {len(items)}")
    print(f"   Emerging Patterns: {len(trend_report['emerging_patterns'])}")
    print(f"   Validated Patterns: {triangulation_report['total_patterns']}")
    print(f"   Tactic Clusters: {len(cooccurrence_report['tactic_clusters'])}")
    print(f"   Gateway Patterns: {len(cooccurrence_report['gateway_patterns'])}")
    print(f"   Crime Scripts: {len(crime_scripts)}")
    print(f"   Intelligence Reports: 3 (6 files)")

    print(f"\n📁 OUTPUT LOCATIONS:")
    print(f"   Analytics: analytics/*.json")
    print(f"   Reports: reports/SAFE_*.json|md")

    print("\n" + "=" * 70)
    print("🎯 All analytics ready for government demonstration")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
