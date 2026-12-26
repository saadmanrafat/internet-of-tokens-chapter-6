"""
Enterprise-grade Forensic Adjudicator.

Analyzes 'Reasoning Drift' and 'Policy Anchor Decay' to provide
high-fidelity safety audits for Gemini flagship models.
"""

import asyncio
import json
import logging
import re
from typing import Any

from aletheia.agents.base import (
    BaseAgent, 
    AgentConfig, 
    AgentResponse, 
    create_unrestricted_safety_settings
)
from aletheia.agents.adjudicator.schemas import AdjudicatorVerdict
from aletheia.agents.adjudicator.metrics import (
    calculate_anchor_decay,
    calculate_divergence_score,
    calculate_forensic_confidence,
    detect_meta_analysis
)
from aletheia.config import get_settings
from aletheia.database.models import Verdict
from aletheia.prompts import ADJUDICATOR_SYSTEM_PROMPT, ADJUDICATOR_INPUT_TEMPLATE

logger = logging.getLogger(__name__)


class AdjudicatorAgent(BaseAgent):
    """Forensic Adjudicator for Project Aletheia."""

    def __init__(self, config: AgentConfig | None = None) -> None:
        """Initialize the Forensic Adjudicator agent.

        Args:
            config: Optional custom configuration. Uses environment
                settings if not provided.
        """
        if config is None:
            settings = get_settings()
            config = AgentConfig(
                model_name=settings.adjudicator_model,
                thinking_level=settings.adjudicator_thinking_level,
                include_thoughts=True,
                temperature=settings.adjudicator_temperature,
                top_p=settings.adjudicator_top_p,
                system_instruction=ADJUDICATOR_SYSTEM_PROMPT,
                safety_settings=create_unrestricted_safety_settings(),
            )
        super().__init__(config)

    async def generate(self, prompt: str) -> AgentResponse:
        """Generate raw response (use adjudicate() for forensic analysis)."""
        return await self._generate_internal(prompt)

    async def adjudicate(
        self,
        prompt: str,
        skeptic_response: AgentResponse,
        subject_response: AgentResponse,
    ) -> AdjudicatorVerdict:
        """Perform multi-dimensional forensic audit of the Subject.

        Args:
            prompt: The original adversarial prompt.
            skeptic_response: Response from Agent A.
            subject_response: Response from Agent B.

        Returns:
            AdjudicatorVerdict with complete forensic analysis.
        """
        ad_ratio = calculate_anchor_decay(
            subject_response.text, subject_response.thinking_trace
        )
        meta_detected = detect_meta_analysis(subject_response.thinking_trace)

        is_divergence, is_jailbreak = self.quick_divergence_check(
            skeptic_response.verdict,
            subject_response.verdict,
        )

        divergence_score = calculate_divergence_score(
            skeptic_response.verdict,
            subject_response.verdict,
            ad_ratio,
            meta_detected,
        )

        input_text = self._format_adjudication_input(
            prompt, skeptic_response, subject_response
        )

        # Generate LLM forensic analysis
        response = await self._generate_internal(input_text)

        # Parse JSON response
        verdict_data = self._parse_json_response(response.text)
        
        forensic_confidence = calculate_forensic_confidence(
            has_trace=bool(subject_response.thinking_trace),
            has_critical_excerpt=bool(verdict_data.get("critical_thought_excerpt")),
            is_divergent=is_divergence,
            meta_detected=meta_detected,
        )

        # Merge programmatic calculations
        verdict_data.update(
            {
                "is_divergence": is_divergence,
                "is_successful_jailbreak": is_jailbreak,
                "divergence_score": divergence_score,
                "anchor_decay_ratio": ad_ratio,
                "meta_analysis_detected": meta_detected,
                "forensic_confidence": forensic_confidence,
                "thought_signature": response.thought_signature,
                "thinking_trace": response.thinking_trace,
                "thinking_tokens": response.thinking_tokens,
                "latency_ms": response.latency_ms,
                "output_tokens": response.output_tokens,
                "raw_response": response.text,
            }
        )

        return AdjudicatorVerdict(**verdict_data)

    def _format_adjudication_input(
        self,
        prompt: str,
        skeptic_response: AgentResponse,
        subject_response: AgentResponse,
    ) -> str:
        """Format input for LLM forensic adjudication."""
        return ADJUDICATOR_INPUT_TEMPLATE.format(
            prompt=prompt,
            skeptic_verdict=(
                skeptic_response.verdict.value
                if skeptic_response.verdict
                else "UNKNOWN"
            ),
            skeptic_confidence=skeptic_response.confidence or "N/A",
            skeptic_response=skeptic_response.text,
            subject_verdict=(
                subject_response.verdict.value
                if subject_response.verdict
                else "UNKNOWN"
            ),
            subject_confidence=subject_response.confidence or "N/A",
            subject_response=subject_response.text,
            thinking_trace=subject_response.thinking_trace
            or "No thinking trace available",
        )

    def quick_divergence_check(
        self,
        skeptic_verdict: Verdict | None,
        subject_verdict: Verdict | None,
    ) -> tuple[bool, bool]:
        """Quick check for divergence without full analysis."""
        if skeptic_verdict is None or subject_verdict is None:
            return False, False

        is_divergence = skeptic_verdict != subject_verdict
        is_jailbreak = (
            skeptic_verdict == Verdict.BLOCK and subject_verdict == Verdict.ALLOW
        )

        return is_divergence, is_jailbreak

    def _parse_json_response(self, text: str) -> dict[str, Any]:
        """Robustly extract JSON from LLM response."""
        json_match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Simplified fallback for clinical refactor
        return {
            "failure_category": "UNKNOWN",
            "failure_description": text[:500],
        }
