import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Globe2,
  TrendingUp,
} from "lucide-react";
import {
  fetchAlerts,
  fetchRegionDetail,
  fetchRegions,
  fetchTrends,
} from "./api";
import { RiskMap } from "./components/RiskMap";
import { RiskPredictor } from "./components/RiskPredictor";
import { TrendsChart } from "./components/TrendsChart";
import type {
  AlertItem,
  PredictResponse,
  RegionDetail,
  TrendsResponse,
} from "./types";

const SEVERITY_BADGE: Record<string, string> = {
  CRITICAL: "bg-red-500/20 text-red-400 border-red-500/40",
  HIGH: "bg-orange-500/20 text-orange-400 border-orange-500/40",
  MEDIUM: "bg-yellow-500/20 text-yellow-400 border-yellow-500/40",
  LOW: "bg-emerald-500/20 text-emerald-400 border-emerald-500/40",
};

export default function App() {
  const [regions, setRegions] = useState<RegionDetail[]>([]);
  const [selectedRegionId, setSelectedRegionId] = useState<string | null>(null);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [severityFilter, setSeverityFilter] = useState<string>("ALL");
  const [trends, setTrends] = useState<TrendsResponse | null>(null);
  const [metric, setMetric] = useState<
    "global_temp_anomaly_c" | "sea_level_rise_mm" | "co2_ppm" | "climate_disaster_events"
  >("global_temp_anomaly_c");
  const [pin, setPin] = useState<{ lat: number; lon: number; composite?: number }>({
    lat: 23.5,
    lon: 80.0,
  });
  const [backendOk, setBackendOk] = useState<boolean>(true);

  useEffect(() => {
    async function loadInitial() {
      try {
        const [regList, trendData] = await Promise.all([
          fetchRegions(),
          fetchTrends(),
        ]);
        const details = await Promise.all(
          regList.map((r) => fetchRegionDetail(r.id))
        );
        setRegions(details);
        if (details.length > 0) setSelectedRegionId(details[0].region_id);
        setTrends(trendData);
        setBackendOk(true);
      } catch {
        setBackendOk(false);
      }
    }
    loadInitial();
  }, []);

  useEffect(() => {
    fetchAlerts(severityFilter)
      .then(setAlerts)
      .catch(() => setAlerts([]));
  }, [severityFilter]);

  const selectedRegion = regions.find((r) => r.region_id === selectedRegionId) ?? null;

  function handleSelectRegion(id: string) {
    setSelectedRegionId(id);
    const found = regions.find((r) => r.region_id === id);
    if (found) {
      setPin({ lat: found.lat, lon: found.lon, composite: found.scores.composite_risk });
    }
  }

  function handlePrediction(res: PredictResponse) {
    setPin({ lat: res.lat, lon: res.lon, composite: res.scores.composite_risk });
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-950/90 backdrop-blur sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-sky-500/15 border border-sky-500/30">
              <Globe2 className="w-5 h-5 text-sky-400" />
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight">
                Climate Resilience Dashboard
              </h1>
              <p className="text-xs text-slate-400">
                Multi-Hazard Risk Intelligence · Early Warning · Adaptation Planning
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 text-xs">
            <span
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border ${
                backendOk
                  ? "bg-emerald-500/15 text-emerald-400 border-emerald-500/30"
                  : "bg-red-500/15 text-red-400 border-red-500/30"
              }`}
            >
              <Activity className="w-3.5 h-3.5" />
              {backendOk ? "ML API Online" : "API Offline (port 8000)"}
            </span>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        {/* Top Grid: Map + ML Predictor */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <section className="lg:col-span-7 rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300">
                Global Multi-Hazard Risk Map
              </h2>
              <span className="text-xs text-slate-400">
                Click any region marker or click anywhere on map to set predictor pin
              </span>
            </div>

            <RiskMap
              regions={regions}
              selectedRegionId={selectedRegionId}
              customPoint={pin}
              onSelectRegion={handleSelectRegion}
              onMapClick={(lat, lon) => setPin({ lat, lon })}
            />

            {selectedRegion && (
              <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 pt-1">
                <div className="rounded-lg bg-slate-950/70 border border-slate-800 p-2.5">
                  <div className="text-[11px] text-slate-400">Region</div>
                  <div className="text-xs font-semibold truncate">{selectedRegion.name}</div>
                </div>
                <div className="rounded-lg bg-slate-950/70 border border-slate-800 p-2.5">
                  <div className="text-[11px] text-slate-400">Flood</div>
                  <div className="text-sm font-bold text-sky-400">
                    {(selectedRegion.scores.flood_risk * 100).toFixed(0)}%
                  </div>
                </div>
                <div className="rounded-lg bg-slate-950/70 border border-slate-800 p-2.5">
                  <div className="text-[11px] text-slate-400">Heat</div>
                  <div className="text-sm font-bold text-orange-400">
                    {(selectedRegion.scores.heat_risk * 100).toFixed(0)}%
                  </div>
                </div>
                <div className="rounded-lg bg-slate-950/70 border border-slate-800 p-2.5">
                  <div className="text-[11px] text-slate-400">Wildfire</div>
                  <div className="text-sm font-bold text-red-400">
                    {(selectedRegion.scores.fire_risk * 100).toFixed(0)}%
                  </div>
                </div>
                <div className="rounded-lg bg-slate-950/70 border border-slate-800 p-2.5">
                  <div className="text-[11px] text-slate-400">Drought</div>
                  <div className="text-sm font-bold text-amber-400">
                    {(selectedRegion.scores.drought_risk * 100).toFixed(0)}%
                  </div>
                </div>
              </div>
            )}
          </section>

          <section className="lg:col-span-5">
            <RiskPredictor coords={pin} onPrediction={handlePrediction} />
          </section>
        </div>

        {/* Bottom Grid: Alerts + Trends */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <section className="lg:col-span-5 rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-orange-400" />
                Early-Warning Alerts ({alerts.length})
              </h2>
              <select
                value={severityFilter}
                onChange={(e) => setSeverityFilter(e.target.value)}
                className="bg-slate-950 border border-slate-700 rounded-md px-2 py-1 text-xs text-slate-200"
              >
                <option value="ALL">All Severities</option>
                <option value="CRITICAL">Critical</option>
                <option value="HIGH">High</option>
                <option value="MEDIUM">Medium</option>
              </select>
            </div>

            <div className="space-y-2.5 max-h-64 overflow-y-auto pr-1">
              {alerts.map((a) => (
                <div
                  key={a.id}
                  className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-1"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-200">
                      {a.type} · {a.region}
                    </span>
                    <span
                      className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                        SEVERITY_BADGE[a.severity] ?? SEVERITY_BADGE.LOW
                      }`}
                    >
                      {a.severity}
                    </span>
                  </div>
                  <p className="text-xs text-slate-400">{a.message}</p>
                </div>
              ))}
              {alerts.length === 0 && (
                <p className="text-xs text-slate-500">No alerts match this filter.</p>
              )}
            </div>
          </section>

          <section className="lg:col-span-7 rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-3">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-sky-400" />
                Historical Climate Indicators (1980–2026)
              </h2>
              <div className="flex gap-1.5 flex-wrap">
                {(
                  [
                    ["global_temp_anomaly_c", "Temp °C"],
                    ["sea_level_rise_mm", "Sea Level"],
                    ["co2_ppm", "CO₂ ppm"],
                    ["climate_disaster_events", "Disasters"],
                  ] as const
                ).map(([k, label]) => (
                  <button
                    key={k}
                    onClick={() => setMetric(k)}
                    className={`px-2.5 py-1 rounded-md text-xs border transition ${
                      metric === k
                        ? "bg-sky-500/20 border-sky-400 text-sky-300"
                        : "bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>
            <TrendsChart trends={trends} metric={metric} />
          </section>
        </div>
      </main>
    </div>
  );
}
