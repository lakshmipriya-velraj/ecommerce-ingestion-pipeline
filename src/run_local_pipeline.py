import pandas as pd

from src.load import load_orders
from src.validate import validate_orders

df = pd.read_csv("data/orders_sample.csv", keep_default_na=False, na_values=[""])
valid, rejected = validate_orders(df)
loaded = load_orders(valid, source_file="orders_sample.csv")
print(f"{loaded} rows loaded, {len(rejected)} rejected")