"""Step 4: train the Random Forest on the training set only.
The test set (X_test/y_test) is intentionally not touched here at all."""
import time
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

X_train = pd.read_csv("data/processed/X_train.csv")
y_train = pd.read_csv("data/processed/y_train.csv").squeeze()

model = RandomForestRegressor(
    n_estimators=200,   # how many trees in the forest
    max_depth=12,       # cap how many yes/no questions deep a tree can go, so it doesn't memorize noise
    min_samples_leaf=20,  # each final answer-group must have at least 20 real nights behind it
    random_state=42,    # makes the "randomness" reproducible - same result every run
    n_jobs=-1,           # use all CPU cores to build trees faster
)

print(f"Training on {len(X_train):,} rows, {X_train.shape[1]} features, 200 trees...")
start = time.time()
model.fit(X_train, y_train)
elapsed = time.time() - start
print(f"Done in {elapsed:.1f} seconds.")

joblib.dump(model, "data/processed/frost_model.joblib")
print("Saved trained model to data/processed/frost_model.joblib")
