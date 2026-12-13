
import os
import re
from pathlib import Path
from urllib import response

import duckdb
import sqlglot
from sqlglot import exp
from dotenv import load_dotenv
from groq import Groq

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse.duckdb"

load_dotenv(ROOT / ".env")

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

ALLOWED_TABLES = {
    "mart_restaurant_performance",
    "mart_restaurant_risk",
    "mart_review_insights",
    "mart_daily_city_revenue",
    "mart_delivery_sla",
}

SCHEMA = """
1. mart_restaurant_performance
   restaurant_id, restaurant_name, city, cuisine,
   total_orders, total_revenue, average_order_value,
   total_reviews, average_rating

2. mart_restaurant_risk
   restaurant_id, restaurant_name, city, cuisine,
   total_orders, cancelled_orders, cancellation_rate_pct,
   p90_delivery_minutes, total_reviews, negative_reviews,
   negative_review_rate_pct, negative_z, cancellation_z,
   delivery_z, restaurant_risk_score

3. mart_review_insights
   restaurant_city, cuisine, topic, total_reviews,
   total_negative_reviews, topic_review_count,
   negative_reviews, negative_review_rate_pct,
   topic_share_pct, average_rating

4. mart_daily_city_revenue
   order_date, restaurant_city, total_orders,
   delivered_orders, cancelled_orders, gmv,
   average_order_value, cancellation_rate_pct

5. mart_delivery_sla
   restaurant_city, order_hour, delivered_orders,
   p50_delivery_minutes, p90_delivery_minutes,
   average_delivery_minutes
"""

client = Groq(api_key=os.environ["GROQ_API_KEY"])


def generate_sql(question):
    prompt = f"""
You are a DuckDB SQL analyst.

Generate one SQL query answering the user's question.

Available warehouse schema:
{SCHEMA}

STRICT RULES:
- Generate SELECT statements only.
- Use only the five listed tables.
- Never use INSERT, UPDATE, DELETE, DROP, CREATE,
  ALTER, COPY, ATTACH, or DETACH.
- Do not use external files or table functions.
- Use actual column names from the schema.
- Add LIMIT 100 unless the query is an aggregate.
- Every selected column must either appear in GROUP BY or use an aggregate function.
- For average delivery time by hour, use AVG(average_delivery_minutes) and GROUP BY order_hour.
- Never select a non-aggregated column that is missing from GROUP BY.
- Return SQL only, without Markdown fences or explanations.

User question:
{question}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_completion_tokens=1500
    )

    if not response.choices:
        raise ValueError("Groq returned no response choices.")

    message = response.choices[0].message
    content = message.content

    if not content or not content.strip():
        raise ValueError(
            f"Groq returned an empty SQL response. "
            f"Finish reason: {response.choices[0].finish_reason}"
        )

    return content.strip()


def validate_sql(raw_sql):
    # Remove optional Markdown fences
    sql = re.sub(r"^```(?:sql)?\s*", "", raw_sql.strip(),
                 flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql)
    if not sql.strip():
        raise ValueError("Empty SQL response. Please regenerate the query.")

    # Reject multiple statements
    statements = sqlglot.parse(sql, read="duckdb")

    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Only one SQL statement is allowed.")

    tree = statements[0]

    # Only SELECT queries are permitted
    if not isinstance(tree, exp.Query):
        raise ValueError("Only SELECT queries are permitted.")

    # Reject commands and non-SELECT operations
    forbidden = (
        exp.Insert, exp.Update, exp.Delete, exp.Drop,
        exp.Create, exp.Alter, exp.Command, exp.Copy,
        exp.Merge, exp.Transaction
    )

    for node in tree.walk():
        if isinstance(node, forbidden):
            raise ValueError("Forbidden SQL operation detected.")

    # Validate all referenced tables
    tables = tree.find_all(exp.Table)

    if not tables:
        raise ValueError("Query must reference an approved table.")

        # Identify CTE names
    cte_names = {
        cte.alias_or_name.lower()
        for cte in tree.find_all(exp.CTE)
    }

    # Validate physical tables and allow CTE references
    for table in tables:
        if not isinstance(table.this, exp.Identifier):
            raise ValueError("Table functions are not permitted.")

        if table.db or table.catalog:
            raise ValueError("Schema-qualified tables are not permitted.")

        table_name = table.name.lower()

        if table_name in cte_names:
            continue

        if table_name not in ALLOWED_TABLES:
            raise ValueError(
                f"Unauthorized table: {table.name}"
            )

    # Add a result limit
    if not tree.args.get("limit"):
        tree = tree.limit(100)

    return tree.sql(dialect="duckdb")


def execute_sql(sql):
    con = duckdb.connect(str(DB), read_only=True)

    try:
        # Check query validity before execution
        con.execute("EXPLAIN " + sql)

        result = con.execute(sql).fetchdf()
        return result

    finally:
        con.close()


if __name__ == "__main__":
    question = (
        "Which are the top 10 restaurants "
        "with the highest cancellation rates?"
    )

    print("\nREVIEWLENS TEXT-TO-SQL")
    print("Question:", question)

    generated_sql = generate_sql(question)

    print("\nGENERATED SQL:")
    print(generated_sql)

    safe_sql = validate_sql(generated_sql)

    print("\nVALIDATED SQL:")
    print(safe_sql)

    result = execute_sql(safe_sql)

    print("\nQUERY RESULTS:")
    print(result.to_string(index=False))

    print("\nRows returned:", len(result))
