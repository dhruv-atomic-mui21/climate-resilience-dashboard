"""
FastAPI app — Climate Resilience Risk API
Endpoints:
  POST /api/v1/predict        — single or batch risk prediction
  GET  /api/v1/region/{id}   — pre-computed regional snapshot
  GET  /api/v1/alerts         — active early-warning alerts
  GET  /api/v1/trends         — global temperature/precip trend data
  GET  /healthz               — liveness probe
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import List, Optional

import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Climate Resilience Risk API",
    version="1.0.0",
    description="Multi-hazard climate risk scoring: flood, heat, wildfire, drought.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Model loading
# ---------------------------------------------------------------------------
MODELS_DIR = Path(__file__).parent.parent / "models"
_model  = None
_scaler = None
_meta   = None


def _load_artifacts():
    global _model, _scaler, _meta
    if _model is None:
        _model  = joblib.load(MODELS_DIR / "risk_model.joblib")
        _scaler = joblib.load(MODELS_DIR / "scaler.joblib")
        with open(MODELS_DIR / "features.json") as f:
            _meta = json.load(f)


@app.on_event("startup")
def startup():
    try:
        _load_artifacts()
        print("✓ Model artifacts loaded.")
    except FileNotFoundError:
        print("⚠  Model not found — run backend/train_model.py first.")


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class LocationInput(BaseModel):
    lat: float               = Field(..., ge=-90,  le=90)
    lon: float               = Field(..., ge=-180, le=180)
    elevation_m: float       = Field(100.0, ge=0, le=5000)
    slope_deg: float         = Field(5.0,   ge=0, le=90)
    coast_dist_km: float     = Field(200.0, ge=0, le=5000)
    temp_c: float            = Field(20.0,  ge=-60, le=60)
    precip_mm: float         = Field(600.0, ge=0, le=10000)
    drought_index: float     = Field(3.0,   ge=0, le=10)
    fire_weather_idx: float  = Field(30.0,  ge=0, le=100)
    population_density: float= Field(500.0, ge=0, le=100000)
    infra_score: float       = Field(60.0,  ge=0, le=100)
    gdp_per_capita: float    = Field(15000.0, ge=0, le=200000)
    location_name: Optional[str] = None


class RiskScore(BaseModel):
    flood_risk: float
    heat_risk: float
    fire_risk: float
    drought_risk: float
    composite_risk: float
    risk_level: str          # LOW / MEDIUM / HIGH / CRITICAL
    top_hazard: str


class PredictResponse(BaseModel):
    location_name: Optional[str]
    lat: float
    lon: float
    scores: RiskScore
    adaptation_tips: List[str]


class BatchRequest(BaseModel):
    locations: List[LocationInput]


def _classify(composite: float) -> str:
    if composite < 0.25: return "LOW"
    if composite < 0.50: return "MEDIUM"
    if composite < 0.75: return "HIGH"
    return "CRITICAL"


TIPS = {
    "flood_risk":   ["Install flood sensors & early-warning systems",
                     "Restore riparian wetlands as natural buffers",
                     "Elevate critical infrastructure above flood plains"],
    "heat_risk":    ["Deploy urban green corridors & cool roofs",
                     "Establish community cooling centres",
                     "Mandate heat-action plans in municipal policy"],
    "fire_risk":    ["Enforce defensible-space buffers around WUI zones",
                     "Conduct prescribed burns outside fire season",
                     "Deploy IoT fire-detection sensor networks"],
    "drought_risk": ["Implement tiered water pricing & demand management",
                     "Invest in aquifer recharge & rainwater harvesting",
                     "Transition crops to drought-tolerant varieties"],
}


def _adapt_tips(scores_dict: dict) -> List[str]:
    ranked = sorted(
        ["flood_risk", "heat_risk", "fire_risk", "drought_risk"],
        key=lambda k: scores_dict[k], reverse=True
    )
    tips = []
    for h in ranked[:2]:
        tips.extend(TIPS[h][:2])
    return tips[:4]


def _predict_one(loc: LocationInput) -> PredictResponse:
    if _model is None:
        try:
            _load_artifacts()
        except FileNotFoundError:
            raise HTTPException(503, "Model not loaded. Run train_model.py first.")

    feat_order = _meta["features"]
    x = np.array([[getattr(loc, f) for f in feat_order]])
    x_s = _scaler.transform(x)
    preds = _model.predict(x_s).clip(0, 1)[0]
    targets = _meta["targets"]

    scores_dict = dict(zip(targets, preds.tolist()))
    top_hazard = max(
        ["flood_risk", "heat_risk", "fire_risk", "drought_risk"],
        key=lambda k: scores_dict[k]
    ).replace("_risk", "").upper()

    score = RiskScore(
        **scores_dict,
        risk_level=_classify(scores_dict["composite_risk"]),
        top_hazard=top_hazard,
    )
    return PredictResponse(
        location_name=loc.location_name,
        lat=loc.lat, lon=loc.lon,
        scores=score,
        adaptation_tips=_adapt_tips(scores_dict),
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get("/healthz")
def health():
    if _model is None:
        try:
            _load_artifacts()
        except FileNotFoundError:
            pass
    return {"status": "ok", "model_loaded": _model is not None}


@app.post("/api/v1/predict", response_model=PredictResponse)
def predict(loc: LocationInput):
    return _predict_one(loc)


@app.post("/api/v1/predict/batch", response_model=List[PredictResponse])
def predict_batch(req: BatchRequest):
    return [_predict_one(loc) for loc in req.locations]


# ---------------------------------------------------------------------------
# Static regional data (pre-computed exemplars)
# ---------------------------------------------------------------------------
REGIONS = {
    "south-asia":    {"name": "South Asia",    "lat": 23.5,  "lon": 80.0,
                      "flood": 0.78, "heat": 0.82, "fire": 0.35, "drought": 0.55},
    "west-africa":   {"name": "West Africa",   "lat": 10.0,  "lon": 0.0,
                      "flood": 0.45, "heat": 0.75, "fire": 0.60, "drought": 0.70},
    "california":    {"name": "California",    "lat": 36.7,  "lon": -119.4,
                      "flood": 0.30, "heat": 0.65, "fire": 0.88, "drought": 0.72},
    "amazon":        {"name": "Amazon Basin",  "lat": -5.0,  "lon": -60.0,
                      "flood": 0.65, "heat": 0.50, "fire": 0.55, "drought": 0.40},
    "sahel":         {"name": "Sahel Region",  "lat": 14.5,  "lon": 10.0,
                      "flood": 0.25, "heat": 0.90, "fire": 0.45, "drought": 0.92},
    "northern-europe":{"name":"Northern Europe","lat": 54.0, "lon": 15.0,
                      "flood": 0.55, "heat": 0.30, "fire": 0.20, "drought": 0.20},
    "australia":     {"name": "SE Australia",  "lat": -30.0, "lon": 145.0,
                      "flood": 0.35, "heat": 0.75, "fire": 0.85, "drought": 0.68},
    "mekong-delta":  {"name": "Mekong Delta",  "lat": 10.5,  "lon": 105.5,
                      "flood": 0.90, "heat": 0.65, "fire": 0.25, "drought": 0.35},
}


@app.get("/api/v1/region/{region_id}")
def get_region(region_id: str):
    r = REGIONS.get(region_id)
    if not r:
        raise HTTPException(404, f"Region '{region_id}' not found. Valid: {list(REGIONS)}")
    composite = round(0.3*r["flood"] + 0.3*r["heat"] + 0.2*r["fire"] + 0.2*r["drought"], 3)
    hazards = {k: r[k] for k in ("flood", "heat", "fire", "drought")}
    top = max(hazards, key=hazards.get).upper()
    return {
        "region_id": region_id,
        "name": r["name"],
        "lat": r["lat"], "lon": r["lon"],
        "scores": {**{k+"_risk": v for k, v in hazards.items()}, "composite_risk": composite},
        "risk_level": _classify(composite),
        "top_hazard": top,
        "regions": list(REGIONS.keys()),
    }


@app.get("/api/v1/regions")
def list_regions():
    return {"regions": [
        {"id": k, "name": v["name"], "lat": v["lat"], "lon": v["lon"]}
        for k, v in REGIONS.items()
    ]}


# ---------------------------------------------------------------------------
# Early-warning alerts (simulated live feed)
# ---------------------------------------------------------------------------
ALERT_POOL = [
    {"id": "A001", "type": "FLOOD",    "region": "Mekong Delta",   "severity": "HIGH",
     "message": "River levels +2.3m above seasonal average. Evacuate low-lying zones.",
     "issued": "2026-11-28T06:00:00Z"},
    {"id": "A002", "type": "HEATWAVE", "region": "Sahel",           "severity": "CRITICAL",
     "message": "5-day heat dome forecast. Heat index >52°C. Emergency cooling activation.",
     "issued": "2026-11-28T07:00:00Z"},
    {"id": "A003", "type": "WILDFIRE", "region": "SE Australia",    "severity": "HIGH",
     "message": "Red-flag conditions: FWI 94, wind gusts 80 km/h. Fire ban in effect.",
     "issued": "2026-11-28T05:30:00Z"},
    {"id": "A004", "type": "DROUGHT",  "region": "Sahel",           "severity": "CRITICAL",
     "message": "Palmer index −8.2. Groundwater reserves at 12% capacity.",
     "issued": "2026-11-28T04:00:00Z"},
    {"id": "A005", "type": "FLOOD",    "region": "South Asia",      "severity": "MEDIUM",
     "message": "Monsoon surplus 140%. Flash-flood watch for eastern river systems.",
     "issued": "2026-11-28T08:00:00Z"},
    {"id": "A006", "type": "WILDFIRE", "region": "California",      "severity": "HIGH",
     "message": "Santa Ana winds. Red-flag warning until 2026-11-29T18:00Z.",
     "issued": "2026-11-28T03:00:00Z"},
]


@app.get("/api/v1/alerts")
def get_alerts(severity: Optional[str] = None):
    alerts = ALERT_POOL
    if severity:
        alerts = [a for a in alerts if a["severity"] == severity.upper()]
    return {"count": len(alerts), "alerts": alerts}


# ---------------------------------------------------------------------------
# Climate trend data (synthetic time-series)
# ---------------------------------------------------------------------------
@app.get("/api/v1/trends")
def get_trends():
    rng = random.Random(99)
    years = list(range(1980, 2027))
    base_temp = 14.0
    temp_trend = [round(base_temp + (y - 1980) * 0.02 + rng.uniform(-0.3, 0.3), 2) for y in years]

    base_sea = 0.0
    sea_trend = [round(base_sea + (y - 1980) * 3.6 + rng.uniform(-2, 2), 1) for y in years]

    co2 = [round(336 + (y - 1980) * 2.1 + rng.uniform(-0.5, 0.5), 1) for y in years]

    disaster_counts = [int(80 + (y - 1980) * 3.2 + rng.uniform(-10, 10)) for y in years]

    return {
        "years": years,
        "global_temp_anomaly_c": temp_trend,
        "sea_level_rise_mm": sea_trend,
        "co2_ppm": co2,
        "climate_disaster_events": disaster_counts,
    }
