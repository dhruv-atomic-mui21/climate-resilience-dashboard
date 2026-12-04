export interface RiskScores {
  flood_risk: number;
  heat_risk: number;
  fire_risk: number;
  drought_risk: number;
  composite_risk: number;
  risk_level?: string;
  top_hazard?: string;
}

export interface PredictResponse {
  location_name: string | null;
  lat: number;
  lon: number;
  scores: RiskScores;
  adaptation_tips: string[];
}

export interface RegionSummary {
  id: string;
  name: string;
  lat: number;
  lon: number;
}

export interface RegionDetail {
  region_id: string;
  name: string;
  lat: number;
  lon: number;
  scores: RiskScores;
  risk_level: string;
  top_hazard: string;
}

export interface AlertItem {
  id: string;
  type: string;
  region: string;
  severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  message: string;
  issued: string;
}

export interface TrendsResponse {
  years: number[];
  global_temp_anomaly_c: number[];
  sea_level_rise_mm: number[];
  co2_ppm: number[];
  climate_disaster_events: number[];
}

export interface LocationInput {
  location_name?: string;
  lat: number;
  lon: number;
  elevation_m: number;
  slope_deg: number;
  coast_dist_km: number;
  temp_c: number;
  precip_mm: number;
  drought_index: number;
  fire_weather_idx: number;
  population_density: number;
  infra_score: number;
  gdp_per_capita: number;
}
