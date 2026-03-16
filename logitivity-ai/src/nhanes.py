import pandas as pd
import joblib
from pathlib import Path

# Resolve paths relative to this script's location
script_dir = Path(__file__).resolve().parent
project_dir = script_dir.parent
data_dir = project_dir / "data"

demo_path = data_dir / "DEMO_L.xpt"
bmx_path = data_dir / "BMX_L.xpt"
bpxo_path = data_dir / "BPXO_L.xpt"

demo = pd.read_sas(demo_path)
bmx = pd.read_sas(bmx_path)
bpxo = pd.read_sas(bpxo_path)

# Merge on SEQN (respondent ID)
merged = pd.merge(demo, bmx, on="SEQN", how="inner")
merged = pd.merge(merged, bpxo, on="SEQN", how="inner")

# Map to feature names (BPXOSY1/BPXODI1 = blood pressure, BPXOPLS = pulse)
merged = merged.rename(columns={
    "BPXOSY1": "systolic_bp",
    "BPXODI1": "diastolic_bp",
    "BPXOPLS1": "pulse_rate",
})

features = [
    "RIDAGEYR",
    "BMXBMI",
    "BMXWAIST",
    "systolic_bp",
    "diastolic_bp",
    "pulse_rate",
]

dataset = merged[features].copy()
output_path = data_dir / "final_dataset.csv"
dataset.to_csv(output_path, index=False)

print(dataset.head())
print(dataset.shape)

# Drop rows with missing values for model training
dataset_clean = dataset.dropna(subset=features)
X = dataset_clean.drop("RIDAGEYR", axis=1)
y = dataset_clean["RIDAGEYR"]
print(X.head())

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)
y_pred = model.predict(X)
dataset_clean["predicted_age"] = y_pred

mae = mean_absolute_error(y, y_pred)
r2 = r2_score(y, y_pred)
print(f"Mean Absolute Error: {mae:.4f}")
print(f"R² Score: {r2:.4f}")
print(dataset_clean[["RIDAGEYR", "predicted_age"]].head())

dataset_clean["age_gap"] = dataset_clean["predicted_age"] - dataset_clean["RIDAGEYR"]
print(dataset_clean["age_gap"].head())

importance = pd.DataFrame({"feature": X.columns, "importance": model.feature_importances_})
importance = importance.sort_values(by="importance", ascending=False)
print(importance)

# Individuals where predicted_age is >= 8 years older than RIDAGEYR
fasting_individuals = dataset_clean[dataset_clean["age_gap"] >= 8]
print(f"Number of fasting individuals: {len(fasting_individuals)}")
print(fasting_individuals.head())

def classify_risk(age_gap):
    if age_gap >= 8:
        return "High risk"
    elif age_gap >= 6:
        return "Medium risk"
    else:
        return "Low risk"

dataset_clean["risk_level"] = dataset_clean["age_gap"].apply(classify_risk)
print(dataset_clean["risk_level"].head())


# Recommendation Engine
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


def get_recommendations(patient_age: float, biological_age: float, top_n: int = 2) -> dict:
    """Generate personalized recommendations based on age gap and main drivers."""
    age_gap = biological_age - patient_age
    drivers = []
    interventions = set()

    if age_gap > 0:
        for feat in importance["feature"].head(top_n):
            drivers.append(FEATURE_DRIVERS.get(feat, feat))
            for interv in FEATURE_INTERVENTIONS.get(feat, []):
                interventions.add(interv)

    return {
        "patient_age": patient_age,
        "biological_age": biological_age,
        "age_gap": age_gap,
        "main_drivers": drivers if drivers else ["No significant drivers (biological age ≤ chronological age)"],
        "recommended_interventions": sorted(interventions) if interventions else ["Maintain current healthy lifestyle"],
    }


def print_recommendations(patient_age: float, biological_age: float):
    """Print formatted recommendation report."""
    rec = get_recommendations(patient_age, biological_age)
    print("\n" + "=" * 50)
    print("BIOLOGICAL AGE RECOMMENDATION REPORT")
    print("=" * 50)
    print(f"Patient Age: {rec['patient_age']:.0f}")
    print(f"Biological Age: {rec['biological_age']:.0f}")
    print(f"\nMain Drivers")
    for d in rec["main_drivers"]:
        print(f"  • {d}")
    print(f"\nRecommended Interventions")
    for i in rec["recommended_interventions"]:
        print(f"  • {i}")
    print("=" * 50)


# Example: Patient Age 45, Biological Age 60
print_recommendations(patient_age=45, biological_age=60)

model_path = project_dir / "biological_age_model.pkl"
joblib.dump(model, model_path)
print(f"\nModel saved to: {model_path}")