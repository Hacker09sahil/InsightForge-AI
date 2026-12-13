
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse.duckdb"

con = duckdb.connect(str(DB), read_only=True)

query = """
SELECT
    topic,
    SUM(topic_review_count) AS total_reviews,
    SUM(negative_reviews) AS negative_reviews,

    ROUND(
        100.0 * SUM(negative_reviews)
        / NULLIF(SUM(topic_review_count), 0),
        2
    ) AS negative_review_rate_pct

FROM mart_review_insights

GROUP BY topic
ORDER BY negative_review_rate_pct DESC
"""

result = con.execute(query).fetchdf()

print("\nNEGATIVE REVIEWS BY TOPIC")
print(result.to_string(index=False))

output = ROOT / "eval/results/topic_negative_insights.csv"
result.to_csv(output, index=False)

print(f"\nSaved: {output}")

con.close()
