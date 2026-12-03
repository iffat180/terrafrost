"""Step 5: score the trained model on the 3 hidden test stations,
and compare against a naive 'no adjustment' baseline."""
import joblib
import pandas as pd
from sklearn.metrics import mean_absolute_error

model = joblib.load("data/processed/frost_model.joblib")
X_test = pd.read_csv("data/processed/X_test.csv")
y_test = pd.read_csv("data/processed/y_test.csv").squeeze()

# also load the raw test_set.csv so we can break results down per station
raw_test = pd.read_csv("data/processed/test_set.csv")

predictions = model.predict(X_test)
naive_baseline = pd.Series(0, index=y_test.index)  # "assume no difference from the airport"

model_mae = mean_absolute_error(y_test, predictions)
baseline_mae = mean_absolute_error(y_test, naive_baseline)

print(f"Naive baseline MAE (assume zero difference from airport): {baseline_mae:.2f} degrees C")
print(f"Our model's MAE:                                          {model_mae:.2f} degrees C")
improvement = (1 - model_mae / baseline_mae) * 100
print(f"\nThe model is {improvement:.0f}% more accurate than doing nothing.\n")

raw_test = raw_test.reset_index(drop=True)
raw_test["prediction"] = predictions
raw_test["error"] = (raw_test["prediction"] - raw_test["delta_c"]).abs()

print("Accuracy broken down per hidden station:")
per_station = raw_test.groupby("name").agg(
    actual_avg_delta=("delta_c", "mean"),
    predicted_avg_delta=("prediction", "mean"),
    mae=("error", "mean"),
    nights=("error", "count"),
)
print(per_station.to_string())
