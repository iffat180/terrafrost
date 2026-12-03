import { api } from "./client";

export interface GeocodeResult {
  lat: number;
  lng: number;
  display_name: string;
}

export async function geocodeAddress(query: string): Promise<GeocodeResult> {
  const res = await api.get<GeocodeResult>("/geocode", { params: { q: query } });
  return res.data;
}
