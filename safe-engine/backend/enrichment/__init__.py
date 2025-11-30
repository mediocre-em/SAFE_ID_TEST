"""
SAFE Semantic Enrichment Module
Phase 11: Auto-tagging for topics and enabling systems
"""

from .auto_tagger import auto_tag_signal, bulk_auto_tag_signals

__all__ = ['auto_tag_signal', 'bulk_auto_tag_signals']
