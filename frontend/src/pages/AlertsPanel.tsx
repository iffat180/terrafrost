import { useEffect, useState, type FormEvent } from "react";
import {
  checkAlerts, getSettings, listAlerts, saveSettings,
  type Alert, type ContactSettings,
} from "../api/alerts";

export default function AlertsPanel() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [contact, setContact] = useState<ContactSettings | null>(null);
  const [phone, setPhone] = useState("");
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState<string | null>(null);

  useEffect(() => {
    listAlerts().then(setAlerts).catch(() => setNote("Could not load alerts."));
    getSettings()
      .then((s) => {
        setContact(s);
        setPhone(s.phone ?? "");
      })
      .catch(() => setNote("Could not load notification settings."));
  }, []);

  async function runCheck() {
    setBusy(true);
    setNote(null);
    try {
      const result = await checkAlerts();
      setAlerts(await listAlerts());
      setNote(
        `Checked ${result.checked} farm(s): ${result.created} new alert(s)` +
          (result.failed ? `, ${result.failed} could not be checked.` : "."),
      );
    } catch {
      setNote("The check failed. Try again.");
    } finally {
      setBusy(false);
    }
  }

  async function savePhone(e: FormEvent) {
    e.preventDefault();
    try {
      setContact(await saveSettings(phone.trim() || null));
      setNote("Phone number saved.");
    } catch {
      setNote("Use the international format, for example +15405550123.");
    }
  }

  return (
    <section className="panel">
      <div className="panel-header-row">
        <div>
          <h2>Alerts</h2>
          <p className="panel-sub">Checked every evening while the server is running.</p>
        </div>
        <button className="btn btn-outline" onClick={runCheck} disabled={busy}>
          {busy ? "Checking..." : "Check now"}
        </button>
      </div>

      {contact && !contact.email_configured && !contact.sms_configured && (
        <p className="hint">Email and SMS are not set up yet, so alerts only appear here.</p>
      )}
      {note && <p className="hint">{note}</p>}

      <ul className="alert-list">
        {alerts.map((a) => (
          <li key={a.id}>
            <span>{a.message}</span>
            <small>{a.delivery}</small>
          </li>
        ))}
      </ul>
      {alerts.length === 0 && <p className="hint">No alerts yet.</p>}

      <form onSubmit={savePhone} className="farm-form">
        <input
          type="tel"
          placeholder="Phone for SMS alerts, e.g. +15405550123"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
        />
        <button type="submit" className="btn btn-outline">Save number</button>
      </form>
    </section>
  );
}
