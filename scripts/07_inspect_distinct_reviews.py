
from pathlib import Path
import duckdb

root = Path(__file__).resolve().parents[1]
db_path = root / "warehouse.duckdb"

con = duckdb.connect(str(db_path), read_only=True)

query = """
WITH comment_groups AS (
    SELECT
        comment,
        COUNT(*) AS occurrence_count,
        COUNT(DISTINCT rating) AS distinct_ratings,
        MIN(rating) AS min_rating,
        MAX(rating) AS max_rating,
        COUNT(DISTINCT restaurant_city) AS city_count
    FROM fct_reviews
    WHERE comment IS NOT NULL
      AND TRIM(comment) <> ''
    GROUP BY comment
)
SELECT
    COUNT(*) AS distinct_comments,
    SUM(occurrence_count) AS total_reviews,
    COUNT(*) FILTER (
        WHERE distinct_ratings > 1
    ) AS comments_with_conflicting_ratings,
    SUM(occurrence_count) FILTER (
        WHERE distinct_ratings > 1
    ) AS reviews_with_conflicting_ratings
FROM comment_groups
"""

print("DISTINCT REVIEW SUMMARY")
print(con.execute(query).fetchall())

print("\nEXAMPLE COMMENTS WITH DIFFERENT RATINGS")

examples = """
SELECT
    comment,
    COUNT(*) AS occurrences,
    COUNT(DISTINCT rating) AS rating_variations,
    MIN(rating) AS min_rating,
    MAX(rating) AS max_rating
FROM fct_reviews
GROUP BY comment
HAVING COUNT(DISTINCT rating) > 1
ORDER BY occurrences DESC
LIMIT 10
"""

for row in con.execute(examples).fetchall():
    print(row)

con.close()
