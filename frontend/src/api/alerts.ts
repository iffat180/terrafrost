import { api } from "./client";

export interface Alert {
  id: number;
  farm_id: number;
  night: string;
  kind: "frost" | "frost_live" | "heat";
  message: string;
  delivery: string;
}

export interface ContactSettings {
  phone: string | null;
  email_configured: boolean;
  sms_configured: boolean;
}

export const listAlerts = async () => (await api.get<Alert[]>("/alerts")).data;
export const checkAlerts = async () =>
  (await api.post<{ checked: number; created: number; failed: number }>("/alerts/check")).data;
export const getSettings = async () => (await api.get<ContactSettings>("/settings")).data;
export const saveSettings = async (phone: string | null) =>
  (await api.put<ContactSettings>("/settings", { phone })).data;
