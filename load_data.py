"""Download the UCI Online Retail data, clean it and load it into SQLite."""
import io
import re
import sqlite3
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
HERE = Path(__file__).parent
EXCEL = HERE / "data" / "Online Retail.xlsx"
DATABASE = HERE / "shop.db"

# The data has no category column, so the first matching word in the name decides it.
CATEGORIES = {
    "Christmas": ["CHRISTMAS", "ADVENT", "REINDEER", "SNOWFLAKE"],
    "Bags": ["BAG", "HANDBAG", "SHOPPER", "PURSE"],
    "Kitchen & dining": ["MUG", "CUP", "CAKE", "BOWL", "PLATE", "TEA", "LUNCH", "BOTTLE", "KITCHEN", "BAKING", "JAR"],
    "Lighting & candles": ["LIGHT", "LAMP", "CANDLE", "LANTERN"],
    "Stationery & cards": ["CARD", "PAPER", "PENCIL", r"PENS?\b", "NOTEBOOK", "WRAP", "STICKER", "TAPE"],
    "Party & toys": ["PARTY", "BUNTING", "GAME", "TOY", "DOLL", "BALLOON", "PLAYING"],
    "Home decor": ["SIGN", "FRAME", "CLOCK", "HEART", "CUSHION", "HOOK", "DOORMAT", "DRAWER", "CABINET", "MIRROR"],
}


def download():
    if not EXCEL.exists():
        print("Downloading the dataset (23 MB)...")
        with urllib.request.urlopen(URL, timeout=120) as response:
            zipfile.ZipFile(io.BytesIO(response.read())).extractall(EXCEL.parent)


def categorise(name):
    for category, words in CATEGORIES.items():
        # \b stops SIGN from matching DESIGN.
        if re.search(r"\b(" + "|".join(words) + ")", name.upper()):
            return category
    return "Other"


def most_common(values):
    return values.mode().iloc[0]


def clean(raw):
    df = raw.rename(columns={
        "InvoiceNo": "order_id", "StockCode": "product_id", "Description": "name",
        "Quantity": "quantity", "InvoiceDate": "order_date", "UnitPrice": "unit_price",
        "CustomerID": "customer_id", "Country": "country",
    }).drop_duplicates()
    df["order_id"] = df["order_id"].astype(str)
    df["product_id"] = df["product_id"].astype(str).str.upper()
    # Real products start with five digits. This removes postage, fees and manual adjustments.
    is_product = df["product_id"].str.match(r"\d{5}")
    df = df[is_product & (df["unit_price"] > 0) & (df["quantity"] != 0)].copy()
    df["name"] = df["name"].str.strip()
    df["customer_id"] = df["customer_id"].astype("Int64")
    return df


def build_tables(df):
    customers = df.dropna(subset=["customer_id"]).groupby("customer_id", as_index=False)["country"].agg(most_common)
    products = df.groupby("product_id", as_index=False)["name"].agg(most_common)
    products["category"] = products["name"].map(categorise)
    # A few invoices span two minutes, so keep the earliest time.
    orders = df.groupby("order_id", as_index=False).agg(
        customer_id=("customer_id", "first"), order_date=("order_date", "min"), country=("country", "first"))
    orders["order_date"] = orders["order_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
    orders["is_cancelled"] = orders["order_id"].str.startswith("C").astype(int)
    items = df[["order_id", "product_id", "quantity", "unit_price"]]
    return {"customers": customers, "products": products, "orders": orders, "order_items": items}


def save(tables, connection):
    connection.executescript((HERE / "schema.sql").read_text())
    for name, table in tables.items():
        table.to_sql(name, connection, if_exists="append", index=False)
    connection.commit()


if __name__ == "__main__":
    download()
    tables = build_tables(clean(pd.read_excel(EXCEL)))
    connection = sqlite3.connect(DATABASE)
    save(tables, connection)
    connection.close()
    for name, table in tables.items():
        print(f"{name}: {len(table):,} rows")
