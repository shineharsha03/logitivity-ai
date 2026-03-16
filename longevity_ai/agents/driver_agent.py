"""
Agent 2 — Driver Analysis Agent

Identifies biomarker drivers of accelerated aging using evidence-based thresholds.
"""

class DriverAnalysisAgent:
    """Detects clinical drivers of accelerated biological aging."""

    # Evidence-based thresholds for aging drivers
    WAIST_VISCERAL_THRESHOLD = 100  # cm - visceral adiposity
    BMI_OBESITY_THRESHOLD = 30
    BMI_METABOLIC_RISK_THRESHOLD = 28
    SYSTOLIC_CVD_THRESHOLD = 130  # mmHg
    PULSE_STRESS_THRESHOLD = 85  # bpm

    def analyze(
        self,
        bmi: float,
        waist: float,
        systolic_bp: float,
        diastolic_bp: float,
        pulse: float,
    ) -> list[str]:
        """
        Return list of detected aging drivers.

        Rules:
        - waist > 100 → visceral fat driver
        - BMI > 30 → obesity driver
        - systolic_bp > 130 → cardiovascular driver
        - pulse > 85 → cardiovascular stress
        """
        drivers: list[str] = []

        if waist > self.WAIST_VISCERAL_THRESHOLD:
            drivers.append("visceral fat (elevated waist circumference)")

        if bmi > self.BMI_OBESITY_THRESHOLD:
            drivers.append("obesity (elevated BMI)")

        if systolic_bp > self.SYSTOLIC_CVD_THRESHOLD:
            drivers.append("cardiovascular (elevated blood pressure)")

        if pulse > self.PULSE_STRESS_THRESHOLD:
            drivers.append("cardiovascular stress (elevated resting heart rate)")

        # Additional: diastolic hypertension
        if diastolic_bp > 85:
            drivers.append("cardiovascular (elevated diastolic pressure)")

        return drivers if drivers else ["No significant drivers detected"]
