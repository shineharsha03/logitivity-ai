# Longevity AI — Agentic Longevity AI Platform

Research-grade healthcare AI for biological age prediction and evidence-based longevity interventions.

## Setup

```bash
cd longevity_ai
pip install -r requirements.txt
```

Ensure the model exists at `models/biological_age_model.pkl`. If missing, run the NHANES pipeline in the parent project first.

## Run API

```bash
# From project root (parent of longevity_ai)
cd longevity_ai
python run_api.py
# Or: uvicorn longevity_ai.api.main:app --host 0.0.0.0 --port 8003
```

## Run Dashboard

```bash
streamlit run longevity_ai/dashboard/app.py
```

Configure API URL in the dashboard sidebar if using a different port.

## API

**POST /analyze_patient**

```json
{
  "age": 45,
  "bmi": 28.5,
  "waist": 95,
  "systolic_bp": 130,
  "diastolic_bp": 85,
  "pulse": 78
}
```

## Disclaimer

This AI system provides clinical decision support only. Medication decisions must be made by licensed physicians.
