"""Compare live National Weather Service readings near a farm with what the
forecast model said for right now. If it is running colder than forecast, the
estimated low is lowered by the same amount.

This is a simple, unvalidated heuristic. It only ever makes the estimate colder,
and uses official NWS stations, not backyard station networks.
"""
from datetime import datetime, timedelta, timezone

import requests

NWS = "https://api.weather.gov"
HEADERS = {"User-Agent": "TerraFrost-dev", "Accept": "application/geo+json"}
MAX_AGE = timedelta(minutes=90)


def _get(url: str, **params) -> dict:
    resp = requests.get(url, params=params or None, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.json()


def nearby_readings(lat: float, lng: float, limit: int = 3) -> list[dict]:
    stations = _get(f"{NWS}/points/{lat:.4f},{lng:.4f}/stations")["features"]
    readings = []
    for station in stations[:8]:
        station_id = station["properties"]["stationIdentifier"]
        try:
            obs = _get(f"{NWS}/stations/{station_id}/observations/latest")["properties"]
        except requests.RequestException:
            continue
        temp = obs["temperature"]["value"]
        observed_at = datetime.fromisoformat(obs["timestamp"])
        if temp is None or datetime.now(timezone.utc) - observed_at > MAX_AGE:
            continue
        s_lng, s_lat = station["geometry"]["coordinates"]
        readings.append({"station_id": station_id, "name": station["properties"]["name"],
                         "lat": s_lat, "lng": s_lng, "observed_c": round(temp, 1),
                         "observed_at": obs["timestamp"]})
        if len(readings) == limit:
            break
    return readings


def live_check(lat: float, lng: float) -> dict:
    readings = nearby_readings(lat, lng)
    for r in readings:
        data = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": r["lat"], "longitude": r["lng"], "current": "temperature_2m"},
            timeout=15,
        )
        data.raise_for_status()
        r["expected_c"] = data.json()["current"]["temperature_2m"]
    if not readings:
        return {"readings": [], "bias_c": None}
    bias = sum(r["observed_c"] - r["expected_c"] for r in readings) / len(readings)
    return {"readings": readings, "bias_c": round(bias, 1)}
