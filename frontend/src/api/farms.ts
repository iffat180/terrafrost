import { api } from "./client";

export interface Farm {
  id: number;
  name: string;
  lat: number;
  lng: number;
  elevation_m: number | null;
  slope_deg: number | null;
  aspect_deg: number | null;
  nlcd_class: string | null;
  frost_threshold_c: number;
  heat_threshold_c: number;
  crop: string | null;
  alerts_enabled: boolean;
}

export type FarmChanges = Partial<
  Pick<Farm, "name" | "crop" | "frost_threshold_c" | "heat_threshold_c" | "alerts_enabled">
>;

export async function updateFarm(farmId: number, changes: FarmChanges): Promise<Farm> {
  const res = await api.patch<Farm>(`/farms/${farmId}`, changes);
  return res.data;
}

export async function getAdvice(farmId: number): Promise<{ source: "ai" | "rules"; text: string }> {
  const res = await api.post(`/farms/${farmId}/advice`);
  return res.data;
}

export interface LiveCheck {
  readings: { station_id: string; name: string; observed_c: number; expected_c: number }[];
  bias_c: number | null;
}

export async function getLiveCheck(farmId: number): Promise<LiveCheck> {
  const res = await api.get<LiveCheck>(`/farms/${farmId}/live`);
  return res.data;
}

export async function listFarms(): Promise<Farm[]> {
  const res = await api.get<Farm[]>("/farms");
  return res.data;
}

export async function createFarm(input: {
  name: string;
  lat: number;
  lng: number;
  frost_threshold_c?: number;
}): Promise<Farm> {
  const res = await api.post<Farm>("/farms", input);
  return res.data;
}

export async function deleteFarm(farmId: number): Promise<void> {
  await api.delete(`/farms/${farmId}`);
}

export interface FrostRisk {
  regional_forecast_low_c: number;
  predicted_delta_c: number;
  adjusted_low_c: number;
  risk: "safe" | "watch" | "frost likely";
  night: string;
  forecast_high_c: number;
  heat_risk: "safe" | "watch" | "heat stress likely";
}

export async function getFrostRisk(farmId: number): Promise<FrostRisk> {
  const res = await api.get<FrostRisk>(`/farms/${farmId}/frost-risk`);
  return res.data;
}
