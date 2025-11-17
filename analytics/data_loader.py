#!/usr/bin/env python3
"""
Load intelligence items from SAFE collection cache
Converts IntelligenceObject format to dict format for analytics engines
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core.intelligence_object import IntelligenceObject


def load_intelligence_items():
    """
    Load all intelligence items from RSS cache
    Returns list of dicts suitable for analytics engines
    """
    cache_dir = Path(__file__).parent.parent / 'data' / 'rss_cache'

    items = []

    # Load all cached items
    for cache_file in cache_dir.glob('*.json'):
        try:
            with open(cache_file, 'r') as f:
                cached_data = json.load(f)

            for item_data in cached_data:
                # Convert to analytics format
                item = {
                    'title': item_data.get('title', ''),
                    'content': item_data.get('description', ''),
                    'created': item_data.get('date_created', datetime.now().isoformat()),
                    'source': item_data.get('source_type', 'Unknown'),
                    'source_url': item_data.get('source_url', ''),
                    'labels': [],
                    'custom_properties': {
                        'x_safe_questions': item_data.get('answers_six_q', []),
                        'x_safe_harm_category': [],
                        'x_safe_intelligence_stream': item_data.get('metadata', {}).get('x_safe_intelligence_stream', 'Unknown'),
                        'x_safe_survivor_voice': 'none'  # Default
                    }
                }

                # Add harm categories if available
                if 'metadata' in item_data and 'label_harm_categories' in item_data['metadata']:
                    item['custom_properties']['x_safe_harm_category'] = item_data['metadata']['label_harm_categories']

                # Detect survivor voice from quality score or metadata
                if item_data.get('quality_score', 0) >= 8.5:
                    item['custom_properties']['x_safe_survivor_voice'] = 'good'

                items.append(item)

        except Exception as e:
            print(f"Warning: Error loading {cache_file}: {e}")
            continue

    return items


def save_intelligence_json(output_path='collections/all_intelligence.json'):
    """
    Save intelligence items to JSON file for analytics engines
    """
    items = load_intelligence_items()

    output_file = Path(__file__).parent.parent / output_path
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w') as f:
        json.dump(items, f, indent=2)

    print(f"Saved {len(items)} intelligence items to {output_file}")
    return len(items)


if __name__ == "__main__":
    count = save_intelligence_json()
    print(f"\n✅ Ready for analytics engines: {count} items loaded")
