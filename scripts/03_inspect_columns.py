
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

con = duckdb.connect(database=":memory:")
con.execute("SET memory_limit = '2GB'")
con.execute("SET threads = 2")

files = ["food.csv", "restaurant.csv", "users.csv"]

for filename in files:

    path = (RAW / filename).resolve().as_posix()
    path = path.replace("'", "''")

    query = f"read_csv_auto('{path}', sample_size=20000)"

    print("\n" + "=" * 70)
    print(f"FILE: {filename}")

    # Inspect actual schema
    schema = con.execute(
        f"DESCRIBE SELECT * FROM {query}"
    ).fetchall()

    print("\nCOLUMN NAMES AND TYPES:")

    for column in schema:
        print(f"{column[0]:35} {column[1]}")

    # Inspect first five records
    print("\nFIRST 5 RECORDS:")

    result = con.execute(
        f"SELECT * FROM {query} LIMIT 5"
    ).fetchall()

    for row in result:
        print(row)

con.close()

print("\nINSPECTION COMPLETED")
