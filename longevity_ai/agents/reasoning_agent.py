"""
Agent 3 — LLM Reasoning Agent

Generates natural language clinical interpretation of biological age results.
Uses template-based reasoning when no LLM API is configured.
"""

import os
from typing import Any


class ReasoningAgent:
    """Produces clinical interpretation of aging analysis."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")

    def _template_interpretation(
        self,
        biological_age: float,
        age_gap: float,
        drivers: list[str],
        risk_category: str,
    ) -> str:
        """Generate interpretation using rule-based templates."""
        if age_gap <= 0:
            return (
                f"Biological age ({biological_age} years) is at or below chronological age. "
                "No significant accelerated aging detected. Current biomarkers suggest favorable aging trajectory."
            )

        driver_phrase = ", ".join(drivers) if drivers and drivers[0] != "No significant drivers detected" else "biomarker patterns"
        risk_phrase = {
            "High risk": "substantial",
            "Moderate risk": "moderate",
            "Low risk": "mild",
        }.get(risk_category, "some")

        return (
            f"Accelerated aging appears driven primarily by {driver_phrase}, "
            f"suggesting {risk_phrase} cardiometabolic stress. "
            f"Biological age ({biological_age} years) exceeds chronological age by {age_gap} years. "
            "Targeted lifestyle and pharmacological interventions may help reverse this trajectory."
        )

    def analyze(
        self,
        biological_age: float,
        age_gap: float,
        drivers: list[str],
        risk_category: str,
    ) -> str:
        """
        Generate clinical interpretation.

        Uses OpenAI when API key available; otherwise template-based.
        """
        if self.api_key:
            try:
                return self._llm_interpretation(biological_age, age_gap, drivers, risk_category)
            except Exception:
                pass
        return self._template_interpretation(biological_age, age_gap, drivers, risk_category)

    def _llm_interpretation(
        self,
        biological_age: float,
        age_gap: float,
        drivers: list[str],
        risk_category: str,
    ) -> str:
        """Call OpenAI for natural language interpretation."""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a clinical longevity expert. Provide concise, evidence-based interpretations of biological age analysis.",
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Biological age: {biological_age}, Age gap: {age_gap} years. "
                            f"Risk: {risk_category}. Drivers: {', '.join(drivers)}. "
                            "Provide a 2-3 sentence clinical interpretation."
                        ),
                    },
                ],
                max_tokens=200,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return self._template_interpretation(biological_age, age_gap, drivers, risk_category)
