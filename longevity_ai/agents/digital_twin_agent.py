"""
Digital Twin Aging Simulation Agent

Simulates how a patient's biological age might change over a 10-year horizon
under different intervention scenarios: no intervention, lifestyle only,
or lifestyle + pharmacological.
"""

from typing import Any


class DigitalTwinAgent:
    """
    Digital Twin model projecting biological age trajectories.

    Base aging rate: ~1 year per year.
    Lifestyle intervention: ~20-30% reduction in aging rate.
    Lifestyle + pharmacological: ~40% reduction (when metabolic risk detected).
    """

    BASE_AGING_RATE = 1.0  # years per year
    LIFESTYLE_REDUCTION = 0.25  # 25% reduction → 0.75 years/year
    LIFESTYLE_PHARMA_REDUCTION = 0.40  # 40% reduction → 0.6 years/year
    HORIZON_YEARS = 10

    def _has_metabolic_risk(self, patient_data: dict[str, Any]) -> bool:
        """Detect if patient qualifies for pharmacological intervention simulation."""
        bmi = patient_data.get("bmi", 0)
        waist = patient_data.get("waist", 0)
        drivers = patient_data.get("drivers", [])
        driver_text = " ".join(drivers).lower()

        if bmi >= 30 or waist >= 100:
            return True
        if bmi >= 28 and any(k in driver_text for k in ["metabolic", "obesity", "visceral"]):
            return True
        return False

    def generate_projection(
        self,
        current_bio_age: float,
        no_intervention_rate: float = 1.0,
        lifestyle_rate: float = 0.75,
        lifestyle_pharma_rate: float = 0.6,
    ) -> dict[str, list[float]]:
        """
        Generate 10-year projections for each scenario.

        Args:
            current_bio_age: Starting biological age
            no_intervention_rate: Years of biological aging per calendar year
            lifestyle_rate: Years of biological aging per year with lifestyle
            lifestyle_pharma_rate: Years of biological aging per year with lifestyle + pharma
        """
        years = list(range(self.HORIZON_YEARS + 1))  # 0, 1, ..., 10

        no_intervention = [
            round(current_bio_age + no_intervention_rate * y, 1) for y in years
        ]
        lifestyle = [
            round(current_bio_age + lifestyle_rate * y, 1) for y in years
        ]
        lifestyle_pharma = [
            round(current_bio_age + lifestyle_pharma_rate * y, 1) for y in years
        ]

        return {
            "no_intervention": no_intervention,
            "lifestyle_intervention": lifestyle,
            "lifestyle_plus_pharma": lifestyle_pharma,
        }

    def simulate_aging(self, patient_data: dict[str, Any]) -> dict[str, Any]:
        """
        Simulate aging trajectories under different interventions.

        Input patient_data should include:
        - chronological_age, biological_age, age_gap
        - bmi, waist, systolic_bp, diastolic_bp, pulse
        - drivers (list of detected aging drivers)
        """
        current_bio_age = patient_data.get("biological_age", patient_data.get("chronological_age", 45))
        has_metabolic = self._has_metabolic_risk(patient_data)

        projections = self.generate_projection(
            current_bio_age=current_bio_age,
            no_intervention_rate=self.BASE_AGING_RATE,
            lifestyle_rate=self.BASE_AGING_RATE * (1 - self.LIFESTYLE_REDUCTION),
            lifestyle_pharma_rate=(
                self.BASE_AGING_RATE * (1 - self.LIFESTYLE_PHARMA_REDUCTION)
                if has_metabolic
                else self.BASE_AGING_RATE * (1 - self.LIFESTYLE_REDUCTION)
            ),
        )

        return {
            "current_biological_age": current_bio_age,
            "projection_years": list(range(self.HORIZON_YEARS + 1)),
            "projections": projections,
            "summary": {
                "no_intervention_10yr": projections["no_intervention"][-1],
                "lifestyle_10yr": projections["lifestyle_intervention"][-1],
                "lifestyle_pharma_10yr": projections["lifestyle_plus_pharma"][-1],
                "pharmacological_applicable": has_metabolic,
            },
        }
