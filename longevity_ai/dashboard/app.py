"""
Streamlit Doctor Dashboard — Longevity AI Clinical Research Dashboard

Interactive clinical dashboard for biological age analysis and longevity interventions.
"""

import sys
from pathlib import Path

import streamlit as st
import requests
import plotly.graph_objects as go

# Ensure longevity_ai package is importable
_root = Path(__file__).resolve().parent.parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

DEFAULT_API_URL = "http://localhost:8003"
DISCLAIMER = (
    "**This AI system provides clinical decision support only. "
    "Medication decisions must be made by licensed physicians.**"
)


def analyze_patient(age: float, bmi: float, waist: float, systolic_bp: float, diastolic_bp: float, pulse: float, api_url: str = DEFAULT_API_URL):
    """Call the FastAPI backend and return analysis results."""
    try:
        resp = requests.post(
            f"{api_url}/analyze_patient",
            json={
                "age": age,
                "bmi": bmi,
                "waist": waist,
                "systolic_bp": systolic_bp,
                "diastolic_bp": diastolic_bp,
                "pulse": pulse,
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to API. Ensure the FastAPI server is running on port 8000."}
    except Exception as e:
        return {"error": str(e)}


def main():
    st.set_page_config(
        page_title="Longevity AI Clinical Research Dashboard",
        page_icon="🏥",
        layout="wide",
    )

    # Sidebar config
    with st.sidebar:
        st.header("Configuration")
        api_url = st.text_input("API URL", value="http://localhost:8003", help="FastAPI server address")

    st.title("🏥 Longevity AI Clinical Research Dashboard")
    st.markdown("---")

    # Input section
    with st.container():
        st.subheader("Patient Biomarkers")
        col1, col2, col3 = st.columns(3)
        with col1:
            age = st.number_input("Chronological Age (years)", min_value=8, max_value=120, value=45, step=1)
            bmi = st.number_input("BMI", min_value=10.0, max_value=80.0, value=28.5, step=0.1)
        with col2:
            waist = st.number_input("Waist Circumference (cm)", min_value=40, max_value=200, value=95, step=1)
            systolic_bp = st.number_input("Systolic BP (mmHg)", min_value=60, max_value=250, value=130, step=1)
        with col3:
            diastolic_bp = st.number_input("Diastolic BP (mmHg)", min_value=40, max_value=150, value=85, step=1)
            pulse = st.number_input("Pulse Rate (bpm)", min_value=40, max_value=200, value=78, step=1)

        analyze_btn = st.button("Analyze Patient", type="primary", use_container_width=True)

    if analyze_btn:
        with st.spinner("Running analysis pipeline..."):
            result = analyze_patient(age, bmi, waist, systolic_bp, diastolic_bp, pulse, api_url)

        if "error" in result:
            st.error(result["error"])
            return

        st.markdown("---")
        st.subheader("Analysis Results")

        # Biological Age, Age Gap, Risk Category
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Biological Age", f"{result['biological_age']} years")
        with col2:
            gap = result["age_gap"]
            gap_color = "🔴" if gap > 10 else "🟡" if gap > 5 else "🟢"
            st.metric("Age Gap", f"{gap_color} {gap:+.1f} years")
        with col3:
            risk = result["risk_category"]
            st.metric("Risk Category", risk)

        st.markdown("---")

        # Drivers of Aging
        st.subheader("Drivers of Aging")
        drivers = result.get("drivers_of_aging", [])
        if drivers:
            for d in drivers:
                st.markdown(f"- {d}")
        else:
            st.info("No significant drivers detected.")

        st.markdown("---")

        # Clinical Explanation
        st.subheader("Clinical Explanation")
        st.info(result.get("clinical_explanation", "N/A"))

        st.markdown("---")

        # Lifestyle Interventions
        st.subheader("Lifestyle Interventions")
        interventions = result.get("lifestyle_interventions", [])
        for i in interventions:
            st.markdown(f"- {i}")

        st.markdown("---")

        # Pharmacological Considerations
        st.subheader("Pharmacological Considerations")
        pharma = result.get("pharmacological_considerations", [])
        for p in pharma:
            with st.expander(f"**{p.get('medication_class', 'N/A')}** — {p.get('examples', '')}"):
                st.write(p.get("rationale", ""))

        st.markdown("---")

        # Relevant Research Articles
        st.subheader("Relevant Research Articles")
        articles = result.get("relevant_research", [])
        for a in articles:
            st.markdown(f"- **{a.get('title', 'N/A')}** ({a.get('publication_year', 'N/A')})")

        st.markdown("---")

        # Clinical Trials
        st.subheader("Clinical Trials")
        trials = result.get("clinical_trials", [])
        for t in trials:
            with st.expander(t.get("title", "N/A")):
                st.write(f"**Location:** {t.get('location', 'N/A')}")
                st.write(f"**Phase:** {t.get('phase', 'N/A')}")
                elig = t.get("eligibility_summary", "N/A")
                st.write(f"**Eligibility:** {str(elig)[:300]}...")

        st.markdown("---")

        # Digital Twin Aging Simulation (from API or computed locally)
        sim = result.get("aging_simulation")
        if not sim and "biological_age" in result:
            try:
                from longevity_ai.agents.digital_twin_agent import DigitalTwinAgent
                agent = DigitalTwinAgent()
                patient_data = {
                    "chronological_age": result.get("chronological_age", age),
                    "biological_age": result["biological_age"],
                    "age_gap": result.get("age_gap", 0),
                    "bmi": bmi,
                    "waist": waist,
                    "systolic_bp": systolic_bp,
                    "diastolic_bp": diastolic_bp,
                    "pulse": pulse,
                    "drivers": result.get("drivers_of_aging", []),
                }
                sim = agent.simulate_aging(patient_data)
            except Exception:
                sim = None
        if sim:
            st.subheader("Digital Twin Aging Simulation")
            st.caption("Projected Biological Age Over Time (10-year horizon)")

            bio_age = sim.get("current_biological_age", 0)
            proj = sim.get("projections", {})
            summary = sim.get("summary", {})

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    "No Intervention → 10 years",
                    f"{summary.get('no_intervention_10yr', 0):.1f} years",
                    delta=f"+{summary.get('no_intervention_10yr', 0) - bio_age:.1f} vs current",
                )
            with col2:
                st.metric(
                    "Lifestyle Intervention → 10 years",
                    f"{summary.get('lifestyle_10yr', 0):.1f} years",
                    delta=f"+{summary.get('lifestyle_10yr', 0) - bio_age:.1f} vs current",
                )
            with col3:
                pharma_label = "Lifestyle + Pharma → 10 years" if summary.get("pharmacological_applicable") else "Lifestyle + Pharma (N/A)"
                st.metric(
                    pharma_label,
                    f"{summary.get('lifestyle_pharma_10yr', 0):.1f} years",
                    delta=f"+{summary.get('lifestyle_pharma_10yr', 0) - bio_age:.1f} vs current",
                )

            # Plotly chart
            years = sim.get("projection_years", list(range(11)))
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=years,
                    y=proj.get("no_intervention", []),
                    mode="lines+markers",
                    name="No Intervention",
                    line=dict(color="#ef4444", width=2),
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=years,
                    y=proj.get("lifestyle_intervention", []),
                    mode="lines+markers",
                    name="Lifestyle Intervention",
                    line=dict(color="#22c55e", width=2),
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=years,
                    y=proj.get("lifestyle_plus_pharma", []),
                    mode="lines+markers",
                    name="Lifestyle + Pharmacological",
                    line=dict(color="#3b82f6", width=2),
                )
            )
            fig.update_layout(
                title="Projected Biological Age Over Time",
                xaxis_title="Years",
                yaxis_title="Biological Age (years)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                margin=dict(t=60),
                template="plotly_white",
                height=400,
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.warning(DISCLAIMER)


if __name__ == "__main__":
    main()
