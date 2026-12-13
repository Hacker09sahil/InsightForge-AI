from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse.duckdb"

con = duckdb.connect(str(DB), read_only=True)

tables = [
    "mart_restaurant_performance",
    "mart_restaurant_risk",
    "mart_review_insights",
    "mart_daily_city_revenue",
    "mart_delivery_sla",
]

for table in tables:
    print(f"\n{'=' * 60}")
    print(f"TABLE: {table}")
    print("=" * 60)

    schema = con.execute(
        f"DESCRIBE SELECT * FROM {table}"
    ).fetchdf()

    print(schema[["column_name", "column_type"]].to_string(index=False))

con.close()