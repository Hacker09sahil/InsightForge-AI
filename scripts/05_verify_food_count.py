
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

raw = (ROOT / "data/raw/food.csv").as_posix()
bronze = (ROOT / "data/bronze/food.parquet").as_posix()

con = duckdb.connect()

raw_count = con.execute(
    f"SELECT COUNT(*) FROM read_csv_auto('{raw}', header=true)"
).fetchone()[0]

bronze_count = con.execute(
    f"SELECT COUNT(*) FROM read_parquet('{bronze}')"
).fetchone()[0]

print("Food CSV data rows:", raw_count)
print("Food Parquet rows:", bronze_count)
print("Counts match:", raw_count == bronze_count)

con.close()
