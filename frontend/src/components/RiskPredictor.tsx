import { useState, useEffect } from "react";
import { ShieldAlert, Sparkles, Droplets, Flame, ThermometerSun, CloudRain } from "lucide-react";
import { predictRisk } from "../api";
import type { LocationInput, PredictResponse } from "../types";

interface RiskPredictorProps {
  coords: { lat: number; lon: number };
  onPrediction: (res: PredictResponse) => void;
}

const DEFAULT_INPUT: LocationInput = {
  location_name: "Custom Location",
  lat: 23.5,
  lon: 80.0,
  elevation_m: 120,
  slope_deg: 4,
  coast_dist_km: 150,
  temp_c: 29,
  precip_mm: 1400,
  drought_index: 4.5,
  fire_weather_idx: 45,
  population_density: 1200,
  infra_score: 55,
  gdp_per_capita: 8500,
};

function badgeClass(level?: string) {
  switch (level) {
    case "CRITICAL":
      return "bg-red-500/20 text-red-400 border-red-500/40";
    case "HIGH":
      return "bg-orange-500/20 text-orange-400 border-orange-500/40";
    case "MEDIUM":
      return "bg-yellow-500/20 text-yellow-400 border-yellow-500/40";
    default:
      return "bg-emerald-500/20 text-emerald-400 border-emerald-500/40";
  }
}

export function RiskPredictor({ coords, onPrediction }: RiskPredictorProps) {
  const [form, setForm] = useState<LocationInput>(DEFAULT_INPUT);
  const [result, setResult] = useState<PredictResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setForm((prev) => ({ ...prev, lat: coords.lat, lon: coords.lon }));
  }, [coords.lat, coords.lon]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await predictRisk(form);
      setResult(res);
      onPrediction(res);
    } catch {
      setError("Failed to run prediction. Ensure FastAPI backend is running on port 8000.");
    } finally {
      setLoading(false);
    }
  }

  const sliders: Array<{
    key: keyof LocationInput;
    label: string;
    min: number;
    max: number;
    step: number;
    unit: string;
  }> = [
    { key: "temp_c", label: "Mean Temp", min: -20, max: 50, step: 0.5, unit: "°C" },
    { key: "precip_mm", label: "Annual Precip", min: 0, max: 4000, step: 50, unit: "mm" },
    { key: "drought_index", label: "Drought Index", min: 0, max: 10, step: 0.2, unit: "" },
    { key: "fire_weather_idx", label: "Fire Weather Idx", min: 0, max: 100, step: 1, unit: "" },
    { key: "elevation_m", label: "Elevation", min: 0, max: 4000, step: 25, unit: "m" },
    { key: "coast_dist_km", label: "Coast Distance", min: 0, max: 2000, step: 20, unit: "km" },
  ];

  const hazardBars = result
    ? [
        { name: "Flood", val: result.scores.flood_risk, icon: CloudRain, color: "bg-sky-500" },
        { name: "Heatwave", val: result.scores.heat_risk, icon: ThermometerSun, color: "bg-orange-500" },
        { name: "Wildfire", val: result.scores.fire_risk, icon: Flame, color: "bg-red-500" },
        { name: "Drought", val: result.scores.drought_risk, icon: Droplets, color: "bg-amber-400" },
      ]
    : [];

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-sky-400" />
          ML Multi-Hazard Risk Predictor
        </h2>
        <span className="text-xs text-slate-400">
          Pin: {form.lat.toFixed(2)}, {form.lon.toFixed(2)}
        </span>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="grid grid-cols-2 gap-3">
          {sliders.map((s) => (
            <label key={s.key} className="block text-xs">
              <div className="flex justify-between text-slate-400 mb-1">
                <span>{s.label}</span>
                <span className="text-slate-200 font-mono">
                  {form[s.key]} {s.unit}
                </span>
              </div>
              <input
                type="range"
                min={s.min}
                max={s.max}
                step={s.step}
                value={Number(form[s.key])}
                onChange={(e) => setForm({ ...form, [s.key]: Number(e.target.value) })}
                className="w-full accent-sky-400 cursor-pointer"
              />
            </label>
          ))}
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-lg bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-slate-950 font-semibold py-2 text-sm transition"
        >
          {loading ? "Scoring..." : "Run ML Risk Assessment"}
        </button>
      </form>

      {error && <p className="text-xs text-red-400">{error}</p>}

      {result && (
        <div className="pt-2 border-t border-slate-800 space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-xs text-slate-400">Composite Risk Score</div>
              <div className="text-2xl font-bold text-white">
                {(result.scores.composite_risk * 100).toFixed(1)}%
              </div>
            </div>
            <span
              className={`px-3 py-1 rounded-full text-xs font-semibold border ${badgeClass(
                result.scores.risk_level
              )}`}
            >
              {result.scores.risk_level} · Top: {result.scores.top_hazard}
            </span>
          </div>

          <div className="space-y-2">
            {hazardBars.map((h) => {
              const Icon = h.icon;
              return (
                <div key={h.name} className="space-y-1">
                  <div className="flex justify-between text-xs text-slate-300">
                    <span className="flex items-center gap-1.5">
                      <Icon className="w-3.5 h-3.5 text-slate-400" />
                      {h.name}
                    </span>
                    <span className="font-mono">{(h.val * 100).toFixed(0)}%</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-slate-800 overflow-hidden">
                    <div
                      className={`h-full ${h.color} transition-all`}
                      style={{ width: `${Math.round(h.val * 100)}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          <div className="rounded-lg bg-slate-950/70 border border-slate-800 p-3 space-y-1.5">
            <div className="text-xs font-semibold text-emerald-400 flex items-center gap-1.5">
              <ShieldAlert className="w-3.5 h-3.5" />
              Recommended Adaptation Actions
            </div>
            <ul className="text-xs text-slate-300 space-y-1 list-disc list-inside">
              {result.adaptation_tips.map((tip, i) => (
                <li key={i}>{tip}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
