import pandas as pd
from src.validate import validate_orders


def row(**overrides):
    base = {
        "order_id": 1, "customer_id": "C001", "product_id": "P001",
        "quantity": 2, "unit_price": 10.0, "order_date": "2024-01-15", "country": "US",
    }
    base.update(overrides)
    return base


def run(*rows):
    return validate_orders(pd.DataFrame(list(rows)))


def test_clean_row_passes():
    valid, rejected = run(row())
    assert len(valid) == 1 and len(rejected) == 0


def test_missing_customer_is_rejected():
    valid, rejected = run(row(customer_id=None))
    assert len(rejected) == 1
    assert "missing customer_id" in rejected.iloc[0]["reject_reason"]


def test_negative_price_is_rejected():
    _, rejected = run(row(unit_price=-5))
    assert "invalid unit_price" in rejected.iloc[0]["reject_reason"]


def test_zero_quantity_is_rejected():
    _, rejected = run(row(quantity=0))
    assert "invalid quantity" in rejected.iloc[0]["reject_reason"]


def test_bad_date_is_rejected():
    _, rejected = run(row(order_date="not-a-date"))
    assert "invalid order_date" in rejected.iloc[0]["reject_reason"]


def test_duplicate_order_id_is_rejected():
    valid, rejected = run(row(), row())
    assert len(valid) == 1 and len(rejected) == 1
    assert "duplicate order_id" in rejected.iloc[0]["reject_reason"]

def test_bad_country_is_rejected():
    _, rejected = run(row(country="USA"))
    assert "invalid country" in rejected.iloc[0]["reject_reason"]


def test_missing_country_is_rejected():
    _, rejected = run(row(country=None))
    assert "invalid country" in rejected.iloc[0]["reject_reason"]