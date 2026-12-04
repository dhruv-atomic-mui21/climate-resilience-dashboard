import { MapContainer, TileLayer, CircleMarker, Popup, useMapEvents } from "react-leaflet";
import type { RegionDetail } from "../types";

interface RiskMapProps {
  regions: RegionDetail[];
  selectedRegionId: string | null;
  customPoint: { lat: number; lon: number; composite?: number } | null;
  onSelectRegion: (id: string) => void;
  onMapClick: (lat: number, lon: number) => void;
}

function riskColor(score: number): string {
  if (score >= 0.75) return "#ef4444";
  if (score >= 0.5) return "#f97316";
  if (score >= 0.25) return "#eab308";
  return "#22c55e";
}

function ClickHandler({ onMapClick }: { onMapClick: (lat: number, lon: number) => void }) {
  useMapEvents({
    click(e) {
      onMapClick(Number(e.latlng.lat.toFixed(2)), Number(e.latlng.lng.toFixed(2)));
    },
  });
  return null;
}

export function RiskMap({
  regions,
  selectedRegionId,
  customPoint,
  onSelectRegion,
  onMapClick,
}: RiskMapProps) {
  return (
    <div className="h-[360px] w-full overflow-hidden rounded-xl border border-slate-800">
      <MapContainer center={[18, 15]} zoom={2} minZoom={2} className="h-full w-full">
        <TileLayer
          attribution="&copy; OpenStreetMap contributors"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <ClickHandler onMapClick={onMapClick} />

        {regions.map((r) => {
          const c = r.scores.composite_risk;
          const isSelected = r.region_id === selectedRegionId;
          return (
            <CircleMarker
              key={r.region_id}
              center={[r.lat, r.lon]}
              radius={isSelected ? 14 : 10}
              pathOptions={{
                color: isSelected ? "#38bdf8" : riskColor(c),
                fillColor: riskColor(c),
                fillOpacity: 0.7,
                weight: isSelected ? 3 : 2,
              }}
              eventHandlers={{
                click: () => onSelectRegion(r.region_id),
              }}
            >
              <Popup>
                <div className="text-slate-900 text-xs space-y-1">
                  <div className="font-bold text-sm">{r.name}</div>
                  <div>
                    Composite: <strong>{(c * 100).toFixed(0)}%</strong> ({r.risk_level})
                  </div>
                  <div>Top Hazard: {r.top_hazard}</div>
                </div>
              </Popup>
            </CircleMarker>
          );
        })}

        {customPoint && (
          <CircleMarker
            center={[customPoint.lat, customPoint.lon]}
            radius={9}
            pathOptions={{
              color: "#38bdf8",
              fillColor: customPoint.composite !== undefined ? riskColor(customPoint.composite) : "#38bdf8",
              fillOpacity: 0.85,
              weight: 2,
            }}
          >
            <Popup>
              <div className="text-slate-900 text-xs">
                <div className="font-bold">Custom Pin</div>
                <div>
                  {customPoint.lat}, {customPoint.lon}
                </div>
              </div>
            </Popup>
          </CircleMarker>
        )}
      </MapContainer>
    </div>
  );
}
