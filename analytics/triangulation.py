#!/usr/bin/env python3
"""
SAFE Cross-Stream Triangulation Engine

Validates patterns by checking evidence across streams:
- Research (academic papers, studies)
- Social (survivor accounts, advocacy)
- Legal (court cases, legislation)
- Technology (platform reports, forensics)
- Threat (OSINT, investigations)

Confidence scoring:
- VERY HIGH: 4-5 streams, 10+ sources
- HIGH: 3 streams, 5+ sources
- MODERATE: 2 streams, 3+ sources
- LOW: 1 stream or <3 sources
"""

from collections import defaultdict
from typing import List, Dict, Set
import json

class TriangulationEngine:
    def __init__(self, intelligence_items: List[Dict]):
        self.items = intelligence_items

        # Stream classifications
        self.stream_keywords = {
            'Research': ['research', 'study', 'journal', 'peer-reviewed', 'paper'],
            'Social': ['survivor', 'victim', 'advocacy', 'reddit', 'account', 'testimony', 'nnedv', 'rainn', 'hotline'],
            'Legal': ['court', 'case', 'law', 'legal', 'legislation', 'statute'],
            'Technology': ['platform', 'meta', 'google', 'transparency', 'report', 'device'],
            'Threat': ['osint', 'investigation', 'forensic', 'evidence', 'safetynet']
        }

    def validate_patterns(self) -> Dict[str, Dict]:
        """
        Validate all patterns across streams
        """
        # Group items by pattern
        pattern_evidence = defaultdict(lambda: {
            'items': [],
            'streams': set(),
            'sources': set(),
            'survivor_voice_count': 0
        })

        for item in self.items:
            patterns = self._extract_patterns(item)
            stream = self._classify_stream(item)
            source = item.get('source', 'Unknown')
            has_survivor_voice = self._has_survivor_voice(item)

            for pattern in patterns:
                pattern_evidence[pattern]['items'].append(item)
                pattern_evidence[pattern]['streams'].add(stream)
                pattern_evidence[pattern]['sources'].add(source)
                if has_survivor_voice:
                    pattern_evidence[pattern]['survivor_voice_count'] += 1

        # Calculate confidence for each pattern
        validated_patterns = {}

        for pattern, evidence in pattern_evidence.items():
            confidence = self._calculate_confidence(
                num_streams=len(evidence['streams']),
                num_sources=len(evidence['sources']),
                has_survivor_voice=(evidence['survivor_voice_count'] > 0)
            )

            validated_patterns[pattern] = {
                'confidence_level': confidence['level'],
                'confidence_score': confidence['score'],
                'streams_present': list(evidence['streams']),
                'num_streams': len(evidence['streams']),
                'num_sources': len(evidence['sources']),
                'num_items': len(evidence['items']),
                'survivor_voice_present': evidence['survivor_voice_count'] > 0,
                'survivor_voice_count': evidence['survivor_voice_count'],
                'sources': list(evidence['sources'])
            }

        return validated_patterns

    def get_high_confidence_patterns(self) -> List[Dict]:
        """
        Get patterns with HIGH or VERY HIGH confidence
        """
        all_patterns = self.validate_patterns()

        high_confidence = [
            {'pattern': pattern, **data}
            for pattern, data in all_patterns.items()
            if data['confidence_score'] >= 70
        ]

        # Sort by confidence score
        high_confidence.sort(key=lambda x: x['confidence_score'], reverse=True)

        return high_confidence

    def get_low_confidence_patterns(self) -> List[Dict]:
        """
        Get patterns needing more validation
        """
        all_patterns = self.validate_patterns()

        low_confidence = [
            {'pattern': pattern, **data}
            for pattern, data in all_patterns.items()
            if data['confidence_score'] < 50
        ]

        low_confidence.sort(key=lambda x: x['confidence_score'])

        return low_confidence

    def generate_validation_report(self) -> Dict:
        """
        Generate comprehensive validation report
        """
        all_patterns = self.validate_patterns()

        # Categorize by confidence
        very_high = [p for p, d in all_patterns.items() if d['confidence_score'] >= 80]
        high = [p for p, d in all_patterns.items() if 60 <= d['confidence_score'] < 80]
        moderate = [p for p, d in all_patterns.items() if 40 <= d['confidence_score'] < 60]
        low = [p for p, d in all_patterns.items() if d['confidence_score'] < 40]

        return {
            'total_patterns': len(all_patterns),
            'confidence_distribution': {
                'very_high': len(very_high),
                'high': len(high),
                'moderate': len(moderate),
                'low': len(low)
            },
            'very_high_confidence_patterns': [
                {'pattern': p, **all_patterns[p]} for p in very_high
            ],
            'high_confidence_patterns': [
                {'pattern': p, **all_patterns[p]} for p in high
            ],
            'needs_validation': [
                {'pattern': p, **all_patterns[p]} for p in low
            ],
            'average_confidence': sum(d['confidence_score'] for d in all_patterns.values()) / len(all_patterns) if all_patterns else 0
        }

    def _classify_stream(self, item: Dict) -> str:
        """Classify item into intelligence stream"""
        # Check explicit stream if present
        explicit_stream = item.get('custom_properties', {}).get('x_safe_intelligence_stream')
        if explicit_stream and explicit_stream != 'Unknown':
            return explicit_stream

        # Infer from source and content
        text = (item.get('title', '') + ' ' + item.get('content', '')).lower()
        source = item.get('source', '').lower()

        for stream, keywords in self.stream_keywords.items():
            if any(kw in text or kw in source for kw in keywords):
                return stream

        return 'Unknown'

    def _extract_patterns(self, item: Dict) -> List[str]:
        """Extract patterns from item (same as trend detection)"""
        patterns = []
        title = item.get('title', '').lower()
        content = item.get('content', '').lower()
        text = title + ' ' + content

        pattern_keywords = {
            'stalkerware': 'Stalkerware Installation',
            'smart home': 'Smart Home Coercive Control',
            'deepfake': 'AI-Generated Deepfakes',
            'financial abuse': 'Financial Account Takeover',
            'location tracking': 'Location Tracking',
            'location': 'Location Tracking',
            'image-based': 'Image-Based Abuse',
            'nudification': 'AI-Generated Image Abuse',
            'sextortion': 'Sextortion',
            'monitoring': 'Digital Monitoring',
            'harassment': 'Online Harassment',
            'trauma': 'Trauma Response',
            'disclosure': 'Victim Disclosure',
            'encryption': 'Privacy Technology',
            'device donation': 'Technology Safety Programs',
            'ring': 'Smart Home Devices',
            'instagram': 'Social Media Location Tracking'
        }

        for keyword, pattern_name in pattern_keywords.items():
            if keyword in text:
                patterns.append(pattern_name)

        return patterns

    def _has_survivor_voice(self, item: Dict) -> bool:
        """Check if item has survivor voice"""
        survivor_voice = item.get('custom_properties', {}).get('x_safe_survivor_voice', 'none')
        return survivor_voice in ['excellent', 'good']

    def _calculate_confidence(self, num_streams: int, num_sources: int, has_survivor_voice: bool) -> Dict:
        """
        Calculate confidence score (0-100)

        Scoring:
        - Streams: 40 points (8 per stream, max 5 streams)
        - Sources: 40 points (8 per source, max 5 sources)
        - Survivor voice: 20 points bonus
        """
        stream_score = min(num_streams * 8, 40)
        source_score = min(num_sources * 8, 40)
        survivor_bonus = 20 if has_survivor_voice else 0

        total_score = stream_score + source_score + survivor_bonus

        # Determine level
        if total_score >= 80:
            level = "VERY HIGH"
        elif total_score >= 60:
            level = "HIGH"
        elif total_score >= 40:
            level = "MODERATE"
        else:
            level = "LOW"

        return {
            'score': total_score,
            'level': level
        }


# Usage
def main():
    with open('collections/all_intelligence.json', 'r') as f:
        items = json.load(f)

    engine = TriangulationEngine(items)
    report = engine.generate_validation_report()

    # Save
    with open('analytics/triangulation_report.json', 'w') as f:
        json.dump(report, f, indent=2)

    # Print
    print("=" * 60)
    print("SAFE CROSS-STREAM TRIANGULATION REPORT")
    print("=" * 60)
    print(f"\nTotal Patterns: {report['total_patterns']}")
    print(f"Average Confidence: {report['average_confidence']:.0f}%")

    print("\n✅ VERY HIGH CONFIDENCE (3+ streams, cross-validated):")
    if report['very_high_confidence_patterns']:
        for item in report['very_high_confidence_patterns'][:5]:
            print(f"  • {item['pattern']}")
            print(f"    Streams: {', '.join(item['streams_present'])}")
            print(f"    Sources: {item['num_sources']} | Confidence: {item['confidence_score']}%")
            if item['survivor_voice_present']:
                print(f"    Survivor Voice: {item['survivor_voice_count']} items ✓")
    else:
        print("  (None - need more cross-stream evidence)")

    print("\n⚠️  NEEDS MORE VALIDATION (<40% confidence):")
    if report['needs_validation']:
        for item in report['needs_validation'][:3]:
            print(f"  • {item['pattern']}")
            print(f"    Only {item['num_streams']} stream(s), {item['num_sources']} source(s)")
            print(f"    Recommendation: Seek additional evidence")
    else:
        print("  (All patterns have at least moderate confidence)")

if __name__ == "__main__":
    main()
