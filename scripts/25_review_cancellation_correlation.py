from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse.duckdb"

con = duckdb.connect(str(DB), read_only=True)

query = """
SELECT
    restaurant_id,
    restaurant_name,
    city,
    total_orders,
    negative_review_rate_pct,
    cancellation_rate_pct
FROM mart_restaurant_risk
WHERE total_reviews > 0
  AND total_orders >= 30
  AND negative_review_rate_pct IS NOT NULL
  AND cancellation_rate_pct IS NOT NULL
"""

df = con.execute(query).fetchdf()
con.close()

pearson = df["negative_review_rate_pct"].corr(
    df["cancellation_rate_pct"],
    method="pearson"
)

spearman = df["negative_review_rate_pct"].corr(
    df["cancellation_rate_pct"],
    method="spearman"
)

print("\nREVIEW-CANCELLATION CORRELATION")
print(f"Restaurants analysed: {len(df):,}")
print(f"Pearson correlation:  {pearson:.4f}")
print(f"Spearman correlation: {spearman:.4f}")

output = ROOT / "eval/results/review_cancellation_correlation.csv"

df.to_csv(output, index=False)

print(f"\nSaved: {output}")