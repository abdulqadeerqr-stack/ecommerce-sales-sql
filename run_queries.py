"""Run every query in queries/ and print the results."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def run(path, connection):
    return pd.read_sql_query(path.read_text(), connection)


if __name__ == "__main__":
    database = HERE / "shop.db"
    if not database.exists():
        sys.exit("shop.db not found. Run python load_data.py first.")
    connection = sqlite3.connect(database)
    for path in sorted((HERE / "queries").glob("*.sql")):
        print(f"\n{path.stem}")
        print(run(path, connection).to_string(index=False))
    connection.close()
