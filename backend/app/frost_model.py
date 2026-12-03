"""Loads our trained Random Forest (Phase 2 of the project) and uses it to
turn a farm's terrain features + tomorrow's regional forecast low into a
predicted on-site low and a frost risk level."""
import math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import joblib
import pandas as pd
import requests

MODEL_PATH = Path(__file__).parent / "model" / "frost_model.joblib"
_model = joblib.load(MODEL_PATH)

# same reference station (Roanoke-Blacksburg Regional Airport) used to train
# the model - every farm's terrain features are expressed relative to this
REF_LAT = 37.3172
REF_LON = -79.9736
REF_ELEVATION_M = 348.622253418

# the exact one-hot land-cover columns the model was trained on
LC_COLUMNS = [
    "lc_Deciduous Forest", "lc_Developed, Low Intensity",
    "lc_Developed, Medium Intensity", "lc_Developed, Open Space",
    "lc_Evergreen Forest", "lc_Pasture/Hay",
]


def _haversine_mi(lat1, lon1, lat2, lon2):
    R = 3958.8
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


LOCAL_TZ = ZoneInfo("America/New_York")


def target_day_index(now: datetime | None = None) -> int:
    """Before 9am the coming low is today's; after that it's tomorrow's."""
    now = now or datetime.now(LOCAL_TZ)
    return 0 if now.hour < 9 else 1


def _get_daily_forecast(lat: float, lon: float, variable: str, index: int) -> tuple[str, float]:
    params = {
        "latitude": lat, "longitude": lon,
        "daily": variable,
        "temperature_unit": "celsius",
        "timezone": "America/New_York",
        "forecast_days": 2,
    }
    resp = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=30)
    resp.raise_for_status()
    daily = resp.json()["daily"]
    return daily["time"][index], daily[variable][index]


def predict_frost_risk(lat: float, lng: float, elevation_m: float, slope_deg: float,
                        aspect_deg: float, nlcd_class: str, frost_threshold_c: float,
                        heat_threshold_c: float = 32.0) -> dict:
    row = {
        "elev_diff_m": elevation_m - REF_ELEVATION_M,
        "slope_deg": slope_deg,
        "aspect_deg": aspect_deg,
        "dist_mi": _haversine_mi(lat, lng, REF_LAT, REF_LON),
    }
    for col in LC_COLUMNS:
        row[col] = (col == f"lc_{nlcd_class}")

    X = pd.DataFrame([row])[_model.feature_names_in_]
    predicted_delta_c = float(_model.predict(X)[0])

    index = target_day_index()
    night, forecast_low_c = _get_daily_forecast(REF_LAT, REF_LON, "temperature_2m_min", index)
    # Heat uses the forecast high at the farm itself. The terrain model was only
    # trained on overnight lows, so no terrain adjustment is applied to highs.
    _, forecast_high_c = _get_daily_forecast(lat, lng, "temperature_2m_max", index)
    if forecast_high_c >= heat_threshold_c:
        heat_risk = "heat stress likely"
    elif forecast_high_c >= heat_threshold_c - 2:
        heat_risk = "watch"
    else:
        heat_risk = "safe"
    adjusted_low_c = forecast_low_c + predicted_delta_c

    if adjusted_low_c <= frost_threshold_c:
        risk = "frost likely"
    elif adjusted_low_c <= frost_threshold_c + 2:
        risk = "watch"
    else:
        risk = "safe"

    return {
        "regional_forecast_low_c": round(forecast_low_c, 1),
        "predicted_delta_c": round(predicted_delta_c, 1),
        "adjusted_low_c": round(adjusted_low_c, 1),
        "risk": risk,
        "night": night,
        "forecast_high_c": round(forecast_high_c, 1),
        "heat_risk": heat_risk,
    }
