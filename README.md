# Climate Resilience Dashboard

Multi-hazard climate risk intelligence platform pairing a FastAPI `MultiOutputRegressor(GradientBoostingRegressor)` inference API with an interactive React, Leaflet, and Recharts geospatial dashboard.

## Architecture

```text
React 18 + Vite + Leaflet + Recharts (frontend/)
        │  REST / JSON (/api/v1/*, /healthz)
        ▼
FastAPI Inference Server (backend/main.py, api/index.py)
 ├── Multi-Output ML Model (models/risk_model.joblib + scaler.joblib)
 │    └── 5 Targets: flood_risk, heat_risk, fire_risk, drought_risk, composite_risk
 ├── Synthetic Geo-Climatic Generator (data/generate_data.py → 20,000 samples)
 ├── Regional Snapshots (8 global climate hotspots)
 └── Early-Warning Alert Feed & 1980–2026 Historical Trends
```

## Core Specifications
- **Dataset (`data/generate_data.py`)**: Generates 20,000 geo-climatic and socioeconomic samples (`data/climate_risk.parquet`) across 12 physical/socioeconomic features (`lat`, `lon`, `elevation_m`, `slope_deg`, `coast_dist_km`, `temp_c`, `precip_mm`, `drought_index`, `fire_weather_idx`, `population_density`, `infra_score`, `gdp_per_capita`).
- **ML Pipeline (`backend/train_model.py`)**: Trains a `StandardScaler` + `MultiOutputRegressor(GradientBoostingRegressor)` predicting continuous `[0, 1]` scores for flood, heatwave, wildfire, drought, and composite risk (`models/features.json` metadata).
- **Risk Stratification & Adaptation**: Classifies composite risk into `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL` and maps the dominant hazard to prioritized adaptation interventions.
- **Interactive Spatial UI (`frontend/src/components/`)**: Dark CartoDB Leaflet risk map (`RiskMap.tsx`), real-time climate slider simulator (`RiskPredictor.tsx`), severity-filtered alert feed, and 1980–2026 trend charts (`TrendsChart.tsx`).

## Screenshots

| Geospatial Risk Map & Live Predictor | Early-Warning Alerts & Climate Trends |
|---|---|
| ![Map and Predictor](media/dashboard_map_predictor.png) | ![Alerts and Trends](media/dashboard_alerts_trends.png) |

## API Contract (`backend/main.py`)

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/healthz` | Liveness probe |
| `POST` | `/api/v1/predict` | Single-location multi-hazard risk prediction + adaptation tips |
| `POST` | `/api/v1/predict/batch` | Batch multi-location prediction |
| `GET` | `/api/v1/regions` | List 8 monitored regional climate hotspots |
| `GET` | `/api/v1/region/{region_id}` | Pre-computed regional hazard breakdown |
| `GET` | `/api/v1/alerts` | Early-warning alerts (optional `?severity=` filter) |
| `GET` | `/api/v1/trends` | 1980–2026 temperature, sea-level, CO2, and disaster time series |

## Tech Stack
- **Backend & ML**: Python, FastAPI `0.111.0`, Uvicorn `0.29.0`, Pydantic `2.7.1`, `scikit-learn 1.4.2`, NumPy `1.26.4`, Pandas `2.2.2`, Joblib `1.4.2`
- **Frontend**: React `18.3.1`, TypeScript `5.4.5`, Vite `5.3.1`, Tailwind CSS `3.4.4`, `leaflet 1.9.4`, `react-leaflet 4.2.1`, `recharts 2.12.7`, `axios 1.7.2`
- **Deployment**: `vercel.json` (Python serverless entrypoint `api/index.py` + Vite static output)

## Quick Start

```bash
git clone https://github.com/dhruv-atomic-mui21/climate-resilience-dashboard.git
cd climate-resilience-dashboard
```

### 1. Backend
```bash
python -m pip install -r backend/requirements.txt
python data/generate_data.py      # optional: regenerate 20k-sample parquet
python backend/train_model.py     # optional: retrain models/risk_model.joblib
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`. Vite proxies `/api/*` and `/healthz` to `http://127.0.0.1:8000`.

## Artifacts
- Presentation Deck: [Climate_Resilience_Dashboard_Build2036.pptx](docs/Climate_Resilience_Dashboard_Build2036.pptx)
- Submission Sheet: [SUBMISSION.md](SUBMISSION.md)
