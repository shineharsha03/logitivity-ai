"""
FastAPI Backend — Longevity AI Platform

Orchestrates all agents and exposes POST /analyze_patient endpoint.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import agents
from longevity_ai.agents.biological_age_agent import BiologicalAgeAgent
from longevity_ai.agents.driver_agent import DriverAnalysisAgent
from longevity_ai.agents.reasoning_agent import ReasoningAgent
from longevity_ai.agents.knowledge_agent import KnowledgeRetrievalAgent
from longevity_ai.agents.intervention_agent import InterventionPlanningAgent
from longevity_ai.agents.pharmacological_agent import PharmacologicalAgent
from longevity_ai.agents.clinical_trial_agent import ClinicalTrialAgent
from longevity_ai.agents.digital_twin_agent import DigitalTwinAgent

app = FastAPI(
    title="Longevity AI Platform",
    description="Research-grade healthcare AI for biological age prediction and longevity interventions.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
bio_agent = BiologicalAgeAgent()
driver_agent = DriverAnalysisAgent()
reasoning_agent = ReasoningAgent()
knowledge_agent = KnowledgeRetrievalAgent()
intervention_agent = InterventionPlanningAgent()
pharma_agent = PharmacologicalAgent()
trial_agent = ClinicalTrialAgent()
digital_twin_agent = DigitalTwinAgent()


class PatientInput(BaseModel):
    """Input biomarkers for analysis."""

    age: float
    bmi: float
    waist: float
    systolic_bp: float
    diastolic_bp: float
    pulse: float


@app.get("/")
async def root():
    """Health check."""
    return {"status": "ok", "service": "Longevity AI Platform"}


@app.post("/analyze_patient")
async def analyze_patient(patient: PatientInput):
    """
    Full analysis pipeline: all 7 agents in sequence.

    Pipeline:
    1. Biological Age Agent
    2. Driver Analysis Agent
    3. LLM Reasoning Agent
    4. Medical Knowledge Retrieval
    5. Intervention Planning
    6. Pharmacological Agent
    7. Clinical Trial Agent
    """
    # 1. Biological Age Agent
    bio_result = bio_agent.analyze(
        age=patient.age,
        bmi=patient.bmi,
        waist=patient.waist,
        systolic_bp=patient.systolic_bp,
        diastolic_bp=patient.diastolic_bp,
        pulse=patient.pulse,
    )

    # 2. Driver Analysis Agent
    drivers = driver_agent.analyze(
        bmi=patient.bmi,
        waist=patient.waist,
        systolic_bp=patient.systolic_bp,
        diastolic_bp=patient.diastolic_bp,
        pulse=patient.pulse,
    )

    # 3. LLM Reasoning Agent
    clinical_explanation = reasoning_agent.analyze(
        biological_age=bio_result["biological_age"],
        age_gap=bio_result["age_gap"],
        drivers=drivers,
        risk_category=bio_result["risk_category"],
    )

    # 4. Medical Knowledge Retrieval Agent
    research_articles = knowledge_agent.analyze(drivers)

    # 5. Intervention Planning Agent
    lifestyle_interventions = intervention_agent.analyze(drivers)

    # 6. Pharmacological Agent
    pharmacological_suggestions = pharma_agent.analyze(
        bmi=patient.bmi,
        waist=patient.waist,
        drivers=drivers,
    )

    # 7. Clinical Trial Agent
    clinical_trials = trial_agent.analyze(drivers)

    # 8. Digital Twin Aging Simulation Agent
    patient_data = {
        "chronological_age": patient.age,
        "biological_age": bio_result["biological_age"],
        "age_gap": bio_result["age_gap"],
        "bmi": patient.bmi,
        "waist": patient.waist,
        "systolic_bp": patient.systolic_bp,
        "diastolic_bp": patient.diastolic_bp,
        "pulse": patient.pulse,
        "drivers": drivers,
    }
    aging_simulation = digital_twin_agent.simulate_aging(patient_data)

    return {
        "chronological_age": patient.age,
        "biological_age": bio_result["biological_age"],
        "age_gap": bio_result["age_gap"],
        "risk_category": bio_result["risk_category"],
        "drivers_of_aging": drivers,
        "clinical_explanation": clinical_explanation,
        "lifestyle_interventions": lifestyle_interventions,
        "pharmacological_considerations": pharmacological_suggestions,
        "relevant_research": research_articles,
        "clinical_trials": clinical_trials,
        "aging_simulation": aging_simulation,
        "disclaimer": (
            "This AI system provides clinical decision support only. "
            "Medication decisions must be made by licensed physicians."
        ),
    }
