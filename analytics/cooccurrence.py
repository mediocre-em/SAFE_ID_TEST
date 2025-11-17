#!/usr/bin/env python3
"""
SAFE Pattern Co-Occurrence Analysis

Identifies:
- Which tactics appear together (clustering)
- Gateway patterns (early signs that predict others)
- Escalation sequences (what follows what)
- Platform-specific tactic bundles
"""

from collections import defaultdict, Counter
from typing import List, Dict, Tuple, Set
from itertools import combinations
import json

class CooccurrenceEngine:
    def __init__(self, intelligence_items: List[Dict]):
        self.items = intelligence_items

    def build_cooccurrence_matrix(self) -> Dict[Tuple[str, str], int]:
        """
        Build matrix of which patterns appear together
        """
        cooccurrences = Counter()

        for item in self.items:
            patterns = self._extract_patterns(item)

            # For each pair of patterns in this item
            for pattern1, pattern2 in combinations(sorted(patterns), 2):
                cooccurrences[(pattern1, pattern2)] += 1

        return dict(cooccurrences)

    def find_tactic_clusters(self, min_cooccurrence: int = 2) -> List[Dict]:
        """
        Find groups of tactics that frequently appear together
        """
        matrix = self.build_cooccurrence_matrix()

        # Build pattern graph
        pattern_connections = defaultdict(set)

        for (p1, p2), count in matrix.items():
            if count >= min_cooccurrence:
                pattern_connections[p1].add(p2)
                pattern_connections[p2].add(p1)

        # Find clusters (simple connected components)
        clusters = []
        visited = set()

        for pattern in pattern_connections:
            if pattern in visited:
                continue

            # BFS to find connected patterns
            cluster = set()
            queue = [pattern]

            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue

                visited.add(current)
                cluster.add(current)

                for connected in pattern_connections[current]:
                    if connected not in visited:
                        queue.append(connected)

            if len(cluster) >= 2:
                clusters.append({
                    'patterns': list(cluster),
                    'size': len(cluster),
                    'connections': sum(
                        matrix.get((min(p1, p2), max(p1, p2)), 0)
                        for p1, p2 in combinations(cluster, 2)
                    )
                })

        # Sort by size and connections
        clusters.sort(key=lambda x: (x['size'], x['connections']), reverse=True)

        return clusters

    def find_gateway_patterns(self) -> List[Dict]:
        """
        Find patterns that often appear first/predict others
        """
        matrix = self.build_cooccurrence_matrix()

        # Count how many patterns each pattern co-occurs with
        pattern_reach = defaultdict(lambda: {'patterns': set(), 'total_cooccurrences': 0})

        for (p1, p2), count in matrix.items():
            pattern_reach[p1]['patterns'].add(p2)
            pattern_reach[p1]['total_cooccurrences'] += count
            pattern_reach[p2]['patterns'].add(p1)
            pattern_reach[p2]['total_cooccurrences'] += count

        # Gateway patterns = high reach (connect to many others)
        gateways = []

        for pattern, data in pattern_reach.items():
            if len(data['patterns']) >= 2:  # Connects to at least 2 others
                gateways.append({
                    'pattern': pattern,
                    'connects_to': list(data['patterns']),
                    'num_connections': len(data['patterns']),
                    'total_cooccurrences': data['total_cooccurrences'],
                    'gateway_score': len(data['patterns']) * data['total_cooccurrences']
                })

        # Sort by gateway score
        gateways.sort(key=lambda x: x['gateway_score'], reverse=True)

        return gateways

    def analyze_platform_tactics(self) -> Dict[str, List[str]]:
        """
        Identify which tactics are associated with which platforms
        """
        platform_tactics = defaultdict(Counter)

        for item in self.items:
            patterns = self._extract_patterns(item)
            platforms = self._extract_platforms(item)

            for platform in platforms:
                for pattern in patterns:
                    platform_tactics[platform][pattern] += 1

        # Format results
        result = {}
        for platform, pattern_counts in platform_tactics.items():
            result[platform] = [
                {'pattern': pattern, 'count': count}
                for pattern, count in pattern_counts.most_common(5)
            ]

        return result

    def generate_cooccurrence_report(self) -> Dict:
        """
        Generate comprehensive co-occurrence analysis
        """
        return {
            'tactic_clusters': self.find_tactic_clusters(min_cooccurrence=1),  # Lower threshold for small dataset
            'gateway_patterns': self.find_gateway_patterns(),
            'platform_tactics': self.analyze_platform_tactics(),
            'cooccurrence_matrix_size': len(self.build_cooccurrence_matrix())
        }

    def _extract_patterns(self, item: Dict) -> List[str]:
        """Extract patterns (same as other engines)"""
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
            'gps': 'Location Tracking',
            'image-based': 'Image-Based Abuse',
            'nudification': 'AI-Generated Image Abuse',
            'sextortion': 'Sextortion',
            'monitoring': 'Digital Monitoring',
            'account takeover': 'Account Takeover',
            'harassment': 'Online Harassment',
            'cryptocurrency': 'Cryptocurrency Financial Abuse',
            'social isolation': 'Social Isolation',
            'communication control': 'Communication Control',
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

        return list(set(patterns))

    def _extract_platforms(self, item: Dict) -> List[str]:
        """Extract platforms (same as trend detection)"""
        text = (item.get('title', '') + ' ' + item.get('content', '')).lower()

        platforms = []
        platform_keywords = {
            'instagram': 'Instagram',
            'facebook': 'Facebook',
            'tiktok': 'TikTok',
            'snapchat': 'Snapchat',
            'discord': 'Discord',
            'telegram': 'Telegram',
            'whatsapp': 'WhatsApp',
            'smart home': 'Smart Home Devices',
            'ring': 'Ring/Smart Home',
            'google': 'Google',
            'apple': 'Apple'
        }

        for keyword, platform_name in platform_keywords.items():
            if keyword in text:
                platforms.append(platform_name)

        return list(set(platforms))


# Usage
def main():
    with open('collections/all_intelligence.json', 'r') as f:
        items = json.load(f)

    engine = CooccurrenceEngine(items)
    report = engine.generate_cooccurrence_report()

    with open('analytics/cooccurrence_report.json', 'w') as f:
        json.dump(report, f, indent=2)

    print("=" * 60)
    print("SAFE PATTERN CO-OCCURRENCE ANALYSIS")
    print("=" * 60)

    print("\n🔗 TACTIC CLUSTERS (patterns that appear together):")
    if report['tactic_clusters']:
        for i, cluster in enumerate(report['tactic_clusters'][:3], 1):
            print(f"\nCluster #{i}: {cluster['size']} tactics")
            for pattern in cluster['patterns']:
                print(f"  • {pattern}")
            print(f"  Strength: {cluster['connections']} co-occurrences")
    else:
        print("  (No clusters found - patterns appear independently)")

    print("\n🚪 GATEWAY PATTERNS (early warning signs):")
    if report['gateway_patterns']:
        for gateway in report['gateway_patterns'][:5]:
            print(f"\n  • {gateway['pattern']}")
            print(f"    Connects to {gateway['num_connections']} other patterns")
            print(f"    When observed, often followed by:")
            for connected in gateway['connects_to'][:3]:
                print(f"      - {connected}")
    else:
        print("  (No gateway patterns detected)")

    print("\n🖥️  PLATFORM-SPECIFIC TACTICS:")
    if report['platform_tactics']:
        for platform, tactics in list(report['platform_tactics'].items())[:3]:
            print(f"\n  {platform}:")
            for tactic in tactics[:3]:
                print(f"    • {tactic['pattern']} ({tactic['count']} items)")
    else:
        print("  (No platform-specific tactics detected)")

if __name__ == "__main__":
    main()
