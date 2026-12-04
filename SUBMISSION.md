# Submission Details

## Challenges Addressed
- **Fragmented Climate Data**: Municipalities and planners lack a unified interface that scores compound climate hazards (flood, heatwave, wildfire, drought) simultaneously.
- **Slow Risk Assessment**: Traditional physical hazard simulations take hours; our ML surrogate delivers sub-10ms multi-hazard scoring for any lat/lon and climate profile.
- **Actionable Adaptation Gap**: Raw risk scores rarely translate into concrete interventions; the system maps top predicted hazards directly to prioritized adaptation actions.

## Prototype Brief (≤ 1024 chars)
The Climate Resilience Dashboard is a full-stack multi-hazard risk intelligence prototype built for rapid climate adaptation planning. Using a 20,000-sample geo-climatic and socioeconomic dataset, a multi-output Gradient Boosting ML model predicts continuous risk scores (0–1) across four hazards—flood, heatwave, wildfire, and drought—plus a composite resilience index (R² 0.84–0.93). Users interact with a global Leaflet risk map, click any coordinate or regional hotspot, adjust real-time climate sliders (temperature, precipitation, drought index, fire weather, elevation, coastal distance), and receive instant ML risk breakdowns, severity classifications (LOW to CRITICAL), and prioritized adaptation recommendations. The dashboard also integrates an early-warning alert feed with severity filtering and 1980–2026 historical climate trend charts (temperature anomaly, sea-level rise, CO₂, and disaster frequency).

## Tech Stack (≤ 1024 chars)
- **Backend & ML**: Python, FastAPI, Uvicorn, Pydantic v2, scikit-learn (MultiOutputRegressor + GradientBoostingRegressor), StandardScaler, NumPy, Pandas, Joblib, Parquet.
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Leaflet & React-Leaflet (dark CartoDB basemaps), Recharts (time-series trends), Axios, Lucide React icons.
- **Architecture**: RESTful JSON API (`/api/v1/predict`, `/api/v1/predict/batch`, `/api/v1/regions`, `/api/v1/region/{id}`, `/api/v1/alerts`, `/api/v1/trends`, `/healthz`) with Vite dev proxy and CORS middleware.

## Links & Artifacts
- **PPT**: `docs/Climate_Resilience_Dashboard_Build2036.pptx`
- **GitHub Link**: `https://github.com/dhruv-atomic-mui21/climate-resilience-dashboard`
