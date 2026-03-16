# Logitivity AI — Biological Age & Longevity Platform

Research-grade healthcare AI for biological age prediction, longevity interventions, and Digital Twin aging simulation.

## Features

- **Biological Age Prediction** — RandomForest model trained on NHANES biomarkers
- **Driver Analysis** — Detects accelerated aging drivers (waist, BMI, blood pressure, pulse)
- **Recommendation Engine** — Evidence-based lifestyle and pharmacological interventions
- **Digital Twin Simulation** — 10-year aging trajectory projections under different interventions
- **Clinical Dashboard** — Dark-mode web UI for patient analysis

## Project Structure

```
logitivity-ai/
├── logitivity-ai/           # Core app
│   ├── src/
│   │   ├── api/
│   │   │   └── predict_age.py    # FastAPI + HTML dashboard
│   │   └── nhanes.py             # NHANES data pipeline & model training
│   └── data/                     # NHANES XPT files & outputs
├── longevity_ai/             # Agentic Longevity AI Platform
│   ├── agents/               # AI agents
│   │   ├── biological_age_agent.py
│   │   ├── driver_agent.py
│   │   ├── reasoning_agent.py
│   │   ├── knowledge_agent.py
│   │   ├── intervention_agent.py
│   │   ├── pharmacological_agent.py
│   │   ├── clinical_trial_agent.py
│   │   └── digital_twin_agent.py
│   ├── api/main.py           # FastAPI backend
│   ├── dashboard/app.py      # Streamlit dashboard
│   └── models/               # Trained model
└── README.md
```

## Quick Start

1. **Clone and setup:**
   ```bash
   git clone https://github.com/shineharsha03/logitivity-ai.git
   cd logitivity-ai
   pip install pandas scikit-learn joblib fastapi uvicorn requests streamlit plotly
   ```

2. **Train model** (required on first run):
   ```bash
   python logitivity-ai/src/nhanes.py
   ```
   Place NHANES XPT files in `logitivity-ai/data/` (DEMO_L.xpt, BMX_L.xpt, BPXO_L.xpt).

## Setup

```bash
# Install dependencies
pip install pandas scikit-learn joblib fastapi uvicorn requests streamlit plotly

# Train model (run NHANES pipeline)
python logitivity-ai/src/nhanes.py
```

## Run Logitivity App (HTML Dashboard)

```bash
python -m uvicorn logitivity-ai.src.api.predict_age:app --host 0.0.0.0 --port 8005
```

Open **http://localhost:8005** — Dark-mode dashboard with Digital Twin simulation.

## Run Longevity AI Platform

```bash
# API
python longevity_ai/run_api.py   # Port 8003

# Streamlit Dashboard
streamlit run longevity_ai/dashboard/app.py
```

## Input Biomarkers

- Chronological Age
- BMI
- Waist Circumference (cm)
- Systolic Blood Pressure (mmHg)
- Diastolic Blood Pressure (mmHg)
- Pulse Rate (bpm)

## Digital Twin Simulation

Projects biological age over 10 years for three scenarios:

1. **No Intervention** — ~1 year biological aging per calendar year
2. **Lifestyle** — ~25% slower (exercise, Mediterranean diet, weight management)
3. **Lifestyle + Pharmacological** — ~40% slower (when metabolic risk detected)

## Disclaimer

This AI system provides clinical decision support only. Medication decisions must be made by licensed physicians.

## License

MIT
