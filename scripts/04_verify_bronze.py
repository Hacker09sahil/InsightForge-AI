
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
BRONZE = ROOT / "data" / "bronze"

con = duckdb.connect()

files = sorted(BRONZE.glob("*.parquet"))

print(f"Parquet files found: {len(files)}")

for file in files:
    path = file.as_posix().replace("'", "''")

    columns = con.execute(
        f"DESCRIBE SELECT * FROM read_parquet('{path}')"
    ).fetchall()

    rows = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{path}')"
    ).fetchone()[0]

    names = [col[0] for col in columns]

    print(f"\n{file.name}")
    print(f"Rows: {rows:,}")
    print(f"Columns: {names}")

    if file.stem.lower() == "users":
        assert "password" not in [n.lower() for n in names]
        print("PASSWORD CHECK: PASSED")

assert len(files) == 7, "Expected seven Parquet files"

print("\nBRONZE VERIFICATION PASSED")

con.close()
