"""Narrow the raw candidate station list down to a final training set:
stations within ~30 miles of the reference airport, with decent overlap
in years of record, excluding stations that fall in a clearly different
forecast/terrain regime (e.g. across the Allegheny Front in WV).
"""
import numpy as np
import pandas as pd

REF_ID = "USW00013741"  # Roanoke-Blacksburg Regional Airport
MAX_DIST_MI = 30
MIN_OVERLAP_YEARS = 15
RECORD_FLOOR_YEAR = 1970

df = pd.read_csv("data/processed/roanoke_candidate_stations.csv")
ref = df[df.id == REF_ID].iloc[0]


def haversine_mi(lat1, lon1, lat2, lon2):
    R = 3958.8
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return R * 2 * np.arcsin(np.sqrt(a))


df["dist_mi"] = haversine_mi(ref.lat, ref.lon, df.lat, df.lon)
df["overlap_start"] = df[["first_year"]].assign(r=ref.first_year).max(axis=1)
df["overlap_end"] = df[["last_year"]].assign(r=ref.last_year).min(axis=1)
df["overlap_years"] = df.overlap_end - df.overlap_start

final = df[
    (df.dist_mi <= MAX_DIST_MI)
    & (df.overlap_years >= MIN_OVERLAP_YEARS)
    & (df.state == "VA")  # exclude WV stations: different forecast zone across the Allegheny Front
    & (df.overlap_end >= RECORD_FLOOR_YEAR)  # record must extend into the modern-instrumentation window
].copy()

# clip each station's usable range to [max(RECORD_FLOOR_YEAR, overlap_start), overlap_end]
final["pull_start_year"] = final.overlap_start.clip(lower=RECORD_FLOOR_YEAR)
final["pull_end_year"] = final.overlap_end
final["elev_diff_m"] = final.elevation_m - ref.elevation_m

final = final.sort_values("dist_mi")
cols = ["id", "name", "lat", "lon", "elevation_m", "elev_diff_m", "dist_mi",
        "pull_start_year", "pull_end_year", "overlap_years"]
pd.set_option("display.width", 160)
print(f"Reference station: {ref.id} {ref['name']} elev={ref.elevation_m}m\n")
print(f"Final candidate set: {len(final)} stations\n")
print(final[cols].to_string(index=False))

final.to_csv("data/processed/roanoke_final_stations.csv", index=False)
print("\nSaved to data/processed/roanoke_final_stations.csv")
