"""
Agent 1 — Biological Age Agent

Predicts biological age using a trained RandomForestRegressor model.
Calculates age gap and classifies risk based on accelerated aging.
"""

import joblib
from pathlib import Path
from typing import Any


class BiologicalAgeAgent:
    """Predicts biological age from clinical biomarkers."""

    def __init__(self, model_path: Path | None = None):
        if model_path is None:
            base = Path(__file__).resolve().parent.parent
            model_path = base / "models" / "biological_age_model.pkl"
            if not model_path.exists():
                # Fallback: logitivity-ai project
                model_path = base.parent / "logitivity-ai" / "biological_age_model.pkl"
        self.model = joblib.load(model_path)
        self.feature_order = ["BMXBMI", "BMXWAIST", "systolic_bp", "diastolic_bp", "pulse_rate"]

    def _classify_risk(self, age_gap: float) -> str:
        """Classify risk based on age gap thresholds."""
        if age_gap > 10:
            return "High risk"
        elif age_gap > 5:
            return "Moderate risk"
        else:
            return "Low risk"

    def analyze(self, age: float, bmi: float, waist: float, systolic_bp: float, diastolic_bp: float, pulse: float) -> dict[str, Any]:
        """
        Predict biological age and compute risk metrics.

        Returns:
            biological_age: Predicted biological age
            age_gap: biological_age - chronological_age
            risk_category: High / Moderate / Low
        """
        X = [[bmi, waist, systolic_bp, diastolic_bp, pulse]]
        biological_age = float(self.model.predict(X)[0])
        age_gap = biological_age - age

        return {
            "biological_age": round(biological_age, 1),
            "age_gap": round(age_gap, 1),
            "risk_category": self._classify_risk(age_gap),
        }
