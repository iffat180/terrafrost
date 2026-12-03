"""Same terrain-lookup logic used in Phase 0 (scripts/fetch_terrain.py,
scripts/fetch_landcover.py), reused here so a newly registered farm gets
real elevation/slope/aspect/land-cover data at signup time."""
import math
import requests

EPQS_URL = "https://epqs.nationalmap.gov/v1/json"
OFFSET_M = 100

WMS_URL = "https://dmsdata.cr.usgs.gov/geoserver/mrlc_Land-Cover-Native_conus_year_data/wms"
WMS_LAYER = "mrlc_Land-Cover-Native_conus_year_data:Land-Cover-Native_conus_year_data"
WMS_YEAR = "2023-01-01T00:00:00.000Z"
WMS_D = 0.0005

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


def _get_elevation(lat: float, lon: float) -> float:
    params = {"x": lon, "y": lat, "units": "Meters", "wkid": 4326, "includeDate": "false"}
    resp = requests.get(EPQS_URL, params=params, timeout=30)
    resp.raise_for_status()
    return float(resp.json()["value"])


def _offset_point(lat, lon, dist_m, bearing_deg):
    dlat = (dist_m * math.cos(math.radians(bearing_deg))) / 111320
    dlon = (dist_m * math.sin(math.radians(bearing_deg))) / (111320 * math.cos(math.radians(lat)))
    return lat + dlat, lon + dlon


def get_terrain_features(lat: float, lon: float) -> dict:
    center = _get_elevation(lat, lon)
    n_lat, n_lon = _offset_point(lat, lon, OFFSET_M, 0)
    s_lat, s_lon = _offset_point(lat, lon, OFFSET_M, 180)
    e_lat, e_lon = _offset_point(lat, lon, OFFSET_M, 90)
    w_lat, w_lon = _offset_point(lat, lon, OFFSET_M, 270)

    elev_n = _get_elevation(n_lat, n_lon)
    elev_s = _get_elevation(s_lat, s_lon)
    elev_e = _get_elevation(e_lat, e_lon)
    elev_w = _get_elevation(w_lat, w_lon)

    dz_dx = (elev_e - elev_w) / (2 * OFFSET_M)
    dz_dy = (elev_n - elev_s) / (2 * OFFSET_M)
    slope_deg = math.degrees(math.atan(math.hypot(dz_dx, dz_dy)))
    aspect_rad = math.atan2(dz_dy, -dz_dx)
    aspect_deg = (90 - math.degrees(aspect_rad)) % 360

    return {"elevation_m": center, "slope_deg": slope_deg, "aspect_deg": aspect_deg}


def get_landcover(lat: float, lon: float) -> str:
    bbox = f"{lon-WMS_D},{lat-WMS_D},{lon+WMS_D},{lat+WMS_D}"
    params = {
        "service": "WMS", "version": "1.1.1", "request": "GetFeatureInfo",
        "layers": WMS_LAYER, "query_layers": WMS_LAYER, "srs": "EPSG:4326", "bbox": bbox,
        "width": 5, "height": 5, "x": 2, "y": 2, "info_format": "application/json", "time": WMS_YEAR,
    }
    resp = requests.get(WMS_URL, params=params, timeout=30)
    resp.raise_for_status()
    code = resp.json()["features"][0]["properties"]["PALETTE_INDEX"]
    return NLCD_CLASSES.get(code, f"Unknown ({code})")
