"""
Agent 5 — Intervention Planning Agent

Generates evidence-based lifestyle interventions based on detected aging drivers.
"""

from typing import Any


class InterventionPlanningAgent:
    """Suggests lifestyle interventions for longevity optimization."""

    INTERVENTIONS = {
        "cardiovascular": [
            "150 minutes aerobic exercise per week",
            "Sodium reduction (<2.3g/day)",
            "Regular blood pressure monitoring",
            "DASH or Mediterranean diet",
        ],
        "visceral fat": [
            "Mediterranean diet",
            "Calorie reduction with adequate protein",
            "Weight management program",
            "Resistance training 2x/week",
        ],
        "obesity": [
            "Mediterranean diet",
            "Calorie reduction",
            "Weight management program",
            "150 min/week moderate aerobic activity",
        ],
        "metabolic": [
            "Mediterranean diet",
            "Calorie reduction",
            "Weight management",
            "Reduced refined carbohydrate intake",
        ],
        "pulse": [
            "150 minutes aerobic exercise per week",
            "Stress reduction (mindfulness, sleep)",
            "Adequate sleep (7-8 hours)",
            "Caffeine moderation",
        ],
    }

    def analyze(self, drivers: list[str]) -> list[str]:
        """
        Map drivers to lifestyle interventions.

        Returns deduplicated list of recommended interventions.
        """
        interventions: set[str] = set()
        driver_text = " ".join(drivers).lower()

        if "cardiovascular" in driver_text or "blood pressure" in driver_text:
            interventions.update(self.INTERVENTIONS["cardiovascular"])

        if "visceral" in driver_text or "waist" in driver_text:
            interventions.update(self.INTERVENTIONS["visceral fat"])

        if "obesity" in driver_text or "bmi" in driver_text:
            interventions.update(self.INTERVENTIONS["obesity"])

        if "metabolic" in driver_text:
            interventions.update(self.INTERVENTIONS["metabolic"])

        if "pulse" in driver_text or "heart rate" in driver_text or "stress" in driver_text:
            interventions.update(self.INTERVENTIONS["pulse"])

        if not interventions:
            interventions.update([
                "150 minutes aerobic exercise per week",
                "Mediterranean diet",
                "Adequate sleep (7-8 hours)",
            ])

        return sorted(interventions)
