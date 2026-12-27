import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from load_data import build_tables, categorise, clean, save
from run_queries import run

COLUMNS = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
ROWS = [
    [1001, "10001", "RED MUG", 10, "2011-01-05", 2.0, 1, "United Kingdom"],
    [1001, "10001", "RED MUG", 10, "2011-01-05", 2.0, 1, "United Kingdom"],  # exact duplicate
    [1002, "10002a", "TOTE BAG", 5, "2011-02-05", 4.0, 2, "France"],
    [1003, "10002A", "TOTE BAG", 5, "2011-02-06", 4.0, None, "France"],  # guest
    ["C1004", "10001", "RED MUG", -5, "2011-02-07", 2.0, 1, "United Kingdom"],  # cancellation
    [1005, "POST", "POSTAGE", 1, "2011-02-08", 18.0, 2, "France"],  # not a product
    [1006, "10001", "damaged", -3, "2011-02-09", 0.0, None, "United Kingdom"],  # stock write-off
]


@pytest.fixture
def shop():
    raw = pd.DataFrame(ROWS, columns=COLUMNS)
    raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"])
    connection = sqlite3.connect(":memory:")
    save(build_tables(clean(raw)), connection)
    yield connection
    connection.close()


def query(name, connection):
    return run(next((ROOT / "queries").glob(f"{name}*.sql")), connection)


def test_cleaning_keeps_only_real_sales(shop):
    assert shop.execute("SELECT COUNT(*) FROM order_items").fetchone()[0] == 4
    assert shop.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 2


def test_guest_orders_are_kept(shop):
    assert shop.execute("SELECT COUNT(*) FROM orders WHERE customer_id IS NULL").fetchone()[0] == 1


def test_foreign_keys_hold_and_are_enforced(shop):
    assert shop.execute("PRAGMA foreign_key_check").fetchall() == []
    with pytest.raises(sqlite3.IntegrityError):
        shop.execute("INSERT INTO order_items VALUES (99, 'missing', '10001', 1, 1.0)")


def test_monthly_revenue_is_net_of_cancellations(shop):
    result = query("01", shop)
    assert result["revenue"].tolist() == [20, 30]
    assert result["orders"].tolist() == [1, 2]
    assert result["growth_pct"].iloc[1] == 50


def test_cancellations(shop):
    assert query("08", shop).iloc[0].tolist() == [60, 10, 50, 16.7]


def test_category_shares_add_up(shop):
    assert query("03", shop)["share_pct"].sum() == pytest.approx(100, abs=0.2)


def test_fully_refunded_customer_is_not_worth_winning_back(shop):
    shop.executescript("""
        INSERT INTO customers VALUES (9, 'France');
        INSERT INTO orders VALUES ('1', 9, '2010-01-01', 'France', 0), ('C1', 9, '2010-01-02', 'France', 1);
        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        VALUES ('1', '10001', 1000, 9.0), ('C1', '10001', -1000, 9.0);
    """)
    assert 9 not in query("07", shop)["customer_id"].tolist()


def test_every_query_runs(shop):
    for path in (ROOT / "queries").glob("*.sql"):
        run(path, shop)


def test_categorise():
    assert categorise("CHRISTMAS GIFT BAG") == "Christmas"
    assert categorise("Lunch bag red") == "Bags"
    assert categorise("SOMETHING ELSE") == "Other"
    assert categorise("RED RETROSPOT DESIGN") == "Other"
    assert categorise("METAL SIGN") == "Home decor"
