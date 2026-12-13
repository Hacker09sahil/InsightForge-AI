from pathlib import Path
import duckdb

root = Path(__file__).resolve().parents[1]
con = duckdb.connect()

for file in sorted((root / "data" / "bronze").glob("*.parquet")):
    path = file.as_posix().replace("'", "''")
    print(f"\n--- {file.name} ---")
    print(con.execute(
        f"DESCRIBE SELECT * FROM read_parquet('{path}')"
    ).fetchall())