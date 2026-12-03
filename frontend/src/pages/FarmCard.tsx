import { useEffect, useState } from "react";
import {
  getFrostRisk, deleteFarm, updateFarm, getAdvice, getLiveCheck,
  type Farm, type FrostRisk,
} from "../api/farms";
import FarmExtras from "./FarmEdit";

const RISK_STYLE: Record<FrostRisk["risk"], { bg: string; color: string; border: string }> = {
  safe: { bg: "#eef8f1", color: "#1e7d42", border: "#cdead6" },
  watch: { bg: "#fdf5e6", color: "#a3691a", border: "#f3e0b8" },
  "frost likely": { bg: "#fceceb", color: "#b83224", border: "#f4c7c2" },
};

function compassDirection(deg: number | null): string {
  if (deg === null) return "–";
  const dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
  return dirs[Math.round(deg / 45) % 8];
}

interface Props {
  farm: Farm;
  onRiskLoaded?: (farmId: number, risk: FrostRisk | null) => void;
  onDeleted?: (farmId: number) => void;
  onUpdated: (farm: Farm) => void;
}

export default function FarmCard({ farm, onRiskLoaded, onDeleted, onUpdated }: Props) {
  const [risk, setRisk] = useState<FrostRisk | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);

  async function checkRisk() {
    setLoading(true);
    setError(null);
    try {
      const result = await getFrostRisk(farm.id);
      setRisk(result);
      onRiskLoaded?.(farm.id, result);
    } catch {
      setError("Could not get a forecast right now.");
      onRiskLoaded?.(farm.id, null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    checkRisk();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [farm.id, farm.frost_threshold_c, farm.heat_threshold_c]);

  async function handleDelete() {
    setDeleting(true);
    try {
      await deleteFarm(farm.id);
      onDeleted?.(farm.id);
    } catch {
      setError("Could not remove this farm. Try again.");
      setDeleting(false);
      setConfirmingDelete(false);
    }
  }

  const style = risk ? RISK_STYLE[risk.risk] : null;

  return (
    <div className="farm-card" style={style ? { borderTopColor: style.border } : undefined}>
      <div className="farm-card-top">
        <div>
          <span className="farm-name">{farm.name}</span>
          {risk && (
            <span
              className="risk-badge"
              style={{ background: style!.bg, color: style!.color }}
            >
              {risk.risk}
            </span>
          )}
          {risk && risk.heat_risk !== "safe" && (
            <span className="risk-badge heat-badge">
              {risk.heat_risk === "watch" ? "heat watch" : risk.heat_risk}
            </span>
          )}
          {loading && <span className="risk-badge risk-badge-loading">checking...</span>}
        </div>

        {confirmingDelete ? (
          <div className="confirm-delete">
            <span>Remove farm?</span>
            <button className="btn-text" onClick={handleDelete} disabled={deleting}>
              {deleting ? "..." : "Yes"}
            </button>
            <button className="btn-text" onClick={() => setConfirmingDelete(false)}>No</button>
          </div>
        ) : (
          <button className="icon-btn" title="Remove farm" onClick={() => setConfirmingDelete(true)}>
            <svg viewBox="0 0 20 20" width="16" height="16">
              <path
                d="M4 6h12M8 6V4.5A1.5 1.5 0 0 1 9.5 3h1A1.5 1.5 0 0 1 12 4.5V6M6 6l.6 10.2A1.5 1.5 0 0 0 8.1 17.6h3.8a1.5 1.5 0 0 0 1.5-1.4L14 6"
                stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round" strokeLinejoin="round"
              />
            </svg>
          </button>
        )}
      </div>

      <div className="farm-stats">
        <div className="farm-stat">
          <span className="farm-stat-label">Elevation</span>
          <span className="farm-stat-value">{farm.elevation_m?.toFixed(0)}m</span>
        </div>
        <div className="farm-stat">
          <span className="farm-stat-label">Slope</span>
          <span className="farm-stat-value">{farm.slope_deg?.toFixed(1)}°</span>
        </div>
        <div className="farm-stat">
          <span className="farm-stat-label">Facing</span>
          <span className="farm-stat-value">{compassDirection(farm.aspect_deg)}</span>
        </div>
        <div className="farm-stat">
          <span className="farm-stat-label">Land cover</span>
          <span className="farm-stat-value">{farm.nlcd_class}</span>
        </div>
      </div>

      {error && <p className="error">{error}</p>}

      {risk && (
        <div className="risk-breakdown">
          <div className="risk-breakdown-row">
            <span>Regional forecast low</span>
            <strong>{risk.regional_forecast_low_c}°C</strong>
          </div>
          <div className="risk-breakdown-row">
            <span>Terrain adjustment</span>
            <strong>{risk.predicted_delta_c > 0 ? "+" : ""}{risk.predicted_delta_c}°C</strong>
          </div>
          <div className="risk-breakdown-row risk-breakdown-total">
            <span>Estimated on-site low</span>
            <strong>{risk.adjusted_low_c}°C</strong>
          </div>
          <div className="risk-breakdown-row">
            <span>Forecast high ({risk.night})</span>
            <strong>{risk.forecast_high_c}°C</strong>
          </div>
        </div>
      )}

      <button className="btn btn-outline btn-small farm-refresh" onClick={checkRisk} disabled={loading}>
        {loading ? "Checking..." : "Refresh forecast"}
      </button>

      <FarmExtras
        farm={farm}
        onSave={async (changes) => onUpdated(await updateFarm(farm.id, changes))}
        loadAdvice={() => getAdvice(farm.id)}
        loadLive={() => getLiveCheck(farm.id)}
      />
    </div>
  );
}
