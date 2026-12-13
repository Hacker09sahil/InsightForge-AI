
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

REVIEWS = ROOT / "data/bronze/reviews.parquet"
LABELS = ROOT / "data/gold/review_labels_distinct.parquet"

con = duckdb.connect(":memory:")

reviews = str(REVIEWS).replace("\\", "/")
labels = str(LABELS).replace("\\", "/")

print("REVIEW SCHEMA")
print(con.execute(
    f"DESCRIBE SELECT * FROM read_parquet('{reviews}')"
).fetchdf().to_string(index=False))

print("\nDISTINCT LABEL SCHEMA")
print(con.execute(
    f"DESCRIBE SELECT * FROM read_parquet('{labels}')"
).fetchdf().to_string(index=False))

query = f"""
WITH review_texts AS (
    SELECT
        review_id,
        TRIM(comment) AS comment
    FROM read_parquet('{reviews}')
),
distinct_labels AS (
    SELECT
        TRIM(comment) AS comment,
        sentiment_label,
        topic
    FROM read_parquet('{labels}')
)
SELECT
    COUNT(*) AS total_reviews,
    COUNT(DISTINCT r.review_id) AS unique_review_ids,
    COUNT(l.comment) AS matched_reviews,
    COUNT(*) - COUNT(l.comment) AS unmatched_reviews,
    ROUND(
        100.0 * COUNT(l.comment) / COUNT(*), 2
    ) AS match_percentage
FROM review_texts r
LEFT JOIN distinct_labels l
    ON r.comment = l.comment
"""

print("\nLABEL COVERAGE AUDIT")
print(con.execute(query).fetchdf().to_string(index=False))

con.close()
