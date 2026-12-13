
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "warehouse.duckdb"
OUTPUT = ROOT / "data" / "gold" / "sample_reviews.parquet"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(DB_PATH))

query = """
SELECT
    ROW_NUMBER() OVER (ORDER BY comment) AS comment_id,
    comment,
    COUNT(*) AS occurrence_count,
    COUNT(DISTINCT rating) AS distinct_rating_count,
    MIN(rating) AS min_rating,
    MAX(rating) AS max_rating,
    STRING_AGG(
        DISTINCT CAST(rating AS VARCHAR),
        ', ' ORDER BY CAST(rating AS VARCHAR)
    ) AS observed_ratings,
    COUNT(DISTINCT restaurant_city) AS city_count,
    COUNT(DISTINCT cuisine) AS cuisine_count
FROM fct_reviews
WHERE comment IS NOT NULL
  AND TRIM(comment) <> ''
GROUP BY comment
"""

con.execute(f"""
COPY ({query})
TO '{OUTPUT.as_posix()}'
(FORMAT PARQUET, COMPRESSION ZSTD)
""")

result = con.execute(f"""
    SELECT
        COUNT(*) AS unique_comments,
        SUM(occurrence_count) AS represented_reviews,
        SUM(occurrence_count) FILTER (
            WHERE distinct_rating_count > 1
        ) AS reviews_with_rating_variation
    FROM read_parquet('{OUTPUT.as_posix()}')
""").fetchone()

print("REVIEW SAMPLE CREATED")
print("Output:", OUTPUT)
print("Unique comments:", result[0])
print("Represented reviews:", result[1])
print("Reviews with rating variation:", result[2])

con.close()
