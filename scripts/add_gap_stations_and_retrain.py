"""Add the two gap-filling stations (Floyd 2 NE, Mt Lake Biological Station)
to the TRAINING set only (test set stays untouched for a fair before/after
comparison), rebuild features, retrain Random Forest, and re-evaluate."""
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

REF_ID = "USW00013741"
NEW_IDS = ["USC00443071", "USC00445828"]
NEW_NAMES = {"USC00443071": "FLOYD 2 NE", "USC00445828": "MT LAKE BIOL STN"}
NEW_DIST = {"USC00443071": 32.08, "USC00445828": 31.08}

# --- build delta_c rows for the two new stations, same way as before ---
ref_tmin = pd.read_csv("data/raw/ghcn/tmin/USW00013741.csv")
ref_tmin["DATE"] = pd.to_datetime(ref_tmin["DATE"])
ref_tmin["ref_tmin_c"] = ref_tmin["TMIN"] / 10.0
ref_tmin = ref_tmin[["DATE", "ref_tmin_c"]]

terrain_new = pd.read_csv("data/processed/new_gap_terrain.csv")
landcover_new = pd.read_csv("data/processed/new_gap_landcover.csv")
ref_elev = pd.read_csv("data/processed/station_terrain.csv")
ref_elev = ref_elev.loc[ref_elev.id == REF_ID, "elevation_epqs_m"].iloc[0]

new_rows = []
for sid in NEW_IDS:
    df = pd.read_csv(f"data/raw/ghcn/tmin/{sid}.csv")
    df["DATE"] = pd.to_datetime(df["DATE"])
    df["TMIN_C"] = df["TMIN"] / 10.0
    df = df.dropna(subset=["TMIN_C"]).merge(ref_tmin, on="DATE", how="inner")
    df["delta_c"] = df["TMIN_C"] - df["ref_tmin_c"]

    t = terrain_new[terrain_new.id == sid].iloc[0]
    lc = landcover_new[landcover_new.id == sid].iloc[0]

    df["STATION"] = sid
    df["name"] = NEW_NAMES[sid]
    df["elev_diff_m"] = t.elevation_epqs_m - ref_elev
    df["slope_deg"] = t.slope_deg
    df["aspect_deg"] = t.aspect_deg
    df["dist_mi"] = NEW_DIST[sid]
    df["nlcd_code"] = lc.nlcd_code
    df["nlcd_class"] = lc.nlcd_class
    new_rows.append(df[["STATION", "name", "DATE", "TMIN_C", "ref_tmin_c", "delta_c",
                         "elev_diff_m", "slope_deg", "aspect_deg", "dist_mi",
                         "nlcd_code", "nlcd_class"]])

new_data = pd.concat(new_rows, ignore_index=True)
print(f"New training rows from the 2 gap-filling stations: {len(new_data)}")

# --- append to the existing training table + train_set ---
old_train = pd.read_csv("data/processed/train_set.csv")
train_v2 = pd.concat([old_train, new_data], ignore_index=True)
train_v2.to_csv("data/processed/train_set_v2.csv", index=False)
print(f"Total training rows now: {len(train_v2)} (was {len(old_train)})")

# --- rebuild features (one-hot land cover) using train_v2 + the UNCHANGED test set ---
test_raw = pd.read_csv("data/processed/test_set.csv")
FEATURE_COLS = ["elev_diff_m", "slope_deg", "aspect_deg", "dist_mi"]
combined = pd.concat([train_v2.assign(_split="train"), test_raw.assign(_split="test")])
dummies = pd.get_dummies(combined["nlcd_class"], prefix="lc")
combined = pd.concat([combined, dummies], axis=1)
feature_cols = FEATURE_COLS + list(dummies.columns)

train_final = combined[combined._split == "train"]
test_final = combined[combined._split == "test"]
X_train, y_train = train_final[feature_cols], train_final["delta_c"]
X_test, y_test = test_final[feature_cols], test_final["delta_c"]

# --- retrain ---
model = RandomForestRegressor(n_estimators=200, max_depth=12, min_samples_leaf=20,
                               random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
joblib.dump(model, "data/processed/frost_model_v2.joblib")

predictions = model.predict(X_test)
new_mae = mean_absolute_error(y_test, predictions)
print(f"\nNEW model MAE on the same 3 hidden test stations: {new_mae:.2f} degrees C")
print("(Original model MAE was: 1.93 degrees C)")

# per-station breakdown, same as before
test_final = test_final.reset_index(drop=True)
test_final["prediction"] = predictions
test_final["error"] = (test_final["prediction"] - test_final["delta_c"]).abs()
per_station = test_final.groupby("name").agg(
    actual_avg_delta=("delta_c", "mean"),
    predicted_avg_delta=("prediction", "mean"),
    mae=("error", "mean"),
)
print("\nPer-station breakdown:")
print(per_station.to_string())
