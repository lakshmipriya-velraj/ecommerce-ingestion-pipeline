import pandas as pd

REQUIRED_FIELDS = ["order_id", "customer_id", "product_id"]


def validate_orders(df: pd.DataFrame):
    """Split an orders DataFrame into (valid, rejected).

    Rejected rows get a 'reject_reason' column listing every rule they broke.
    """
    df = df.reset_index(drop=True)
    reasons = {i: [] for i in df.index}

    def flag(mask, reason):
        for i in df.index[mask.to_numpy()]:
            reasons[i].append(reason)

    for col in REQUIRED_FIELDS:
        missing = df[col].isna() | (df[col].astype(str).str.strip() == "")
        flag(missing, f"missing {col}")

    qty = pd.to_numeric(df["quantity"], errors="coerce")
    flag(qty.isna() | (qty <= 0) | (qty % 1 != 0), "invalid quantity")

    price = pd.to_numeric(df["unit_price"], errors="coerce")
    flag(price.isna() | (price <= 0), "invalid unit_price")

    dates = pd.to_datetime(df["order_date"], errors="coerce")
    flag(dates.isna() | (dates > pd.Timestamp.today()), "invalid order_date")

    flag(df.duplicated(subset="order_id", keep="first"), "duplicate order_id")

    country = df["country"].astype(str).str.strip()
    flag(df["country"].isna() | ~country.str.fullmatch(r"[A-Za-z]{2}"), "invalid country")
    
    is_bad = pd.Series([len(reasons[i]) > 0 for i in df.index], index=df.index)

    rejected = df[is_bad].copy()
    rejected["reject_reason"] = [", ".join(reasons[i]) for i in rejected.index]
    valid = df[~is_bad].copy()
    return valid, rejected