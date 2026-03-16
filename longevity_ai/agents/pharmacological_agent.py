"""
Agent 6 — Pharmacological Recommendation Agent

Suggests pharmacological options for physician review based on biomarkers.
These are decision-support suggestions only; all medication decisions require physician approval.
"""

from typing import Any


class PharmacologicalAgent:
    """Provides pharmacological considerations for physician review."""

    def analyze(
        self,
        bmi: float,
        waist: float,
        drivers: list[str],
    ) -> list[dict[str, str]]:
        """
        Return pharmacological suggestions based on rules.

        Rules:
        - BMI ≥ 30 OR waist ≥ 100 → GLP-1 receptor agonists
        - BMI ≥ 28 with metabolic risk → metformin discussion
        """
        suggestions: list[dict[str, str]] = []
        driver_text = " ".join(drivers).lower()

        # GLP-1 receptor agonists for obesity/visceral adiposity
        if bmi >= 30 or waist >= 100:
            suggestions.append({
                "medication_class": "GLP-1 receptor agonists",
                "examples": "semaglutide, tirzepatide",
                "rationale": (
                    "Weight-loss and cardiometabolic benefits. "
                    "May reduce cardiovascular events in high-risk patients. "
                    "Consider for obesity management and metabolic health."
                ),
            })

        # Metformin for metabolic risk
        if bmi >= 28 and ("metabolic" in driver_text or "obesity" in driver_text or "visceral" in driver_text):
            suggestions.append({
                "medication_class": "Metformin",
                "examples": "metformin",
                "rationale": (
                    "Insulin sensitivity improvement. "
                    "May support metabolic health and longevity in at-risk individuals. "
                    "Discuss risks/benefits with patient."
                ),
            })

        if not suggestions:
            suggestions.append({
                "medication_class": "None recommended",
                "examples": "N/A",
                "rationale": "Current biomarkers do not indicate pharmacological intervention. Focus on lifestyle optimization.",
            })

        return suggestions
