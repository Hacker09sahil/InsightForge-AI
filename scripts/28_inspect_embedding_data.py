from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

FILE = ROOT / "data/gold/review_labels_distinct.parquet"

con = duckdb.connect()

print("\nREVIEW EMBEDDING DATA INSPECTION")

schema = con.execute(
    "DESCRIBE SELECT * FROM read_parquet(?)",
    [str(FILE)]
).fetchdf()

print("\nCOLUMNS:")
print(schema[["column_name", "column_type"]].to_string(index=False))

count = con.execute(
    "SELECT COUNT(*) FROM read_parquet(?)",
    [str(FILE)]
).fetchone()[0]

print(f"\nTotal distinct comments: {count:,}")

sample = con.execute(
    "SELECT comment FROM read_parquet(?) LIMIT 5",
    [str(FILE)]
).fetchdf()

print("\nSAMPLE COMMENTS:")
print(sample.to_string(index=False))

con.close()