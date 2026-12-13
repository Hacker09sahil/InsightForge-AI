from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse.duckdb"

con = duckdb.connect(str(DB), read_only=True)

query = """
SELECT
    city,
    COUNT(*) AS restaurants,
    ROUND(AVG(restaurant_risk_score), 4) AS avg_risk_score,
    ROUND(AVG(negative_review_rate_pct), 2) AS avg_negative_review_rate_pct,
    ROUND(AVG(cancellation_rate_pct), 2) AS avg_cancellation_rate_pct,
    ROUND(AVG(p90_delivery_minutes), 2) AS avg_p90_delivery_minutes
FROM mart_restaurant_risk
GROUP BY city
HAVING COUNT(*) >= 30
ORDER BY avg_risk_score DESC
LIMIT 20
"""

result = con.execute(query).fetchdf()

print("\nTOP 20 CITIES BY AVERAGE RESTAURANT RISK")
print(result.to_string(index=False))

output = ROOT / "eval/results/city_risk_insights.csv"
result.to_csv(output, index=False)

print(f"\nSaved: {output}")

con.close()