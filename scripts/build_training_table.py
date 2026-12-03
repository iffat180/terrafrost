"""Phase 0 final step: join nightly temperature deltas (each station vs the
reference airport) with terrain features, into one training table. Then run
a quick sanity check to see whether terrain actually correlates with the
temperature difference before any model gets built.
"""
import glob
import os
import pandas as pd

REF_ID = "USW00013741"
TMIN_DIR = "data/raw/ghcn/tmin"

# --- load and combine all station TMIN files ---
frames = []
for path in glob.glob(f"{TMIN_DIR}/*.csv"):
    df = pd.read_csv(path)
    frames.append(df)
tmin = pd.concat(frames, ignore_index=True)
tmin["DATE"] = pd.to_datetime(tmin["DATE"])
tmin["TMIN_C"] = tmin["TMIN"] / 10.0  # GHCN stores tenths of a degree C
tmin = tmin.dropna(subset=["TMIN_C"])

# --- pivot so each date has the reference station's low alongside others ---
ref = tmin[tmin.STATION == REF_ID][["DATE", "TMIN_C"]].rename(columns={"TMIN_C": "ref_tmin_c"})
others = tmin[tmin.STATION != REF_ID]

merged = others.merge(ref, on="DATE", how="inner")
merged["delta_c"] = merged["TMIN_C"] - merged["ref_tmin_c"]

# --- attach terrain + land cover features ---
terrain = pd.read_csv("data/processed/station_terrain.csv")
landcover = pd.read_csv("data/processed/station_landcover.csv")
stations = pd.read_csv("data/processed/roanoke_final_stations.csv")

features = stations[["id", "name", "dist_mi"]].merge(terrain, on="id").merge(landcover, on="id")
ref_elev = terrain.loc[terrain.id == REF_ID, "elevation_epqs_m"].iloc[0]
features["elev_diff_m"] = features["elevation_epqs_m"] - ref_elev

final = merged.merge(features, left_on="STATION", right_on="id", how="inner")
final = final[["STATION", "name", "DATE", "TMIN_C", "ref_tmin_c", "delta_c",
                "elev_diff_m", "slope_deg", "aspect_deg", "dist_mi",
                "nlcd_code", "nlcd_class"]]

out_path = "data/processed/training_table.csv"
final.to_csv(out_path, index=False)

# --- sanity check: does terrain actually explain any of the temperature difference? ---
print(f"Training table: {len(final)} station-nights across {final.STATION.nunique()} stations")
print(f"Date range: {final.DATE.min().date()} to {final.DATE.max().date()}\n")

print("Correlation of delta_c (station minus airport) with terrain features:")
print(final[["delta_c", "elev_diff_m", "slope_deg", "aspect_deg", "dist_mi"]].corr()["delta_c"])

print("\nAverage nightly delta by land cover type:")
print(final.groupby("nlcd_class")["delta_c"].agg(["mean", "count"]).sort_values("mean"))

print(f"\nSaved to {out_path}")
