"""Filter GHCN-Daily stations to a bounding box around Roanoke, VA (24015)
and cross-reference against the inventory to find which ones report TMIN
with a usable period of record.
"""
import pandas as pd

CENTER_LAT = 37.2584
CENTER_LON = -79.9807
LAT_PAD = 0.6   # degrees, ~41 miles
LON_PAD = 0.6   # degrees, ~33 miles at this latitude

STATIONS_FILE = "data/raw/ghcn/ghcnd-stations.txt"
INVENTORY_FILE = "data/raw/ghcn/ghcnd-inventory.txt"

station_colspecs = [(0, 11), (12, 20), (21, 30), (31, 37), (38, 40), (41, 71)]
station_names = ["id", "lat", "lon", "elevation_m", "state", "name"]
stations = pd.read_fwf(STATIONS_FILE, colspecs=station_colspecs, names=station_names)

inv_colspecs = [(0, 11), (12, 20), (21, 30), (31, 35), (36, 40), (41, 45)]
inv_names = ["id", "lat", "lon", "element", "first_year", "last_year"]
inventory = pd.read_fwf(INVENTORY_FILE, colspecs=inv_colspecs, names=inv_names)

in_box = stations[
    (stations.lat.between(CENTER_LAT - LAT_PAD, CENTER_LAT + LAT_PAD)) &
    (stations.lon.between(CENTER_LON - LON_PAD, CENTER_LON + LON_PAD))
].copy()

tmin_inv = inventory[(inventory.element == "TMIN")]
in_box = in_box.merge(tmin_inv[["id", "first_year", "last_year"]], on="id", how="inner")
in_box["years_of_record"] = in_box["last_year"] - in_box["first_year"]
in_box = in_box.sort_values("years_of_record", ascending=False)

print(f"Stations in box with TMIN data: {len(in_box)}\n")
pd.set_option("display.width", 160)
pd.set_option("display.max_rows", 200)
print(in_box.to_string(index=False))

in_box.to_csv("data/processed/roanoke_candidate_stations.csv", index=False)
print("\nSaved to data/processed/roanoke_candidate_stations.csv")
