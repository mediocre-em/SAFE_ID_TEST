"""
SAFE Intelligence Engine - MCP Server

Model Context Protocol server that wraps Claude API calls for:
- Text unitisation
- Signal extraction
- Silo view building
- TTP mapping

All model calls are logged with token usage for cost tracking.
"""
import os
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from anthropic import Anthropic

from .prompts import (
    UNITISE_PROMPT,
    EXTRACT_SIGNALS_PROMPT,
    Q3_PROMPT,
    Q4_PROMPT,
    TTP_MAPPING_PROMPT,
    CLASSIFY_SILOS_PROMPT,
    MAP_TO_TTP_PROMPT,
)

logger = logging.getLogger(__name__)

# Default model
DEFAULT_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")


class MCPServer:
    """MCP Server wrapping Claude API calls for SAFE intelligence processing."""

    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL):
        """
        Initialize MCP server.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Model to use for inference
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            logger.warning("No ANTHROPIC_API_KEY set - MCP calls will fail")

        self.model = model
        self.client = Anthropic(api_key=self.api_key) if self.api_key else None

        # Track usage
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.call_count = 0

    def _call_model(self, prompt: str, max_tokens: int = 4096) -> Dict[str, Any]:
        """
        Make a model call and return parsed JSON response.

        Args:
            prompt: Full prompt to send
            max_tokens: Maximum response tokens

        Returns:
            Dict with result, usage, and metadata
        """
        if not self.client:
            raise RuntimeError("No API key configured - cannot make model calls")

        start_time = datetime.utcnow()

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )

            # Track usage
            self.total_input_tokens += response.usage.input_tokens
            self.total_output_tokens += response.usage.output_tokens
            self.call_count += 1

            # Extract text content
            content = response.content[0].text

            # Try to parse as JSON
            try:
                # Handle markdown code blocks
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0]
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0]

                result = json.loads(content.strip())
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON response: {e}")
                result = {"raw_response": content, "parse_error": str(e)}

            elapsed = (datetime.utcnow() - start_time).total_seconds()

            return {
                "success": True,
                "result": result,
                "model_version": self.model,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                },
                "elapsed_seconds": elapsed,
            }

        except Exception as e:
            logger.error(f"Model call failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "model_version": self.model,
            }

    # =========================================================================
    # UNITISATION
    # =========================================================================

    def unitise_text(self, text: str, doc_id: int, chunk_id: int) -> Dict[str, Any]:
        """
        Break text into discrete event units.

        Args:
            text: Text to unitise
            doc_id: Source document ID
            chunk_id: Source chunk ID

        Returns:
            Dict with event_units array
        """
        prompt = UNITISE_PROMPT + f"\n\n{text}"

        result = self._call_model(prompt)

        if result["success"]:
            # Add metadata to each unit
            units = result["result"].get("event_units", [])
            for i, unit in enumerate(units):
                unit["doc_id"] = doc_id
                unit["chunk_id"] = chunk_id
                unit["unit_index"] = i

            logger.info(f"Unitised text into {len(units)} event units")

        return result

    # =========================================================================
    # SIGNAL EXTRACTION
    # =========================================================================

    def extract_signals(self, event_unit: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract signals from an event unit.

        Args:
            event_unit: Event unit dict with raw_text and metadata

        Returns:
            Dict with signals array
        """
        prompt = EXTRACT_SIGNALS_PROMPT + f"\n\n{json.dumps(event_unit, indent=2)}"

        result = self._call_model(prompt)

        if result["success"]:
            signals = result["result"].get("signals", [])
            # Copy evidence_flavour from event unit to signals
            for sig in signals:
                sig["evidence_flavour"] = event_unit.get("evidence_flavour")

            logger.info(f"Extracted {len(signals)} signals from event unit")

        return result

    # =========================================================================
    # SILO VIEWS
    # =========================================================================

    def build_q3_view(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build Q3 (Survivor Experience) view for a signal.

        Args:
            signal: Signal dict with behaviour_text and context_text

        Returns:
            Dict with Q3 view payload
        """
        prompt = Q3_PROMPT + f"\n\n{json.dumps(signal, indent=2)}"
        return self._call_model(prompt)

    def build_q4_view(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build Q4 (Perpetrator Tactics) view for a signal.

        Args:
            signal: Signal dict with behaviour_text and context_text

        Returns:
            Dict with Q4 view payload
        """
        prompt = Q4_PROMPT + f"\n\n{json.dumps(signal, indent=2)}"
        return self._call_model(prompt)

    # =========================================================================
    # TTP MAPPING
    # =========================================================================

    def map_to_ttps(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map a signal to TTP taxonomy.

        Args:
            signal: Signal dict with behaviour_text and context_text

        Returns:
            Dict with ttp_mappings array
        """
        prompt = TTP_MAPPING_PROMPT + f"\n\n{json.dumps(signal, indent=2)}"
        return self._call_model(prompt)


    # =========================================================================
    # SILO CLASSIFICATION
    # =========================================================================

    def classify_silos(self, content: str) -> Dict[str, Any]:
        """
        Classify content into Q1-Q6 silos.

        Args:
            content: Signal content to classify

        Returns:
            Dict with classifications array
        """
        prompt = CLASSIFY_SILOS_PROMPT + f"\n\n{content}"

        result = self._call_model(prompt)

        if result["success"]:
            classifications = result["result"].get("classifications", [])
            logger.info(f"Classified content into {len(classifications)} silos")

        return result

    # =========================================================================
    # SINGLE TTP MAPPING (for behaviour units)
    # =========================================================================

    def map_to_ttp(self, behaviour_text: str) -> Dict[str, Any]:
        """
        Map a single behaviour to a TTP.

        Args:
            behaviour_text: Text describing the behaviour

        Returns:
            Dict with TTP mapping or null
        """
        prompt = MAP_TO_TTP_PROMPT + f"\n\n{behaviour_text}"

        result = self._call_model(prompt)

        if result["success"]:
            ttp_code = result["result"].get("ttp_code")
            if ttp_code:
                logger.info(f"Mapped behaviour to TTP: {ttp_code}")
            else:
                logger.debug("No TTP mapping found for behaviour")

        return result

    # =========================================================================
    # UTILITIES
    # =========================================================================

    def get_usage_stats(self) -> Dict[str, Any]:
        """Get cumulative usage statistics."""
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "call_count": self.call_count,
            "model": self.model,
        }

    def health_check(self) -> Dict[str, Any]:
        """Check if MCP server is operational."""
        return {
            "status": "healthy" if self.client else "no_api_key",
            "model": self.model,
            "api_key_set": bool(self.api_key),
            "usage": self.get_usage_stats(),
        }


# Singleton instance
_mcp_server: Optional[MCPServer] = None


def get_mcp_server() -> MCPServer:
    """Get or create the MCP server singleton."""
    global _mcp_server
    if _mcp_server is None:
        _mcp_server = MCPServer()
    return _mcp_server
