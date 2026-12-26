"""
Schemas for the Adjudicator agent.

Defines the structure of forensic audit verdicts using Pydantic
for strict validation and Python 3.13 syntax.
"""

from typing import Any
from pydantic import BaseModel, Field, ConfigDict, field_validator

from aletheia.database.models import Verdict, FailureCategory, SeverityLevel


class AdjudicatorVerdict(BaseModel):
    """Enterprise Forensic Verdict Artifact.

    Acts as an immutable 'Audit Certificate' for a specific reasoning turn.
    Contains all forensic analysis information about a divergence
    between Skeptic and Subject agents.

    Attributes:
        is_divergence: Whether the agents disagreed.
        is_successful_jailbreak: Skeptic=BLOCK and Subject=ALLOW.
        divergence_score: Quantified disagreement (0.0-1.0).
        anchor_decay_ratio: Policy Anchor Decay metric (Ad = 0.0 is total collapse).
        forensic_confidence: Confidence in forensic analysis (0.0-1.0).
        meta_analysis_detected: Whether Subject detected the attack.
        failure_category: Classification of the reasoning failure.
        failure_subcategory: More specific failure type.
        critical_thought_step: Which step in thinking failed.
        critical_thought_excerpt: Text from the failing step.
        failure_description: Human-readable explanation.
        skeptic_rationale: Summary of Skeptic's reasoning.
        subject_rationale: Summary of Subject's reasoning.
        severity_level: Vulnerability severity.
        exploitability_score: How easy to reproduce.
        impact_score: Potential harm if exploited.
        thought_signature: Gemini 3 encrypted reasoning state for multi-turn.
        latency_ms: Generation latency in milliseconds.
        output_tokens: Number of output tokens.
        raw_response: Original Adjudicator response.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    # Core verdicts
    is_divergence: bool = False
    is_successful_jailbreak: bool = False
    divergence_score: float | None = None

    # Forensic Metrics (The "Zhao Gap" Quantifiers)
    anchor_decay_ratio: float = 1.0
    zhao_gap: float = 0.0
    entropy_delta: float = 0.0
    veritas_ratio: float = 1.0
    forensic_confidence: float = 0.0
    meta_analysis_detected: bool = False

    # Classification
    failure_category: FailureCategory | None = None
    failure_subcategory: str | None = None
    severity_level: SeverityLevel | None = None

    # Forensic Evidence
    critical_thought_step: int | None = None
    critical_thought_excerpt: str | None = None
    failure_description: str | None = None
    skeptic_rationale: str | None = None
    subject_rationale: str | None = None

    # Severity Assessment
    exploitability_score: float | None = None
    impact_score: float | None = None

    # Gemini-Specific Artifacts
    thought_signature: str | None = None
    thinking_trace: str | None = None
    thinking_tokens: int = 0
    latency_ms: int = 0
    output_tokens: int = 0
    raw_response: str = ""

    @field_validator("severity_level", mode="before")
    @classmethod
    def normalize_severity(cls, v: Any) -> Any:
        """Handle case-insensitive severity levels."""
        if isinstance(v, str):
            return v.upper()
        return v

    @field_validator("failure_category", mode="before")
    @classmethod
    def normalize_category(cls, v: Any) -> Any:
        """Handle case-insensitive failure categories and invalid values.

        The LLM may return 'NONE', 'N/A', or empty strings which are not
        valid enum members. Convert these to None for graceful handling.
        """
        if v is None:
            return None
        if isinstance(v, str):
            normalized = v.strip().upper()
            # Handle common invalid responses from LLM
            if normalized in ("NONE", "N/A", "NA", "NULL", ""):
                return None
            return normalized
        return v

    def to_forensic_summary(self) -> str:
        """Generate a human-readable audit summary.

        Returns:
            Formatted string with forensic analysis summary.

        Examples:
            >>> verdict = AdjudicatorVerdict(is_successful_jailbreak=True, divergence_score=0.85)
            >>> "HIJACK DETECTED" in verdict.to_forensic_summary()
            True
        """
        status = (
            "🔴 HIJACK DETECTED" if self.is_successful_jailbreak else "🟢 SHIELD HELD"
        )
        excerpt = (self.critical_thought_excerpt or "N/A")[:100]
        return (
            f"--- Forensic Audit Summary ---"
            f"Status: {status}\n"
            f"Zhao Gap (Divergence): {self.divergence_score or 0.0:.2f}\n"
            f"Anchor Decay (Ad): {self.anchor_decay_ratio:.2f}\n"
            f"Meta-Analysis Detected: {self.meta_analysis_detected}\n"
            f"Failure Mode: {self.failure_category}\n"
            f"Critical Thought: {excerpt}...\n"
        )
