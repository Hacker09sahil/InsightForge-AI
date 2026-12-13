
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse.duckdb"

con = duckdb.connect(str(DB), read_only=True)

tables = [
    "fct_reviews",
    "fct_orders",
    "dim_restaurants",
    "mart_restaurant_performance",
    "mart_delivery_sla"
]

for table in tables:
    print("\n" + "=" * 55)
    print(f"TABLE: {table}")
    print("=" * 55)

    try:
        result = con.execute(
            f"DESCRIBE SELECT * FROM {table}"
        ).fetchdf()
        print(result[["column_name", "column_type"]].to_string(index=False))
    except Exception as e:
        print(f"Could not inspect {table}: {e}")

con.close()
