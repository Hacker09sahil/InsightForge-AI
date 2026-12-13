
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

REVIEWS = ROOT / "data/bronze/reviews.parquet"
LABELS = ROOT / "data/gold/review_labels_distinct.parquet"
OUTPUT = ROOT / "data/gold/review_labels.parquet"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(":memory:")

reviews = REVIEWS.as_posix()
labels = LABELS.as_posix()
output = OUTPUT.as_posix()

query = f"""
COPY (
    SELECT
        r.review_id,
        l.sentiment_label AS sentiment,
        l.sentiment_score,
        l.topic,
        l.key_issue,
        l.model_version
    FROM read_parquet('{reviews}') r
    INNER JOIN read_parquet('{labels}') l
        ON TRIM(r.comment) = TRIM(l.comment)
) TO '{output}'
(FORMAT PARQUET, COMPRESSION ZSTD)
"""

print("Building review-level labels...")
con.execute(query)

result = con.execute(f"""
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT review_id) AS unique_reviews,
    COUNT(*) FILTER (WHERE sentiment IS NULL) AS missing_sentiment,
    COUNT(*) FILTER (WHERE topic IS NULL) AS missing_topic
FROM read_parquet('{output}')
""").fetchdf()

print("\nFINAL VALIDATION")
print(result.to_string(index=False))

print("\nSENTIMENT DISTRIBUTION")
print(con.execute(f"""
SELECT sentiment, COUNT(*) AS review_count
FROM read_parquet('{output}')
GROUP BY sentiment
ORDER BY review_count DESC
""").fetchdf().to_string(index=False))

print("\nTOPIC DISTRIBUTION")
print(con.execute(f"""
SELECT topic, COUNT(*) AS review_count
FROM read_parquet('{output}')
GROUP BY topic
ORDER BY review_count DESC
""").fetchdf().to_string(index=False))

assert result.iloc[0]["total_rows"] == 300000
assert result.iloc[0]["unique_reviews"] == 300000
assert result.iloc[0]["missing_sentiment"] == 0
assert result.iloc[0]["missing_topic"] == 0

print(f"\nSUCCESS: {OUTPUT}")
con.close()
