"""Split the training table by whole station, so the model is tested on places
it has never seen. The 3 test stations span low, medium and high elevation."""
import pandas as pd

TEST_STATIONS = ["USC00440551", "USR0000VCRA", "USC00441999"]  # Bedford, Craig Valley, Copper Hill

table = pd.read_csv("data/processed/training_table.csv")
is_test = table.STATION.isin(TEST_STATIONS)
table[~is_test].to_csv("data/processed/train_set.csv", index=False)
table[is_test].to_csv("data/processed/test_set.csv", index=False)
print(f"train: {(~is_test).sum():,} rows, test: {is_test.sum():,} rows")
