"""Step 3: turn the train/test CSVs into the X (features) / y (target)
shape scikit-learn expects. Converts the text land-cover column into
yes/no columns (one-hot encoding) instead of an arbitrary numeric code.
"""
import pandas as pd

FEATURE_COLS = ["elev_diff_m", "slope_deg", "aspect_deg", "dist_mi"]
TARGET_COL = "delta_c"

train = pd.read_csv("data/processed/train_set.csv")
test = pd.read_csv("data/processed/test_set.csv")

# one-hot encode land cover on the combined data so both sets get the same columns
combined = pd.concat([train.assign(_split="train"), test.assign(_split="test")])
landcover_dummies = pd.get_dummies(combined["nlcd_class"], prefix="lc")
combined = pd.concat([combined, landcover_dummies], axis=1)

feature_cols = FEATURE_COLS + list(landcover_dummies.columns)

train_final = combined[combined._split == "train"]
test_final = combined[combined._split == "test"]

X_train, y_train = train_final[feature_cols], train_final[TARGET_COL]
X_test, y_test = test_final[feature_cols], test_final[TARGET_COL]

print("Feature columns the model will actually see:")
print(feature_cols)
print(f"\nX_train shape: {X_train.shape}  (rows, columns)")
print(f"X_test shape:  {X_test.shape}")

print("\nFirst 3 rows of X_train, so you can see what the model looks at:")
print(X_train.head(3).to_string(index=False))

print("\nFirst 3 matching answers (y_train) it's trying to learn to predict:")
print(y_train.head(3).to_string(index=False))

X_train.to_csv("data/processed/X_train.csv", index=False)
X_test.to_csv("data/processed/X_test.csv", index=False)
y_train.to_csv("data/processed/y_train.csv", index=False)
y_test.to_csv("data/processed/y_test.csv", index=False)
print("\nSaved X_train, X_test, y_train, y_test to data/processed/")
