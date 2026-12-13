
from pathlib import Path
import duckdb
import time

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
BRONZE_DIR = ROOT / "data" / "bronze"
TEMP_DIR = ROOT / "data" / "tmp"

BRONZE_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(database=":memory:")

con.execute("SET memory_limit = '4GB'")
con.execute("SET threads = 4")
con.execute("SET preserve_insertion_order = false")
con.execute(
    f"SET temp_directory = '{TEMP_DIR.as_posix()}'"
)

csv_files = sorted(RAW_DIR.glob("*.csv"))

if len(csv_files) != 7:
    raise ValueError(
        f"Expected 7 CSV files, found {len(csv_files)}"
    )

print(f"Found {len(csv_files)} CSV files.")

successful = 0
failed = 0

for csv_file in csv_files:

    start = time.time()

    parquet_file = BRONZE_DIR / f"{csv_file.stem}.parquet"

    source = (
        csv_file.resolve()
        .as_posix()
        .replace("'", "''")
    )

    destination = (
        parquet_file.resolve()
        .as_posix()
        .replace("'", "''")
    )

    print("\n" + "=" * 60)
    print(f"Processing: {csv_file.name}")

    try:
        # Explicitly recognize the CSV header.
        relation = (
            f"read_csv_auto("
            f"'{source}', "
            f"header=true, "
            f"all_varchar=true, "
            f"sample_size=20000)"
        )

        # Preserve original columns except sensitive password.
        if csv_file.stem.lower() == "users":
            query = (
                f"SELECT * EXCLUDE (password) "
                f"FROM {relation}"
            )
        else:
            query = f"SELECT * FROM {relation}"

        # Convert into compressed Parquet.
        con.execute(f"""
            COPY ({query})
            TO '{destination}'
            (FORMAT PARQUET, COMPRESSION ZSTD)
        """)

        # Verify output
        result = con.execute(
            f"SELECT COUNT(*) "
            f"FROM read_parquet('{destination}')"
        ).fetchone()

        row_count = result[0]

        # Verify password exclusion
        if csv_file.stem.lower() == "users":
            columns = con.execute(
                f"DESCRIBE SELECT * "
                f"FROM read_parquet('{destination}')"
            ).fetchall()

            column_names = [
                str(column[0]).lower()
                for column in columns
            ]

            if "password" in column_names:
                raise RuntimeError(
                    "Password column found in Parquet!"
                )

        size_mb = (
            parquet_file.stat().st_size
            / (1024 * 1024)
        )

        elapsed = time.time() - start

        print(f"Rows: {row_count:,}")
        print(f"Parquet size: {size_mb:.2f} MB")
        print(f"Time: {elapsed:.2f} seconds")
        print("Status: SUCCESS")

        successful += 1

    except Exception as error:

        failed += 1

        print("Status: FAILED")
        print(f"Error: {error}")

    print("-" * 60)

con.close()

print("\nBRONZE CONVERSION SUMMARY")
print(f"Successful: {successful}")
print(f"Failed: {failed}")
print(f"Output: {BRONZE_DIR}")

if failed:
    raise RuntimeError(
        "Bronze conversion incomplete. Check errors above."
    )
