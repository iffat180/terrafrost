import type { ReactElement } from "react";
import type { Farm } from "../api/farms";
import type { FrostRisk } from "../api/farms";

interface Props {
  farms: Farm[] | null;
  risks: Record<number, FrostRisk | null>;
}

export default function StatusBanner({ farms, risks }: Props) {
  if (farms === null) {
    return (
      <div className="status-banner status-banner-neutral">
        <div className="status-icon">
          <svg viewBox="0 0 24 24" width="26" height="26"><circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.6" fill="none" strokeDasharray="4 3" /></svg>
        </div>
        <div>
          <h2>Loading your farms...</h2>
          <p>Checking tonight's conditions.</p>
        </div>
      </div>
    );
  }

  if (farms.length === 0) {
    return (
      <div className="status-banner status-banner-neutral">
        <div className="status-icon">
          <svg viewBox="0 0 24 24" width="26" height="26"><path d="M12 3v18M3 12h18" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" /></svg>
        </div>
        <div>
          <h2>No farms registered yet</h2>
          <p>Register your first farm below to get a terrain-adjusted frost forecast.</p>
        </div>
      </div>
    );
  }

  const loaded = farms.map((f) => risks[f.id]).filter((r): r is FrostRisk => !!r);
  const stillChecking = loaded.length < farms.length;

  const frostFarms = farms.filter((f) => risks[f.id]?.risk === "frost likely");
  const watchFarms = farms.filter((f) => risks[f.id]?.risk === "watch");

  let tone: "danger" | "warn" | "safe" | "neutral" = "neutral";
  let title = "Checking tonight's conditions...";
  let subtitle = `${loaded.length} of ${farms.length} farms checked so far.`;

  if (!stillChecking) {
    if (frostFarms.length > 0) {
      tone = "danger";
      title = `Frost likely tonight on ${frostFarms.length} farm${frostFarms.length > 1 ? "s" : ""}`;
      subtitle = frostFarms.map((f) => f.name).join(", ");
    } else if (watchFarms.length > 0) {
      tone = "warn";
      title = `${watchFarms.length} farm${watchFarms.length > 1 ? "s" : ""} worth watching tonight`;
      subtitle = watchFarms.map((f) => f.name).join(", ");
    } else {
      tone = "safe";
      title = "All clear tonight";
      subtitle = `No frost risk detected across ${farms.length} farm${farms.length > 1 ? "s" : ""}.`;
      const hot = farms.filter((f) => risks[f.id]?.heat_risk === "heat stress likely");
      if (hot.length > 0) {
        tone = "warn";
        title = `Heat stress likely on ${hot.length} farm${hot.length > 1 ? "s" : ""}`;
        subtitle = hot.map((f) => f.name).join(", ");
      }
    }
  }

  const icons: Record<string, ReactElement> = {
    danger: (
      <svg viewBox="0 0 24 24" width="26" height="26">
        <path d="M12 3l9 16H3l9-16z" stroke="currentColor" strokeWidth="1.6" fill="none" strokeLinejoin="round" />
        <path d="M12 10v4M12 17v.01" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      </svg>
    ),
    warn: (
      <svg viewBox="0 0 24 24" width="26" height="26">
        <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.6" fill="none" />
        <path d="M12 8v5M12 15.5v.01" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      </svg>
    ),
    safe: (
      <svg viewBox="0 0 24 24" width="26" height="26">
        <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.6" fill="none" />
        <path d="M8 12.5l2.5 2.5L16 9.5" stroke="currentColor" strokeWidth="1.6" fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
    neutral: (
      <svg viewBox="0 0 24 24" width="26" height="26">
        <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.6" fill="none" strokeDasharray="4 3" />
      </svg>
    ),
  };

  return (
    <div className={`status-banner status-banner-${tone}`}>
      <div className="status-icon">{icons[tone]}</div>
      <div>
        <h2>{title}</h2>
        <p>{subtitle}</p>
      </div>
    </div>
  );
}
