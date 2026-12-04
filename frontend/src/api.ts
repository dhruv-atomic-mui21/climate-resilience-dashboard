import axios from "axios";
import type {
  AlertItem,
  LocationInput,
  PredictResponse,
  RegionDetail,
  RegionSummary,
  TrendsResponse,
} from "./types";

const api = axios.create({
  baseURL: "/api/v1",
  timeout: 10000,
});

export async function fetchRegions(): Promise<RegionSummary[]> {
  const { data } = await api.get<{ regions: RegionSummary[] }>("/regions");
  return data.regions;
}

export async function fetchRegionDetail(id: string): Promise<RegionDetail> {
  const { data } = await api.get<RegionDetail>(`/region/${id}`);
  return data;
}

export async function fetchAlerts(severity?: string): Promise<AlertItem[]> {
  const { data } = await api.get<{ alerts: AlertItem[] }>("/alerts", {
    params: severity && severity !== "ALL" ? { severity } : undefined,
  });
  return data.alerts;
}

export async function fetchTrends(): Promise<TrendsResponse> {
  const { data } = await api.get<TrendsResponse>("/trends");
  return data;
}

export async function predictRisk(payload: LocationInput): Promise<PredictResponse> {
  const { data } = await api.post<PredictResponse>("/predict", payload);
  return data;
}
