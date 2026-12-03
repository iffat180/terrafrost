"""Query NLCD land cover class at each station via the MRLC GeoServer WMS
GetFeatureInfo endpoint (point query against the annual NLCD raster).
"""
import time
import requests
import pandas as pd

WMS_URL = "https://dmsdata.cr.usgs.gov/geoserver/mrlc_Land-Cover-Native_conus_year_data/wms"
LAYER = "mrlc_Land-Cover-Native_conus_year_data:Land-Cover-Native_conus_year_data"
YEAR = "2023-01-01T00:00:00.000Z"
D = 0.0005  # small bbox half-width in degrees around the point

stations = pd.read_csv("data/processed/roanoke_final_stations.csv")


def get_landcover(lat, lon):
    bbox = f"{lon-D},{lat-D},{lon+D},{lat+D}"
    params = {
        "service": "WMS",
        "version": "1.1.1",
        "request": "GetFeatureInfo",
        "layers": LAYER,
        "query_layers": LAYER,
        "srs": "EPSG:4326",
        "bbox": bbox,
        "width": 5,
        "height": 5,
        "x": 2,
        "y": 2,
        "info_format": "application/json",
        "time": YEAR,
    }
    resp = requests.get(WMS_URL, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


NLCD_CLASSES = {
    11: "Open Water", 12: "Perennial Ice/Snow",
    21: "Developed, Open Space", 22: "Developed, Low Intensity",
    23: "Developed, Medium Intensity", 24: "Developed, High Intensity",
    31: "Barren Land", 41: "Deciduous Forest", 42: "Evergreen Forest",
    43: "Mixed Forest", 51: "Dwarf Scrub", 52: "Shrub/Scrub",
    71: "Grassland/Herbaceous", 72: "Sedge/Herbaceous", 73: "Lichens",
    74: "Moss", 81: "Pasture/Hay", 82: "Cultivated Crops",
    90: "Woody Wetlands", 95: "Emergent Herbaceous Wetlands",
}

rows = []
for _, row in stations.iterrows():
    resp = get_landcover(row.lat, row.lon)
    code = resp["features"][0]["properties"]["PALETTE_INDEX"]
    label = NLCD_CLASSES.get(code, f"Unknown ({code})")
    rows.append({"id": row.id, "nlcd_code": code, "nlcd_class": label})
    print(f"{row.id} ({row['name']}): {code} - {label}")
    time.sleep(0.3)

landcover_df = pd.DataFrame(rows)
landcover_df.to_csv("data/processed/station_landcover.csv", index=False)
print("\nSaved to data/processed/station_landcover.csv")
