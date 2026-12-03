import { useEffect, useState, type FormEvent } from "react";
import "leaflet/dist/leaflet.css";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { listFarms, createFarm, type Farm } from "../api/farms";
import type { FrostRisk } from "../api/farms";
import { geocodeAddress } from "../api/geocode";
import FarmMap from "./FarmMap";
import FarmCard from "./FarmCard";
import StatusBanner from "./StatusBanner";
import AlertsPanel from "./AlertsPanel";

const ROANOKE_CENTER: [number, number] = [37.2584, -79.9807]; // zip 24015

export default function Dashboard() {
  const { logout } = useAuth();
  const [farms, setFarms] = useState<Farm[] | null>(null);
  const [risks, setRisks] = useState<Record<number, FrostRisk | null>>({});
  const [showRegister, setShowRegister] = useState(false);

  const [pin, setPin] = useState<[number, number] | null>(null);
  const [flyToPin, setFlyToPin] = useState(0);
  const [name, setName] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [address, setAddress] = useState("");
  const [geocoding, setGeocoding] = useState(false);
  const [geocodeError, setGeocodeError] = useState<string | null>(null);

  useEffect(() => {
    listFarms()
      .then((f) => {
        setFarms(f);
        if (f.length === 0) setShowRegister(true);
      })
      .catch(() => setError("Could not load your farms"));
  }, []);

  async function handleAddressSearch(e: FormEvent) {
    e.preventDefault();
    if (!address.trim()) return;
    setGeocoding(true);
    setGeocodeError(null);
    try {
      const result = await geocodeAddress(address);
      setPin([result.lat, result.lng]);
      setFlyToPin((n) => n + 1);
    } catch {
      setGeocodeError("Couldn't find that address. Try a nearby city or zip code.");
    } finally {
      setGeocoding(false);
    }
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!pin) return;
    setSaving(true);
    setError(null);
    try {
      const farm = await createFarm({ name, lat: pin[0], lng: pin[1] });
      setFarms((prev) => [...(prev ?? []), farm]);
      setPin(null);
      setName("");
      setAddress("");
      setShowRegister(false);
    } catch {
      setError("Could not save this farm. Try again.");
    } finally {
      setSaving(false);
    }
  }

  function handleDeleted(farmId: number) {
    setFarms((prev) => (prev ?? []).filter((f) => f.id !== farmId));
    setRisks((prev) => {
      const next = { ...prev };
      delete next[farmId];
      return next;
    });
  }

  return (
    <div className="dashboard-page">
      <header className="dash-nav">
        <div className="container dash-nav-inner">
          <Link to="/" className="brand">
            <span className="brand-mark" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="20" height="20">
                <path
                  d="M12 2v20M4.5 6.5l15 11M19.5 6.5l-15 11M2 12h20"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                />
              </svg>
            </span>
            TerraFrost
          </Link>
          <button onClick={logout} className="btn btn-ghost-light">Log out</button>
        </div>
      </header>

      <main className="container dashboard-main">
        <StatusBanner farms={farms} risks={risks} />

        <section className="panel">
          <div className="panel-header-row">
            <div>
              <h2>Your farms</h2>
              <p className="panel-sub">Each farm's forecast refreshes automatically when you arrive.</p>
            </div>
            <button className="btn btn-primary" onClick={() => setShowRegister((v) => !v)}>
              {showRegister ? "Cancel" : "+ Register a farm"}
            </button>
          </div>

          {farms === null && <p className="hint">Loading your farms...</p>}
          {farms && farms.length === 0 && !showRegister && (
            <p className="hint">No farms registered yet — click "Register a farm" to add your first one.</p>
          )}
          {farms && farms.length > 0 && (
            <div className="farm-grid">
              {farms.map((f) => (
                <FarmCard
                  key={f.id}
                  farm={f}
                  onRiskLoaded={(id, risk) => setRisks((prev) => ({ ...prev, [id]: risk }))}
                  onDeleted={handleDeleted}
                  onUpdated={(updated) =>
                    setFarms((prev) => (prev ?? []).map((x) => (x.id === updated.id ? updated : x)))
                  }
                />
              ))}
            </div>
          )}
        </section>

        {showRegister && (
          <section className="panel">
            <h2>Register a farm</h2>
            <p className="panel-sub">Type an address to jump to it, or click directly on the map.</p>

            <form onSubmit={handleAddressSearch} className="address-form">
              <input
                type="text"
                placeholder="Address, city, or zip code"
                value={address}
                onChange={(e) => setAddress(e.target.value)}
              />
              <button type="submit" className="btn btn-outline" disabled={geocoding}>
                {geocoding ? "Searching..." : "Find"}
              </button>
            </form>
            {geocodeError && <p className="error">{geocodeError}</p>}

            <div className="map-frame">
              <FarmMap
                center={ROANOKE_CENTER}
                pin={pin}
                flyToPin={flyToPin}
                onPick={(lat, lng) => setPin([lat, lng])}
                existingFarms={farms ?? []}
              />
            </div>

            {pin && (
              <form onSubmit={handleSubmit} className="farm-form">
                <input
                  type="text"
                  placeholder="Farm name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
                <button type="submit" className="btn btn-primary" disabled={saving}>
                  {saving ? "Looking up terrain (~30s)..." : "Save farm"}
                </button>
              </form>
            )}
            {error && <p className="error">{error}</p>}
          </section>
        )}
        <AlertsPanel />
      </main>
    </div>
  );
}
