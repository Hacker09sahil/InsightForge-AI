
import hashlib
import json
import os
import sqlite3
from pathlib import Path

import duckdb
import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=True)

MODEL = os.getenv("GROQ_MODEL")
SAMPLE = ROOT / "data/gold/sample_reviews.parquet"
CACHE = ROOT / "data/gold/review_labels_cache.sqlite"
OUTPUT = ROOT / "data/gold/review_labels_distinct.parquet"

SYSTEM_PROMPT = """
You classify customer reviews for a food delivery app.
Classify sentiment from review text only. Do not infer sentiment from ratings.
Return:
- sentiment_label: positive, negative, or neutral
- sentiment_score: number from -1.0 to 1.0
- topic: food_quality, delivery, packaging, pricing, service, app, or other
- key_issue: six words or fewer, or null if there is no issue
Return only the requested JSON.
"""

prompt_hash = hashlib.sha256(
    SYSTEM_PROMPT.encode()
).hexdigest()


def text_hash(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


# Read distinct comments and their occurrence counts
con = duckdb.connect()
sample_df = con.execute(
    "SELECT * FROM read_parquet(?) ORDER BY comment_id",
    [str(SAMPLE)]
).fetchdf()
con.close()

# Read matching cached classifications
with sqlite3.connect(CACHE) as db:
    cached_rows = db.execute(
        """
        SELECT text_hash, result_json
        FROM review_cache
        WHERE prompt_hash = ? AND model = ?
        """,
        (prompt_hash, MODEL)
    ).fetchall()

cache_map = {
    key: json.loads(result)
    for key, result in cached_rows
}

# Attach labels to every distinct comment
labels = []

for _, row in sample_df.iterrows():
    key = text_hash(row["comment"])

    if key not in cache_map:
        raise ValueError(
            f"Missing cached classification for comment_id "
            f"{row['comment_id']}"
        )

    result = cache_map[key]

    labels.append({
        "comment_id": row["comment_id"],
        "comment": row["comment"],
        "occurrence_count": row["occurrence_count"],
        "sentiment_label": result["sentiment_label"],
        "sentiment_score": result["sentiment_score"],
        "topic": result["topic"],
        "key_issue": result["key_issue"],
        "model_version": MODEL,
        "prompt_hash": prompt_hash
    })

labels_df = pd.DataFrame(labels)

# Export using DuckDB
con = duckdb.connect()
con.register("labels_df", labels_df)

con.execute(
    """
    COPY (
        SELECT * FROM labels_df
        ORDER BY comment_id
    )
    TO ?
    (FORMAT PARQUET, COMPRESSION ZSTD)
    """,
    [str(OUTPUT)]
)

# Verify exported file
verification = con.execute(
    """
    SELECT
        COUNT(*) AS distinct_comments,
        SUM(occurrence_count) AS represented_reviews,
        COUNT(DISTINCT comment_id) AS unique_ids
    FROM read_parquet(?)
    """,
    [str(OUTPUT)]
).fetchone()

con.close()

print("EXPORT COMPLETE")
print("Output:", OUTPUT)
print("Distinct comments:", verification[0])
print("Represented reviews:", verification[1])
print("Unique comment IDs:", verification[2])
print("Cache entries for current model/prompt:", len(cache_map))

assert verification[0] == 294
assert verification[1] == 300000
assert verification[2] == 294
