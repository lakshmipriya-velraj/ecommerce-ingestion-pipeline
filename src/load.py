import pandas as pd

from src.db import get_connection

FACT_SQL = """
INSERT INTO fact_orders
    (order_id, customer_key, product_key, country_key, date_key,
     quantity, unit_price, source_file)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
    customer_key = VALUES(customer_key),
    product_key  = VALUES(product_key),
    country_key  = VALUES(country_key),
    date_key     = VALUES(date_key),
    quantity     = VALUES(quantity),
    unit_price   = VALUES(unit_price),
    source_file  = VALUES(source_file)
"""


def _upsert_dimension(cursor, table, id_col, key_col, values):
    """Insert any new business IDs, then return {business_id: surrogate_key}."""
    unique_values = [(v,) for v in sorted(set(values))]
    cursor.executemany(
        f"INSERT INTO {table} ({id_col}) VALUES (%s) "
        f"ON DUPLICATE KEY UPDATE {id_col} = {id_col}",
        unique_values,
    )
    cursor.execute(f"SELECT {id_col}, {key_col} FROM {table}")
    return dict(cursor.fetchall())


def load_orders(valid: pd.DataFrame, source_file: str) -> int:
    """Load validated orders into the star schema. Safe to run repeatedly."""
    if valid.empty:
        return 0

    df = valid.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["date_key"] = df["order_date"].dt.strftime("%Y%m%d").astype(int)

    conn = get_connection()
    try:
        cursor = conn.cursor()
        customers = _upsert_dimension(
            cursor, "dim_customer", "customer_id", "customer_key", df["customer_id"])
        products = _upsert_dimension(
            cursor, "dim_product", "product_id", "product_key", df["product_id"])
        countries = _upsert_dimension(
            cursor, "dim_country", "country_code", "country_key", df["country"])

        rows = [
            (
                int(r.order_id),
                customers[r.customer_id],
                products[r.product_id],
                countries[r.country],
                int(r.date_key),
                int(r.quantity),
                round(float(r.unit_price), 2),
                source_file,
            )
            for r in df.itertuples(index=False)
        ]
        cursor.executemany(FACT_SQL, rows)
        conn.commit()
        return len(rows)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()