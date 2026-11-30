import random
import pandas as pd
from faker import Faker

fake = Faker()
rows = []
for i in range(1, 501):
    rows.append({
        "order_id": 1000 + i,
        "customer_id": f"C{random.randint(1, 100):03d}",
        "product_id": f"P{random.randint(1, 50):03d}",
        "quantity": random.randint(1, 5),
        "unit_price": round(random.uniform(5, 200), 2),
        "order_date": fake.date_between(start_date="-90d", end_date="today").isoformat(),
        "country": fake.country_code(),
    })

df = pd.DataFrame(rows)

# Inject bad data on purpose
df.loc[5, "customer_id"] = None            # missing customer
df.loc[12, "unit_price"] = -10             # negative price
df.loc[20, "quantity"] = 0                 # invalid quantity
df.loc[30, "order_date"] = "not-a-date"    # bad date
df = pd.concat([df, df.iloc[[40]]])        # duplicate order

df.to_csv("data/orders_sample.csv", index=False)
print("Rows written:", len(df))