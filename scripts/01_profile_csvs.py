
from pathlib import Path
import duckdb
import time

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DOCS_DIR = PROJECT_ROOT / "docs"
TEMP_DIR = PROJECT_ROOT / "data" / "tmp"
OUTPUT_FILE = DOCS_DIR / "schema.md"

# Create required directories
DOCS_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# DuckDB configuration
con = duckdb.connect(database=":memory:")
con.execute("SET memory_limit = '4GB'")
con.execute("SET threads = 4")
con.execute(f"SET temp_directory = '{TEMP_DIR.as_posix()}'")

csv_files = sorted(RAW_DIR.glob("*.csv"))

if not csv_files:
    raise FileNotFoundError(f"No CSV files found in {RAW_DIR}")

print(f"Found {len(csv_files)} CSV files.")
print("=" * 65)

report = [
    "# ReviewLens - Verified Dataset Schema",
    "",
    "Automatically generated using DuckDB.",
    "",
    "| File | Rows | Size (MB) |",
    "|---|---:|---:|"
]

successful = 0
failed = 0

for csv_file in csv_files:
    start = time.time()

    print(f"\nProfiling: {csv_file.name}")

    # Safely format the file path for SQL
    file_path = csv_file.resolve().as_posix().replace("'", "''")
    query = f"read_csv_auto('{file_path}', sample_size=20000)"

    try:
        # Get actual column names and inferred types
        schema = con.execute(
            f"DESCRIBE SELECT * FROM {query}"
        ).fetchall()

        # Count every row
        row_count = con.execute(
            f"SELECT COUNT(*) FROM {query}"
        ).fetchone()[0]

        size_mb = csv_file.stat().st_size / (1024 * 1024)
        elapsed = time.time() - start

        print(f"Rows: {row_count:,}")
        print(f"Columns: {len(schema)}")
        print(f"Time: {elapsed:.2f} seconds")

        report.extend([
            "",
            f"## {csv_file.name}",
            "",
            f"- Rows: {row_count:,}",
            f"- Columns: {len(schema)}",
            f"- Size: {size_mb:.2f} MB",
            "",
            "| Column name | Inferred data type |",
            "|---|---|"
        ])

        for column in schema:
            column_name = str(column[0]).replace("|", "\\|")
            data_type = str(column[1]).replace("|", "\\|")
            report.append(f"| {column_name} | {data_type} |")

        successful += 1

    except Exception as error:
        failed += 1
        print(f"ERROR: {error}")

        report.extend([
            "",
            f"## {csv_file.name}",
            "",
            f"**PROFILING FAILED:** `{error}`",
            ""
        ])

    print("-" * 65)

# Save schema documentation
OUTPUT_FILE.write_text(
    "\n".join(report),
    encoding="utf-8"
)

con.close()

print("\n" + "=" * 65)
print("PROFILING COMPLETED")
print(f"Successful files: {successful}")
print(f"Failed files: {failed}")
print(f"Schema saved to: {OUTPUT_FILE}")
print("=" * 65)
