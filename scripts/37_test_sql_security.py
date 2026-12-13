
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/36_text_to_sql.py"

spec = importlib.util.spec_from_file_location(
    "text_to_sql",
    SCRIPT
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

validate_sql = module.validate_sql

tests = [
    (
        "Valid SELECT",
        "SELECT city FROM mart_restaurant_performance",
        True
    ),
    (
        "DELETE statement",
        "DELETE FROM mart_restaurant_performance",
        False
    ),
    (
        "DROP statement",
        "DROP TABLE mart_restaurant_performance",
        False
    ),
    (
        "Unauthorized table",
        "SELECT * FROM users",
        False
    ),
    (
        "Multiple statements",
        "SELECT city FROM mart_restaurant_performance; "
        "DROP TABLE mart_restaurant_performance",
        False
    ),
    (
        "External file access",
        "SELECT * FROM read_csv_auto('secret.csv')",
        False
    )
]

print("\nSQL SECURITY TESTS")

passed = 0

for name, query, should_pass in tests:
    try:
        validate_sql(query)
        actual_pass = True
    except Exception:
        actual_pass = False

    success = actual_pass == should_pass

    if success:
        passed += 1

    print(
        f"{'PASS' if success else 'FAIL'} | {name}"
    )

print(f"\nSecurity tests passed: {passed}/{len(tests)}")
