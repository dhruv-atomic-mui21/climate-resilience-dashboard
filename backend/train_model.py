"""
Train multi-output GradientBoostingRegressor for 5 risk scores.
Outputs: models/risk_model.joblib, models/scaler.joblib, models/features.json
Run: python train_model.py
"""

import json
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

DATA_PATH   = Path(__file__).parent.parent / "data" / "climate_risk.parquet"
MODELS_PATH = Path(__file__).parent.parent / "models"

FEATURE_COLS = [
    "lat", "lon", "elevation_m", "slope_deg", "coast_dist_km",
    "temp_c", "precip_mm", "drought_index", "fire_weather_idx",
    "population_density", "infra_score", "gdp_per_capita",
]
TARGET_COLS = ["flood_risk", "heat_risk", "fire_risk", "drought_risk", "composite_risk"]

def train():
    df = pd.read_parquet(DATA_PATH)
    X, y = df[FEATURE_COLS].values, df[TARGET_COLS].values

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.15, random_state=42)

    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_tr)
    X_te_s = scaler.transform(X_te)

    base = GradientBoostingRegressor(
        n_estimators=200, max_depth=5, learning_rate=0.08,
        subsample=0.8, random_state=42
    )
    model = MultiOutputRegressor(base, n_jobs=-1)
    model.fit(X_tr_s, y_tr)

    preds = model.predict(X_te_s).clip(0, 1)
    for i, t in enumerate(TARGET_COLS):
        mae = mean_absolute_error(y_te[:, i], preds[:, i])
        r2  = r2_score(y_te[:, i], preds[:, i])
        print(f"  {t}: MAE={mae:.4f}  R²={r2:.4f}")

    MODELS_PATH.mkdir(exist_ok=True)
    joblib.dump(model,  MODELS_PATH / "risk_model.joblib")
    joblib.dump(scaler, MODELS_PATH / "scaler.joblib")
    with open(MODELS_PATH / "features.json", "w") as f:
        json.dump({"features": FEATURE_COLS, "targets": TARGET_COLS}, f, indent=2)

    print(f"\nSaved model artifacts → {MODELS_PATH}")

if __name__ == "__main__":
    train()
