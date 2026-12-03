# TerraFrost

Terrain-aware frost and heat alerts for small farms around Roanoke, Virginia.

A regional forecast gives one number for a whole area, but cold air settles unevenly
across hills and valleys. TerraFrost looks up a farm's elevation, slope, facing
direction and land cover, then estimates how much colder or warmer it runs overnight
than Roanoke airport.

## Features
- Add farms by address or by clicking the map; edit crop and alert thresholds
- Overnight frost risk from a Random Forest model, daytime heat risk from the forecast high
- Evening alert check, plus hourly overnight checks against live weather station readings
- Dashboard with overall status, per-farm breakdown and alert history
- Optional: email (SMTP), SMS (Twilio) and AI recommendations (Claude)

The optional services need your own keys. Without them, alerts appear in the dashboard
and recommendations come from built-in rules. The email, SMS and AI paths have not been
tested against the real services.

## How it works

```mermaid
flowchart LR
  A[Farm location] --> B[Terrain lookup<br/>USGS and NLCD]
  B --> C[Random Forest<br/>temperature offset]
  D[Airport forecast low<br/>Open-Meteo] --> E[Estimated farm low]
  C --> E
  E --> F[Risk level and alerts]
```

## Tech stack
| Layer | Tools |
|---|---|
| Frontend | React, TypeScript, Vite, Leaflet |
| Backend | Python, FastAPI, SQLAlchemy, APScheduler, JWT login |
| Database | PostgreSQL |
| Model | scikit-learn, pandas |

## Project layout
```
backend/app/     API, alert jobs, trained model
frontend/src/    web app
scripts/         data collection, training and evaluation
data/processed/  station lists and terrain features
```

## Run locally
Needs PostgreSQL, Python 3 and Node.

```bash
createdb terrafrost
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional: add email, SMS and AI keys
uvicorn app.main:app --port 8000
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Tables are created and updated when the API starts.
API documentation is at http://localhost:8000/docs.

## The model

The target is a station's overnight low minus the airport's low on the same night.
Inputs are elevation difference, slope, facing direction, distance from the airport
and land cover.

| Measure (3 stations never seen in training) | Mean error |
|---|---|
| No adjustment | 2.36°C |
| **Random Forest (used)** | **1.93°C** |
| Gradient Boosting | 2.10°C |
| Random Forest with 2 extra training stations | 2.17°C |

It was trained on 9 stations, using the airport as the reference.

### Rebuild it
Run from the project root. NOAA updates its records, so numbers may differ slightly.

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
mkdir -p data/raw/ghcn
curl -o data/raw/ghcn/ghcnd-stations.txt https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt
curl -o data/raw/ghcn/ghcnd-inventory.txt https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-inventory.txt
python scripts/find_stations.py
python scripts/select_candidates.py
python scripts/fetch_tmin.py
python scripts/fetch_terrain.py
python scripts/fetch_landcover.py
python scripts/build_training_table.py
python scripts/split_train_test.py
python scripts/prepare_features.py
python scripts/train_model.py
python scripts/evaluate_model.py
```

To use a newly trained model, copy `data/processed/frost_model.joblib` to
`backend/app/model/`. `train_gbm.py` and `add_gap_stations_and_retrain.py` are the
two experiments that did not improve the result.

## Limitations
- One train/test split by station, not cross-validation.
- The model leans mostly on distance from the airport, which has not been explained.
- Accuracy has not been measured on frost nights alone, or with real forecasts.
- Heat risk has no terrain adjustment.
- The live-reading correction is a simple, unvalidated rule using official
  National Weather Service stations.
- Alerts run only while the API is running; use a single worker.
- Not deployed. Before deploying, set `SECRET_KEY` and `FRONTEND_ORIGIN`; the
  frontend's API address is hard-coded in `frontend/src/api/client.ts`.

## Data sources
NOAA GHCN-Daily, USGS 3DEP, MRLC NLCD, Open-Meteo, National Weather Service,
OpenStreetMap.
