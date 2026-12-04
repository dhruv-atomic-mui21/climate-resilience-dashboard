"""
Synthetic climate risk dataset generator.
Produces 20,000 labelled samples covering 4 hazard types.
Run once: python data/generate_data.py
"""

import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(42)
N = 20_000

def generate():
    # --- Geographic features ---
    lat      = RNG.uniform(-60, 70, N)
    lon      = RNG.uniform(-180, 180, N)
    elevation= RNG.exponential(300, N).clip(0, 4000)       # metres
    slope    = RNG.exponential(5, N).clip(0, 60)           # degrees
    coast_km = RNG.exponential(200, N).clip(0, 2000)       # dist to coast

    # --- Climate features ---
    temp_c        = RNG.normal(18, 12, N)                  # mean annual °C
    precip_mm     = RNG.exponential(600, N).clip(0, 4000)  # annual precip
    drought_index = RNG.uniform(0, 10, N)                  # Palmer-like (0=wet, 10=arid)
    fire_weather  = RNG.uniform(0, 100, N)                 # FWI-like index
    flood_risk_raw= (precip_mm / 1000) * (1 - elevation/4001) + RNG.normal(0, 0.1, N)

    # --- Socioeconomic features ---
    population_density = RNG.exponential(500, N).clip(0, 50_000)
    infra_score        = RNG.uniform(0, 100, N)            # infrastructure quality
    gdp_per_capita     = RNG.exponential(15_000, N).clip(500, 150_000)

    # --- Hazard risk labels (continuous 0-1 per hazard) ---
    # Flood
    flood  = (flood_risk_raw.clip(0, 2) / 2 * 0.7
              + (1 - coast_km / 2000) * 0.3
              + RNG.normal(0, 0.05, N)).clip(0, 1)

    # Heatwave
    heat   = ((temp_c - temp_c.min()) / (temp_c.max() - temp_c.min()) * 0.6
              + drought_index / 10 * 0.3
              + (1 - elevation / 4001) * 0.1
              + RNG.normal(0, 0.05, N)).clip(0, 1)

    # Wildfire
    fire   = (fire_weather / 100 * 0.5
              + drought_index / 10 * 0.3
              + slope / 60 * 0.2
              + RNG.normal(0, 0.05, N)).clip(0, 1)

    # Drought
    drought= (drought_index / 10 * 0.6
              + (1 - precip_mm / 4000) * 0.3
              + temp_c.clip(0) / 50 * 0.1
              + RNG.normal(0, 0.05, N)).clip(0, 1)

    # Composite risk
    composite = (0.3*flood + 0.3*heat + 0.2*fire + 0.2*drought).clip(0, 1)

    df = pd.DataFrame({
        "lat": lat, "lon": lon, "elevation_m": elevation,
        "slope_deg": slope, "coast_dist_km": coast_km,
        "temp_c": temp_c, "precip_mm": precip_mm,
        "drought_index": drought_index, "fire_weather_idx": fire_weather,
        "population_density": population_density,
        "infra_score": infra_score, "gdp_per_capita": gdp_per_capita,
        # labels
        "flood_risk": flood, "heat_risk": heat,
        "fire_risk": fire, "drought_risk": drought,
        "composite_risk": composite,
    })

    out = Path(__file__).parent / "climate_risk.parquet"
    df.to_parquet(out, index=False)
    print(f"Saved {len(df)} rows → {out}")

if __name__ == "__main__":
    generate()
