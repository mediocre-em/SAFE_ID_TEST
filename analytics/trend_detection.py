#!/usr/bin/env python3
"""
SAFE Trend Detection System

Analyzes intelligence items over time to identify:
- Rapidly emerging patterns (>100% growth)
- Declining patterns (being addressed/fading)
- Stable patterns (endemic issues)
- Platform trends (which enablers increasing)
"""

from datetime import datetime, timedelta
from collections import defaultdict, Counter
import json
from typing import List, Dict, Tuple

class TrendDetectionEngine:
    def __init__(self, intelligence_items: List[Dict]):
        """
        Initialize with intelligence items (Notes from OpenCTI)

        Expected format:
        {
            'title': str,
            'content': str,
            'created': datetime,
            'labels': List[str],
            'custom_properties': {
                'x_safe_questions': List[str],
                'x_safe_harm_category': List[str]
            }
        }
        """
        self.items = intelligence_items
        self.analysis_window = 90  # days

    def detect_emerging_patterns(self) -> List[Dict]:
        """
        Identify patterns showing rapid growth
        """
        now = datetime.now()
        cutoff = now - timedelta(days=self.analysis_window)

        # Split into time periods
        period1_end = now - timedelta(days=45)  # Days 45-90
        period2_start = now - timedelta(days=45)  # Days 0-45

        # Count pattern mentions by period
        period1_patterns = Counter()
        period2_patterns = Counter()

        for item in self.items:
            item_date = self._parse_date(item['created'])

            if item_date < cutoff:
                continue

            # Extract patterns from item
            patterns = self._extract_patterns(item)

            if item_date < period1_end:
                period1_patterns.update(patterns)
            else:
                period2_patterns.update(patterns)

        # Calculate growth rates
        emerging = []

        for pattern in period2_patterns:
            count_p1 = period1_patterns.get(pattern, 0)
            count_p2 = period2_patterns[pattern]

            if count_p1 == 0 and count_p2 >= 3:
                # New pattern with multiple sources
                growth_rate = "NEW"
                velocity = count_p2
            elif count_p1 > 0:
                growth_rate = ((count_p2 - count_p1) / count_p1) * 100
                velocity = count_p2 - count_p1
            else:
                continue

            # Flag rapidly emerging (>50% growth or new with 3+ sources)
            if growth_rate == "NEW" or (isinstance(growth_rate, float) and growth_rate > 50):
                emerging.append({
                    'pattern': pattern,
                    'growth_rate': growth_rate,
                    'velocity': velocity,
                    'current_count': count_p2,
                    'previous_count': count_p1,
                    'classification': 'NEW' if growth_rate == "NEW" else 'RAPIDLY_EMERGING'
                })

        # Sort by growth rate
        emerging.sort(key=lambda x: x['current_count'], reverse=True)

        return emerging

    def detect_platform_trends(self) -> Dict[str, List[Dict]]:
        """
        Identify which platforms are trending as enablers
        """
        now = datetime.now()
        cutoff = now - timedelta(days=self.analysis_window)

        platform_timeline = defaultdict(list)

        for item in self.items:
            item_date = self._parse_date(item['created'])

            if item_date < cutoff:
                continue

            # Extract platform mentions
            platforms = self._extract_platforms(item)

            for platform in platforms:
                platform_timeline[platform].append(item_date)

        # Calculate trends
        trends = {}

        for platform, dates in platform_timeline.items():
            dates.sort()

            # Split into periods
            period1_end = now - timedelta(days=45)
            period1_count = sum(1 for d in dates if d < period1_end)
            period2_count = sum(1 for d in dates if d >= period1_end)

            if period1_count > 0:
                growth = ((period2_count - period1_count) / period1_count) * 100
            else:
                growth = "NEW" if period2_count >= 2 else 0

            trends[platform] = {
                'total_mentions': len(dates),
                'recent_mentions': period2_count,
                'growth_rate': growth,
                'first_seen': dates[0].isoformat(),
                'last_seen': dates[-1].isoformat()
            }

        # Sort by recent activity
        sorted_trends = sorted(
            trends.items(),
            key=lambda x: x[1]['recent_mentions'],
            reverse=True
        )

        return dict(sorted_trends[:10])  # Top 10

    def generate_trend_report(self) -> Dict:
        """
        Generate comprehensive trend analysis report
        """
        return {
            'analysis_period_days': self.analysis_window,
            'total_items_analyzed': len(self.items),
            'emerging_patterns': self.detect_emerging_patterns(),
            'platform_trends': self.detect_platform_trends(),
            'generated_at': datetime.now().isoformat()
        }

    def _parse_date(self, date_str) -> datetime:
        """Parse date string to datetime"""
        if isinstance(date_str, datetime):
            return date_str
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            return datetime.now()

    def _extract_patterns(self, item: Dict) -> List[str]:
        """
        Extract pattern names from item
        Looks in title, labels, harm categories
        """
        patterns = []

        # From title
        title = item.get('title', '').lower()
        content = item.get('content', '').lower()
        text = title + ' ' + content

        # Common pattern keywords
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
            'account takeover': 'Account Takeover',
            'monitoring': 'Digital Monitoring',
            'cryptocurrency': 'Cryptocurrency Financial Abuse',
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

        # From harm categories
        harm_cats = item.get('custom_properties', {}).get('x_safe_harm_category', [])
        if isinstance(harm_cats, list):
            patterns.extend(harm_cats)

        return list(set(patterns))  # Deduplicate

    def _extract_platforms(self, item: Dict) -> List[str]:
        """
        Extract platform mentions from item
        """
        text = (item.get('title', '') + ' ' + item.get('content', '')).lower()

        platforms = []
        platform_keywords = {
            'instagram': 'Instagram',
            'facebook': 'Facebook',
            'meta': 'Meta',
            'tiktok': 'TikTok',
            'snapchat': 'Snapchat',
            'discord': 'Discord',
            'telegram': 'Telegram',
            'whatsapp': 'WhatsApp',
            'twitter': 'Twitter/X',
            'x.com': 'Twitter/X',
            'google': 'Google',
            'apple': 'Apple',
            'amazon': 'Amazon',
            'ring': 'Ring/Smart Home Devices',
            'smart home': 'Smart Home Devices'
        }

        for keyword, platform_name in platform_keywords.items():
            if keyword in text:
                platforms.append(platform_name)

        return list(set(platforms))


# Usage example
def main():
    # Load intelligence items from OpenCTI or JSON
    with open('collections/all_intelligence.json', 'r') as f:
        items = json.load(f)

    engine = TrendDetectionEngine(items)
    report = engine.generate_trend_report()

    # Save report
    with open('analytics/trend_report.json', 'w') as f:
        json.dump(report, f, indent=2)

    # Print summary
    print("=" * 60)
    print("SAFE TREND DETECTION REPORT")
    print("=" * 60)
    print(f"\nAnalysis Period: {report['analysis_period_days']} days")
    print(f"Items Analyzed: {report['total_items_analyzed']}")

    print("\n📈 EMERGING PATTERNS:")
    if report['emerging_patterns']:
        for pattern in report['emerging_patterns'][:5]:
            if pattern['classification'] == 'NEW':
                print(f"  🆕 {pattern['pattern']}")
                print(f"     NEW pattern with {pattern['current_count']} sources")
            else:
                print(f"  ⬆️  {pattern['pattern']}")
                print(f"     +{pattern['growth_rate']:.0f}% growth ({pattern['previous_count']} → {pattern['current_count']} sources)")
    else:
        print("  (Limited by single-day collection - need temporal data)")

    print("\n🖥️  PLATFORM TRENDS:")
    if report['platform_trends']:
        for platform, data in list(report['platform_trends'].items())[:5]:
            print(f"  {platform}: {data['total_mentions']} mentions")
            if isinstance(data['growth_rate'], str):
                print(f"    Status: {data['growth_rate']}")
            else:
                print(f"    Growth: {data['growth_rate']:+.0f}%")
    else:
        print("  (No platform trends detected)")

if __name__ == "__main__":
    main()
