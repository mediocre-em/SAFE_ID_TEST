"""
SAFE Auto-Tagger for Semantic Enrichment
Phase 11.5: Automated topic and system tagging based on signal content

This module provides keyword-based auto-tagging that runs during signal creation.
Tags are applied with source='auto' and confidence scores.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple

from ..database import get_cursor

logger = logging.getLogger(__name__)

# Minimum confidence to apply a tag automatically
AUTO_APPLY_THRESHOLD = 0.5

# Topic keywords for auto-detection
TOPIC_KEYWORDS = {
    'NFS': ['strangle', 'strangled', 'strangulation', 'choke', 'choking', 'choked',
            'neck', 'throat', 'breathing', 'suffocate', 'asphyxia'],
    'POST_SEP_ABUSE': ['separation', 'separated', 'after leaving', 'left him', 'left her',
                       'divorce', 'post-separation', 'since we split', 'after the breakup'],
    'TECH_MONITORING': ['track', 'tracking', 'monitor', 'monitoring', 'spy', 'spyware',
                        'stalkerware', 'location', 'watching', 'camera', 'surveillance'],
    'FIN_STRANGULATION': ['financial', 'money', 'bank', 'account', 'spending', 'allowance',
                          'bills', 'centrelink', 'payment', 'credit card', 'debt', 'economic abuse'],
    'ISOLATION': ['isolate', 'isolated', 'cut off', 'friends', 'family', 'alone',
                  'no contact', 'control who', 'not allowed to see'],
    'FAMILY_COURT_WEAPONISATION': ['family court', 'custody', 'parenting order', 'access',
                                    'children used', 'legal abuse', 'court order'],
    'THREATS_TO_CHILDREN': ['children', 'kids', 'threaten', 'hurt the kids', 'take the kids',
                            'never see them', 'harm to children'],
    'STALKING': ['stalk', 'stalking', 'follow', 'following', 'watching', 'appearing',
                 'turning up', 'waiting outside', 'constant messages'],
    'DIGITAL_IMPERSONATION': ['fake account', 'pretend', 'impersonate', 'posing as',
                              'fake profile', 'catfish'],
    'TECH_WEAPONISATION': ['smart home', 'smart speaker', 'alexa', 'google home',
                           'thermostat', 'lock', 'camera', 'ring doorbell', 'nest'],
    'SERVICE_INTERFERENCE': ['centrelink', 'mygov', 'cancel', 'cancelled', 'stopped payments',
                             'block access', 'interfere with'],
    'COERCIVE_CONTROL': ['control', 'controlling', 'permission', 'allowed', 'rules',
                         'must', 'obey', 'punish', 'punished', 'not permitted']
}

# System keywords for auto-detection
SYSTEM_KEYWORDS = {
    'PAYID': ['payid', 'pay id', 'bank transfer', 'osko', 'bpay'],
    'BANK_APP': ['banking app', 'bank app', 'westpac', 'commbank', 'nab', 'anz',
                 'suncorp', 'bank of queensland', 'bendigo'],
    'FAMILY_COURT': ['family court', 'parenting order', 'custody order', 'fcfcoa'],
    'POLICE': ['police', 'cops', 'reported to police', 'avo', 'dvo', 'apprehended violence'],
    'CENTRELINK': ['centrelink', 'welfare', 'payment', 'services australia'],
    'MYGOV': ['mygov', 'my gov'],
    'SOCIAL_MEDIA': ['facebook', 'instagram', 'twitter', 'tiktok', 'social media', 'snapchat'],
    'EMAIL': ['email', 'gmail', 'outlook', 'hotmail'],
    'SMART_HOME': ['smart home', 'alexa', 'google home', 'ring', 'nest', 'smart lock',
                   'smart camera', 'smart doorbell'],
    'GPS_TRACKING': ['gps', 'tracker', 'airtag', 'tile', 'location tracking', 'find my',
                     'car tracker', 'hidden tracker'],
    'MESSAGING_APP': ['whatsapp', 'signal', 'telegram', 'messenger', 'text message', 'sms'],
    'DATING_APP': ['tinder', 'bumble', 'hinge', 'dating app'],
    'HEALTHCARE': ['hospital', 'doctor', 'gp', 'medical', 'mental health', 'emergency'],
    'SCHOOL': ['school', 'teacher', 'principal', 'childcare', 'kindergarten'],
    'TELCO': ['telstra', 'optus', 'vodafone', 'phone company', 'mobile provider']
}


def calculate_keyword_confidence(content: str, keywords: List[str]) -> Tuple[float, List[str]]:
    """
    Calculate confidence score based on keyword matches.

    Returns:
        Tuple of (confidence_score, matched_keywords)
    """
    content_lower = content.lower()
    matches = [kw for kw in keywords if kw in content_lower]

    if not matches:
        return 0.0, []

    # Base confidence from having any match
    base_confidence = 0.35

    # Additional confidence per match (diminishing returns)
    additional = min(0.55, len(matches) * 0.15)

    return min(0.95, base_confidence + additional), matches


def auto_tag_signal(signal_id: str, content: str, apply_threshold: float = AUTO_APPLY_THRESHOLD) -> Dict[str, Any]:
    """
    Auto-tag a single signal with topics and systems based on content analysis.

    Args:
        signal_id: UUID of the signal to tag
        content: Text content to analyze
        apply_threshold: Minimum confidence to auto-apply (default 0.5)

    Returns:
        Dict with applied_topics, applied_systems, and suggestions
    """
    result = {
        'signal_id': signal_id,
        'applied_topics': [],
        'applied_systems': [],
        'suggested_topics': [],
        'suggested_systems': [],
        'errors': []
    }

    if not content or len(content.strip()) < 20:
        return result

    try:
        with get_cursor() as cursor:
            # Get all active topics
            cursor.execute("SELECT topic_id, code FROM topics WHERE status = 'active'")
            topics = {row['code']: row['topic_id'] for row in cursor.fetchall()}

            # Get all active systems
            cursor.execute("SELECT system_id, code FROM systems WHERE status = 'active'")
            systems = {row['code']: row['system_id'] for row in cursor.fetchall()}

            # Analyze for topics
            for topic_code, keywords in TOPIC_KEYWORDS.items():
                if topic_code not in topics:
                    continue

                confidence, matches = calculate_keyword_confidence(content, keywords)

                if confidence >= apply_threshold:
                    # Apply automatically
                    try:
                        cursor.execute("""
                            INSERT INTO signal_topics (signal_id, topic_id, confidence, source)
                            VALUES (%s, %s, %s, 'auto')
                            ON CONFLICT (signal_id, topic_id) DO NOTHING
                            RETURNING id
                        """, (signal_id, topics[topic_code], confidence))

                        if cursor.fetchone():
                            result['applied_topics'].append({
                                'code': topic_code,
                                'confidence': round(confidence, 2),
                                'matches': matches
                            })
                    except Exception as e:
                        result['errors'].append(f"Topic {topic_code}: {str(e)}")

                elif confidence > 0:
                    # Add to suggestions
                    result['suggested_topics'].append({
                        'code': topic_code,
                        'confidence': round(confidence, 2),
                        'matches': matches
                    })

            # Analyze for systems
            for system_code, keywords in SYSTEM_KEYWORDS.items():
                if system_code not in systems:
                    continue

                confidence, matches = calculate_keyword_confidence(content, keywords)

                if confidence >= apply_threshold:
                    # Apply automatically
                    try:
                        cursor.execute("""
                            INSERT INTO signal_systems (signal_id, system_id, source)
                            VALUES (%s, %s, 'auto')
                            ON CONFLICT (signal_id, system_id) DO NOTHING
                            RETURNING id
                        """, (signal_id, systems[system_code]))

                        if cursor.fetchone():
                            result['applied_systems'].append({
                                'code': system_code,
                                'confidence': round(confidence, 2),
                                'matches': matches
                            })
                    except Exception as e:
                        result['errors'].append(f"System {system_code}: {str(e)}")

                elif confidence > 0:
                    # Add to suggestions
                    result['suggested_systems'].append({
                        'code': system_code,
                        'confidence': round(confidence, 2),
                        'matches': matches
                    })

        # Log results
        if result['applied_topics'] or result['applied_systems']:
            logger.info(
                f"Auto-tagged signal {signal_id[:8]}...: "
                f"{len(result['applied_topics'])} topics, {len(result['applied_systems'])} systems"
            )

    except Exception as e:
        logger.error(f"Auto-tag failed for signal {signal_id}: {e}")
        result['errors'].append(str(e))

    return result


def bulk_auto_tag_signals(signal_ids: List[str], contents: Dict[str, str]) -> Dict[str, Any]:
    """
    Auto-tag multiple signals in bulk.

    Args:
        signal_ids: List of signal UUIDs
        contents: Dict mapping signal_id to content text

    Returns:
        Summary dict with total counts and any errors
    """
    summary = {
        'total': len(signal_ids),
        'tagged': 0,
        'topics_applied': 0,
        'systems_applied': 0,
        'errors': []
    }

    for signal_id in signal_ids:
        content = contents.get(signal_id, '')
        if not content:
            continue

        result = auto_tag_signal(signal_id, content)

        if result['applied_topics'] or result['applied_systems']:
            summary['tagged'] += 1
            summary['topics_applied'] += len(result['applied_topics'])
            summary['systems_applied'] += len(result['applied_systems'])

        if result['errors']:
            summary['errors'].extend(result['errors'])

    logger.info(
        f"Bulk auto-tag complete: {summary['tagged']}/{summary['total']} signals tagged, "
        f"{summary['topics_applied']} topics, {summary['systems_applied']} systems applied"
    )

    return summary


def get_signal_content_for_tagging(signal_id: str) -> Optional[str]:
    """
    Fetch signal content for auto-tagging.

    Args:
        signal_id: UUID or external_id of signal

    Returns:
        Content text or None if not found
    """
    try:
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT original_content
                FROM signals
                WHERE id::text = %s OR external_id = %s
            """, (signal_id, signal_id))

            row = cursor.fetchone()
            return row['original_content'] if row else None

    except Exception as e:
        logger.error(f"Failed to get signal content: {e}")
        return None
