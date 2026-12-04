import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import type { TrendsResponse } from "../types";

interface TrendsChartProps {
  trends: TrendsResponse | null;
  metric: "global_temp_anomaly_c" | "sea_level_rise_mm" | "co2_ppm" | "climate_disaster_events";
}

const METRIC_META = {
  global_temp_anomaly_c: { label: "Global Mean Temp (°C)", color: "#f97316" },
  sea_level_rise_mm: { label: "Sea Level Rise (mm)", color: "#38bdf8" },
  co2_ppm: { label: "Atmospheric CO₂ (ppm)", color: "#a855f7" },
  climate_disaster_events: { label: "Climate Disaster Events / yr", color: "#ef4444" },
};

export function TrendsChart({ trends, metric }: TrendsChartProps) {
  if (!trends) {
    return (
      <div className="h-64 flex items-center justify-center text-slate-500 text-sm">
        Loading climate trends...
      </div>
    );
  }

  const data = trends.years.map((year, idx) => ({
    year,
    value: trends[metric][idx],
  }));

  const meta = METRIC_META[metric];

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="year" stroke="#64748b" fontSize={11} />
          <YAxis stroke="#64748b" fontSize={11} domain={["auto", "auto"]} />
          <Tooltip
            contentStyle={{
              backgroundColor: "#0f172a",
              borderColor: "#334155",
              borderRadius: "8px",
              fontSize: "12px",
            }}
          />
          <Line
            type="monotone"
            dataKey="value"
            name={meta.label}
            stroke={meta.color}
            strokeWidth={2.2}
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
