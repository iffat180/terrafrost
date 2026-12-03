"""Download daily TMIN records for every station in the final candidate
set, over each station's own usable date range, and combine into one file.
"""
import time
import io
import requests
import pandas as pd

BASE_URL = "https://www.ncei.noaa.gov/access/services/data/v1"
OUT_DIR = "data/raw/ghcn/tmin"
import os
os.makedirs(OUT_DIR, exist_ok=True)

stations = pd.read_csv("data/processed/roanoke_final_stations.csv")

all_frames = []
for _, row in stations.iterrows():
    sid = row.id
    start = f"{int(row.pull_start_year)}-01-01"
    end = f"{int(row.pull_end_year)}-12-31"
    params = {
        "dataset": "daily-summaries",
        "stations": sid,
        "dataTypes": "TMIN",
        "startDate": start,
        "endDate": end,
        "format": "csv",
    }
    resp = requests.get(BASE_URL, params=params, timeout=60)
    resp.raise_for_status()
    df = pd.read_csv(io.StringIO(resp.text))
    df.to_csv(f"{OUT_DIR}/{sid}.csv", index=False)
    print(f"{sid}: {len(df)} rows ({start} to {end})")
    all_frames.append(df)
    time.sleep(0.5)  # be polite to the API

combined = pd.concat(all_frames, ignore_index=True)
combined.to_csv("data/processed/tmin_all_stations.csv", index=False)
print(f"\nTotal rows: {len(combined)}")
print("Saved combined file to data/processed/tmin_all_stations.csv")
