"""Quick comparison: same data, but Gradient Boosting instead of Random Forest.
Gradient Boosting builds trees one at a time, each one correcting the
mistakes of the ones before it, instead of building many independent
trees and averaging."""
import time
import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

X_train = pd.read_csv("data/processed/X_train.csv")
y_train = pd.read_csv("data/processed/y_train.csv").squeeze()
X_test = pd.read_csv("data/processed/X_test.csv")
y_test = pd.read_csv("data/processed/y_test.csv").squeeze()

model = GradientBoostingRegressor(
    n_estimators=300,
    max_depth=4,
    learning_rate=0.05,
    random_state=42,
)

print("Training Gradient Boosting model...")
start = time.time()
model.fit(X_train, y_train)
print(f"Done in {time.time() - start:.1f} seconds.")

predictions = model.predict(X_test)
gbm_mae = mean_absolute_error(y_test, predictions)
print(f"\nGradient Boosting test MAE: {gbm_mae:.2f} degrees C")
print("(Random Forest test MAE was: 1.93 degrees C, for comparison)")

joblib.dump(model, "data/processed/frost_model_gbm.joblib")
print("\nSaved to data/processed/frost_model_gbm.joblib")
