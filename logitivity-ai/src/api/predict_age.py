from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import joblib
import uvicorn
from pathlib import Path

app = FastAPI()

model_path = Path(__file__).resolve().parent.parent.parent / "biological_age_model.pkl"
model = joblib.load(model_path)

FEATURE_ORDER = ["BMXBMI", "BMXWAIST", "systolic_bp", "diastolic_bp", "pulse_rate"]
FEATURE_IMPORTANCE_ORDER = ["BMXWAIST", "systolic_bp", "BMXBMI", "diastolic_bp", "pulse_rate"]
FEATURE_DRIVERS = {
    "BMXWAIST": "high waist circumference",
    "BMXBMI": "elevated BMI",
    "systolic_bp": "elevated blood pressure",
    "diastolic_bp": "elevated blood pressure",
    "pulse_rate": "elevated resting heart rate",
}
FEATURE_INTERVENTIONS = {
    "BMXWAIST": ["150 min/week aerobic exercise", "Mediterranean diet", "weight reduction program"],
    "BMXBMI": ["150 min/week aerobic exercise", "Mediterranean diet", "weight reduction program"],
    "systolic_bp": ["150 min/week aerobic exercise", "Mediterranean diet", "reduce sodium intake"],
    "diastolic_bp": ["150 min/week aerobic exercise", "Mediterranean diet", "reduce sodium intake"],
    "pulse_rate": ["150 min/week aerobic exercise", "stress reduction", "adequate sleep"],
}


class PatientData(BaseModel):
    BMXBMI: float
    BMXWAIST: float
    systolic_bp: float
    diastolic_bp: float
    pulse_rate: float


class DashboardData(BaseModel):
    chronological_age: float
    BMXBMI: float
    BMXWAIST: float
    systolic_bp: float
    diastolic_bp: float
    pulse_rate: float


def _classify_risk(age_gap: float) -> str:
    if age_gap >= 8:
        return "High risk"
    elif age_gap >= 6:
        return "Medium risk"
    else:
        return "Low risk"


def _get_recommendations(chronological_age: float, biological_age: float, top_n: int = 2) -> tuple[list[str], list[str]]:
    age_gap = biological_age - chronological_age
    drivers = []
    interventions = set()
    if age_gap > 0:
        for feat in FEATURE_IMPORTANCE_ORDER[:top_n]:
            drivers.append(FEATURE_DRIVERS.get(feat, feat))
            for interv in FEATURE_INTERVENTIONS.get(feat, []):
                interventions.add(interv)
    return (
        drivers or ["No significant drivers (biological age ≤ chronological age)"],
        sorted(interventions) if interventions else ["Maintain current healthy lifestyle"],
    )


@app.post("/predict_age")
async def predict_age(patient_data: PatientData):
    X = [[
        patient_data.BMXBMI,
        patient_data.BMXWAIST,
        patient_data.systolic_bp,
        patient_data.diastolic_bp,
        patient_data.pulse_rate,
    ]]
    predicted_age = float(model.predict(X)[0])
    return {"predicted_age": predicted_age}


def _simulate_aging(chronological_age: float, biological_age: float, bmi: float, waist: float) -> dict:
    """Digital Twin: 10-year aging projections."""
    has_metabolic = bmi >= 30 or waist >= 100 or (bmi >= 28 and bmi < 30)
    rate_no = 1.0
    rate_lifestyle = 0.75
    rate_pharma = 0.6 if has_metabolic else 0.75
    years = list(range(11))
    return {
        "current_biological_age": biological_age,
        "projection_years": years,
        "projections": {
            "no_intervention": [round(biological_age + rate_no * y, 1) for y in years],
            "lifestyle_intervention": [round(biological_age + rate_lifestyle * y, 1) for y in years],
            "lifestyle_plus_pharma": [round(biological_age + rate_pharma * y, 1) for y in years],
        },
        "summary": {
            "no_intervention_10yr": round(biological_age + rate_no * 10, 1),
            "lifestyle_10yr": round(biological_age + rate_lifestyle * 10, 1),
            "lifestyle_pharma_10yr": round(biological_age + rate_pharma * 10, 1),
            "pharmacological_applicable": has_metabolic,
        },
    }


@app.post("/dashboard")
async def get_dashboard_data(data: DashboardData):
    X = [[data.BMXBMI, data.BMXWAIST, data.systolic_bp, data.diastolic_bp, data.pulse_rate]]
    biological_age = float(model.predict(X)[0])
    age_gap = biological_age - data.chronological_age
    risk_category = _classify_risk(age_gap)
    main_drivers, recommended_interventions = _get_recommendations(data.chronological_age, biological_age)
    aging_simulation = _simulate_aging(data.chronological_age, biological_age, data.BMXBMI, data.BMXWAIST)
    return {
        "chronological_age": data.chronological_age,
        "biological_age": round(biological_age, 1),
        "age_gap": round(age_gap, 1),
        "risk_category": risk_category,
        "main_drivers": main_drivers,
        "recommended_interventions": recommended_interventions,
        "aging_simulation": aging_simulation,
    }


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return DASHBOARD_HTML


DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Biological Age Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0f0f12;
            --surface: #1a1a1f;
            --card: #222228;
            --accent: #00d4aa;
            --accent-dim: #00a884;
            --text: #e8e8e8;
            --text-muted: #888;
            --danger: #ff6b6b;
            --warning: #ffc107;
            --success: #4ade80;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'DM Sans', sans-serif;
            background: var(--bg);
            color: var(--text);
            min-height: 100vh;
            padding: 2rem;
        }
        .container { max-width: 900px; margin: 0 auto; }
        h1 {
            font-size: 1.75rem;
            font-weight: 700;
            margin-bottom: 2rem;
            color: var(--accent);
        }
        .form-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 1rem;
            margin-bottom: 2rem;
        }
        .form-group label {
            display: block;
            font-size: 0.8rem;
            color: var(--text-muted);
            margin-bottom: 0.35rem;
        }
        .form-group input {
            width: 100%;
            padding: 0.6rem 0.8rem;
            background: var(--card);
            border: 1px solid #333;
            border-radius: 8px;
            color: var(--text);
            font-size: 0.95rem;
        }
        .form-group input:focus {
            outline: none;
            border-color: var(--accent);
        }
        button {
            background: var(--accent);
            color: var(--bg);
            border: none;
            padding: 0.75rem 1.5rem;
            font-size: 1rem;
            font-weight: 600;
            border-radius: 8px;
            cursor: pointer;
            font-family: inherit;
        }
        button:hover { background: var(--accent-dim); }
        .results {
            margin-top: 2rem;
            display: none;
        }
        .results.visible { display: block; }
        .card {
            background: var(--card);
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
            border: 1px solid #2a2a30;
        }
        .card h3 {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-muted);
            margin-bottom: 0.5rem;
        }
        .card .value {
            font-size: 1.5rem;
            font-weight: 700;
        }
        .card .value.accent { color: var(--accent); }
        .card .value.danger { color: var(--danger); }
        .card .value.warning { color: var(--warning); }
        .card .value.success { color: var(--success); }
        .card ul {
            list-style: none;
        }
        .card li {
            padding: 0.4rem 0;
            padding-left: 1rem;
            position: relative;
        }
        .card li::before {
            content: "•";
            position: absolute;
            left: 0;
            color: var(--accent);
        }
        .grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; }
        .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1rem; }
        .sim-metric { padding: 0.5rem 0; }
        .plotly-dark { margin-top: 1rem; min-height: 350px; border-radius: 8px; overflow: hidden; background: var(--card); }
        @media (max-width: 600px) {
            .form-grid, .grid-2, .grid-3 { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Biological Age Dashboard</h1>
        <form id="dashboardForm">
            <div class="form-grid">
                <div class="form-group">
                    <label>Chronological Age (years)</label>
                    <input type="number" name="chronological_age" required min="8" max="120" step="0.1" placeholder="45">
                </div>
                <div class="form-group">
                    <label>BMI</label>
                    <input type="number" name="BMXBMI" required min="10" max="80" step="0.1" placeholder="27.5">
                </div>
                <div class="form-group">
                    <label>Waist Circumference (cm)</label>
                    <input type="number" name="BMXWAIST" required min="40" max="200" step="0.1" placeholder="95">
                </div>
                <div class="form-group">
                    <label>Systolic BP (mmHg)</label>
                    <input type="number" name="systolic_bp" required min="60" max="250" placeholder="120">
                </div>
                <div class="form-group">
                    <label>Diastolic BP (mmHg)</label>
                    <input type="number" name="diastolic_bp" required min="40" max="150" placeholder="80">
                </div>
                <div class="form-group">
                    <label>Pulse Rate (bpm)</label>
                    <input type="number" name="pulse_rate" required min="40" max="200" placeholder="72">
                </div>
            </div>
            <button type="submit">Analyze</button>
        </form>
        <div id="results" class="results">
            <div class="grid-2">
                <div class="card">
                    <h3>Chronological Age</h3>
                    <div class="value" id="chronAge">—</div>
                </div>
                <div class="card">
                    <h3>Biological Age</h3>
                    <div class="value accent" id="bioAge">—</div>
                </div>
                <div class="card">
                    <h3>Age Gap</h3>
                    <div class="value" id="ageGap">—</div>
                </div>
                <div class="card">
                    <h3>Risk Category</h3>
                    <div class="value" id="riskCat">—</div>
                </div>
            </div>
            <div class="card">
                <h3>Main Drivers</h3>
                <ul id="mainDrivers"></ul>
            </div>
            <div class="card">
                <h3>Recommended Interventions</h3>
                <ul id="interventions"></ul>
            </div>
            <div class="card digital-twin-card">
                <h3>Digital Twin Aging Simulation</h3>
                <p style="font-size:0.85rem;color:var(--text-muted);margin-bottom:1rem;">Projected Biological Age Over Time (10-year horizon)</p>
                <div class="grid-3">
                    <div class="sim-metric"><span style="color:var(--text-muted);font-size:0.8rem;">No Intervention → 10 yr</span><div class="value" id="simNo">—</div></div>
                    <div class="sim-metric"><span style="color:var(--text-muted);font-size:0.8rem;">Lifestyle → 10 yr</span><div class="value accent" id="simLifestyle">—</div></div>
                    <div class="sim-metric"><span style="color:var(--text-muted);font-size:0.8rem;">Lifestyle + Pharma → 10 yr</span><div class="value" id="simPharma">—</div></div>
                </div>
                <div id="plotlyChart" class="plotly-dark"></div>
            </div>
        </div>
    </div>
    <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
    <script>
        const form = document.getElementById('dashboardForm');
        const results = document.getElementById('results');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const fd = new FormData(form);
            const data = {
                chronological_age: parseFloat(fd.get('chronological_age')),
                BMXBMI: parseFloat(fd.get('BMXBMI')),
                BMXWAIST: parseFloat(fd.get('BMXWAIST')),
                systolic_bp: parseFloat(fd.get('systolic_bp')),
                diastolic_bp: parseFloat(fd.get('diastolic_bp')),
                pulse_rate: parseFloat(fd.get('pulse_rate'))};
            const res = await fetch('/dashboard', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            const json = await res.json();
            results.classList.add('visible');
            document.getElementById('chronAge').textContent = json.chronological_age + ' years';
            document.getElementById('bioAge').textContent = json.biological_age + ' years';
            const gapEl = document.getElementById('ageGap');
            gapEl.textContent = (json.age_gap >= 0 ? '+' : '') + json.age_gap + ' years';
            gapEl.className = 'value ' + (json.age_gap >= 8 ? 'danger' : json.age_gap >= 6 ? 'warning' : 'success');
            document.getElementById('riskCat').textContent = json.risk_category;
            document.getElementById('riskCat').className = 'value ' + (json.risk_category === 'High risk' ? 'danger' : json.risk_category === 'Medium risk' ? 'warning' : 'success');
            document.getElementById('mainDrivers').innerHTML = json.main_drivers.map(d => '<li>' + d + '</li>').join('');
            document.getElementById('interventions').innerHTML = json.recommended_interventions.map(i => '<li>' + i + '</li>').join('');
            if (json.aging_simulation) {
                const s = json.aging_simulation.summary;
                document.getElementById('simNo').textContent = s.no_intervention_10yr + ' years';
                document.getElementById('simLifestyle').textContent = s.lifestyle_10yr + ' years';
                document.getElementById('simPharma').textContent = s.lifestyle_pharma_10yr + ' years';
                const p = json.aging_simulation.projections;
                const years = json.aging_simulation.projection_years;
                const darkLayout = {
                    paper_bgcolor: '#1a1a1f',
                    plot_bgcolor: '#222228',
                    font: { color: '#e8e8e8', family: 'DM Sans, sans-serif' },
                    margin: { t: 40, b: 50, l: 60, r: 30 },
                    xaxis: { title: 'Years', gridcolor: '#333', zerolinecolor: '#333', titlefont: { color: '#e8e8e8' } },
                    yaxis: { title: 'Biological Age (years)', gridcolor: '#333', zerolinecolor: '#333', titlefont: { color: '#e8e8e8' } },
                    legend: { orientation: 'h', y: 1.02, font: { color: '#e8e8e8' }, bgcolor: 'transparent' },
                    height: 350
                };
                Plotly.newPlot('plotlyChart', [
                    { x: years, y: p.no_intervention, name: 'No Intervention', line: { color: '#ef4444', width: 2 }, mode: 'lines+markers' },
                    { x: years, y: p.lifestyle_intervention, name: 'Lifestyle', line: { color: '#22c55e', width: 2 }, mode: 'lines+markers' },
                    { x: years, y: p.lifestyle_plus_pharma, name: 'Lifestyle + Pharma', line: { color: '#3b82f6', width: 2 }, mode: 'lines+markers' }
                ], darkLayout);
            }
        });
    </script>
</body>
</html>
"""


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
