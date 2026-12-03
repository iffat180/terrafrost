import { useState, type FormEvent } from "react";
import type { Farm, FarmChanges, LiveCheck } from "../api/farms";

interface Props {
  farm: Farm;
  onSave: (changes: FarmChanges) => Promise<void>;
  loadAdvice: () => Promise<{ source: "ai" | "rules"; text: string }>;
  loadLive: () => Promise<LiveCheck>;
}

export default function FarmExtras({ farm, onSave, loadAdvice, loadLive }: Props) {
  const [editing, setEditing] = useState(false);
  const [name, setName] = useState(farm.name);
  const [crop, setCrop] = useState(farm.crop ?? "");
  const [frost, setFrost] = useState(String(farm.frost_threshold_c));
  const [heat, setHeat] = useState(String(farm.heat_threshold_c));
  const [alertsOn, setAlertsOn] = useState(farm.alerts_enabled);
  const [advice, setAdvice] = useState<{ source: string; text: string } | null>(null);
  const [live, setLive] = useState<LiveCheck | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function run(label: string, action: () => Promise<void>, failure: string) {
    setBusy(label);
    setError(null);
    try {
      await action();
    } catch {
      setError(failure);
    } finally {
      setBusy(null);
    }
  }

  function save(e: FormEvent) {
    e.preventDefault();
    run("save", async () => {
      await onSave({
        name: name.trim(),
        crop: crop.trim() || null,
        frost_threshold_c: Number(frost),
        heat_threshold_c: Number(heat),
        alerts_enabled: alertsOn,
      });
      setAdvice(null);
      setEditing(false);
    }, "Could not save. Check the values and try again.");
  }

  return (
    <div className="farm-extras">
      <div className="farm-actions">
        <button className="btn-text" onClick={() => setEditing((v) => !v)}>
          {editing ? "Close" : "Edit"}
        </button>
        <button
          className="btn-text"
          disabled={busy !== null}
          onClick={() => run("advice", async () => setAdvice(await loadAdvice()), "No advice right now.")}
        >
          {busy === "advice" ? "Thinking..." : "What should I do?"}
        </button>
        <button
          className="btn-text"
          disabled={busy !== null}
          onClick={() => run("live", async () => setLive(await loadLive()), "Live readings unavailable.")}
        >
          {busy === "live" ? "Loading..." : "Live readings"}
        </button>
      </div>

      {editing && (
        <form className="farm-edit" onSubmit={save}>
          <label>Name<input value={name} onChange={(e) => setName(e.target.value)} required /></label>
          <label>Crop<input value={crop} maxLength={80} placeholder="e.g. tomatoes"
            onChange={(e) => setCrop(e.target.value)} /></label>
          <label>Frost alert at or below (°C)<input type="number" step="0.5" min="-30" max="15"
            value={frost} onChange={(e) => setFrost(e.target.value)} required /></label>
          <label>Heat alert at or above (°C)<input type="number" step="0.5" min="15" max="55"
            value={heat} onChange={(e) => setHeat(e.target.value)} required /></label>
          <label className="check-row"><input type="checkbox" checked={alertsOn}
            onChange={(e) => setAlertsOn(e.target.checked)} />Send alerts for this farm</label>
          <button type="submit" className="btn btn-primary btn-small" disabled={busy !== null}>
            {busy === "save" ? "Saving..." : "Save changes"}
          </button>
        </form>
      )}

      {advice && (
        <div className="farm-note">
          <p>{advice.text}</p>
          <small>{advice.source === "ai" ? "Written by AI" : "Built-in rules (AI not set up)"}</small>
        </div>
      )}

      {live && (
        <div className="farm-note">
          {live.readings.length === 0 && <p>No recent readings nearby.</p>}
          {live.readings.map((r) => (
            <p key={r.station_id}>
              {r.name}: {r.observed_c}°C now (forecast {r.expected_c}°C)
            </p>
          ))}
          <small>National Weather Service stations</small>
        </div>
      )}
      {error && <p className="error">{error}</p>}
    </div>
  );
}
