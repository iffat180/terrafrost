"""Fetch elevation at each station plus a small ring of surrounding points,
then compute slope and aspect via finite differences (USGS 3DEP via EPQS).
"""
import math
import time
import requests
import pandas as pd

EPQS_URL = "https://epqs.nationalmap.gov/v1/json"
OFFSET_M = 100  # ring radius in meters

stations = pd.read_csv("data/processed/roanoke_final_stations.csv")


def get_elevation(lat, lon):
    params = {"x": lon, "y": lat, "units": "Meters", "wkid": 4326, "includeDate": "false"}
    resp = requests.get(EPQS_URL, params=params, timeout=30)
    resp.raise_for_status()
    return float(resp.json()["value"])


def offset_point(lat, lon, dist_m, bearing_deg):
    # simple planar approximation, fine at ~100m scale
    dlat = (dist_m * math.cos(math.radians(bearing_deg))) / 111320
    dlon = (dist_m * math.sin(math.radians(bearing_deg))) / (111320 * math.cos(math.radians(lat)))
    return lat + dlat, lon + dlon


def terrain_features(lat, lon):
    center = get_elevation(lat, lon)
    n_lat, n_lon = offset_point(lat, lon, OFFSET_M, 0)
    s_lat, s_lon = offset_point(lat, lon, OFFSET_M, 180)
    e_lat, e_lon = offset_point(lat, lon, OFFSET_M, 90)
    w_lat, w_lon = offset_point(lat, lon, OFFSET_M, 270)

    elev_n = get_elevation(n_lat, n_lon)
    elev_s = get_elevation(s_lat, s_lon)
    elev_e = get_elevation(e_lat, e_lon)
    elev_w = get_elevation(w_lat, w_lon)

    dz_dx = (elev_e - elev_w) / (2 * OFFSET_M)
    dz_dy = (elev_n - elev_s) / (2 * OFFSET_M)

    slope_deg = math.degrees(math.atan(math.hypot(dz_dx, dz_dy)))

    aspect_rad = math.atan2(dz_dy, -dz_dx)
    aspect_deg = (90 - math.degrees(aspect_rad)) % 360  # 0=N, 90=E, 180=S, 270=W

    return {
        "elevation_epqs_m": center,
        "slope_deg": slope_deg,
        "aspect_deg": aspect_deg,
        "elev_n": elev_n, "elev_s": elev_s, "elev_e": elev_e, "elev_w": elev_w,
    }


rows = []
for _, row in stations.iterrows():
    feats = terrain_features(row.lat, row.lon)
    feats["id"] = row.id
    rows.append(feats)
    print(f"{row.id} ({row['name']}): elev={feats['elevation_epqs_m']:.1f}m "
          f"slope={feats['slope_deg']:.2f} deg aspect={feats['aspect_deg']:.0f} deg")
    time.sleep(0.3)

terrain_df = pd.DataFrame(rows)
terrain_df.to_csv("data/processed/station_terrain.csv", index=False)
print("\nSaved to data/processed/station_terrain.csv")
