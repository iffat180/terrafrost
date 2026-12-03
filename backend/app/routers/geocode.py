import requests
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/geocode", tags=["geocode"])

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
# Nominatim's usage policy requires a real identifying User-Agent - browsers
# block setting this from JS, so we proxy the request through our own backend.
HEADERS = {"User-Agent": "TerraFrost-dev/1.0 (farm frost-risk MVP)"}


@router.get("")
def geocode(q: str = Query(min_length=3)):
    params = {"q": q, "format": "json", "limit": 1, "countrycodes": "us"}
    try:
        resp = requests.get(NOMINATIM_URL, params=params, headers=HEADERS, timeout=20)
        resp.raise_for_status()
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="Address lookup is slow right now - try again")

    results = resp.json()
    if not results:
        raise HTTPException(status_code=404, detail="Address not found")
    r = results[0]
    return {"lat": float(r["lat"]), "lng": float(r["lon"]), "display_name": r["display_name"]}
