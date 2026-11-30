import pandas as pd
from src.validate import validate_orders

df = pd.read_csv("data/orders_sample.csv", keep_default_na=False, na_values=[""])
valid, rejected = validate_orders(df)
print(len(valid), "valid;", len(rejected), "rejected")
print(rejected[["order_id", "reject_reason"]])