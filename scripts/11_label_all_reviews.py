
import os
import json
import time
import sqlite3
import hashlib
from pathlib import Path

import duckdb
from dotenv import load_dotenv
from groq import Groq, RateLimitError, APIConnectionError, InternalServerError

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=True)

MODEL = os.getenv("GROQ_MODEL")
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY or not MODEL:
    raise ValueError("Missing GROQ_API_KEY or GROQ_MODEL in .env")

SAMPLE = ROOT / "data/gold/sample_reviews.parquet"
CACHE = ROOT / "data/gold/review_labels_cache.sqlite"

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

SCHEMA = {
    "type": "object",
    "properties": {
        "sentiment_label": {
            "type": "string",
            "enum": ["positive", "negative", "neutral"]
        },
        "sentiment_score": {"type": "number"},
        "topic": {
            "type": "string",
            "enum": [
                "food_quality", "delivery", "packaging",
                "pricing", "service", "app", "other"
            ]
        },
        "key_issue": {"type": ["string", "null"]}
    },
    "required": [
        "sentiment_label", "sentiment_score", "topic", "key_issue"
    ],
    "additionalProperties": False
}

PROMPT_HASH = hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest()
client = Groq(api_key=API_KEY)


def sha256(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def validate_result(result):
    assert result["sentiment_label"] in {
        "positive", "negative", "neutral"
    }
    assert -1.0 <= result["sentiment_score"] <= 1.0
    assert result["topic"] in {
        "food_quality", "delivery", "packaging",
        "pricing", "service", "app", "other"
    }
    issue = result["key_issue"]
    assert issue is None or len(issue.split()) <= 6


def classify(comment):
    for attempt in range(5):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": comment}
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "review_classification",
                        "strict": True,
                        "schema": SCHEMA
                    }
                },
                temperature=0
            )

            result = json.loads(
                response.choices[0].message.content
            )
            validate_result(result)
            return result

        except RateLimitError as exc:
            headers = getattr(exc.response, "headers", {})
            retry_after = headers.get("retry-after")
            wait = float(retry_after) if retry_after else 30
            print(f"Rate limited. Waiting {wait:.1f}s...")
            time.sleep(wait)

        except (APIConnectionError, InternalServerError):
            if attempt == 4:
                raise
            wait = min(2 ** (attempt + 1), 30)
            print(f"Temporary error. Retrying in {wait}s...")
            time.sleep(wait)

    raise RuntimeError("Maximum retries reached")


# Load all distinct comments
con = duckdb.connect()
rows = con.execute(
    """
    SELECT comment_id, comment
    FROM read_parquet(?)
    ORDER BY comment_id
    """,
    [str(SAMPLE)]
).fetchall()
con.close()

print("Unique comments:", len(rows))
print("Model:", MODEL)

completed = 0
api_calls = 0
cache_hits = 0

with sqlite3.connect(CACHE) as db:
    for index, (comment_id, comment) in enumerate(rows, start=1):
        text_hash = sha256(comment)

        cached = db.execute(
            """
            SELECT result_json FROM review_cache
            WHERE text_hash = ? AND prompt_hash = ? AND model = ?
            """,
            (text_hash, PROMPT_HASH, MODEL)
        ).fetchone()

        if cached:
            cache_hits += 1
        else:
            result = classify(comment)

            db.execute(
                """
                INSERT OR REPLACE INTO review_cache
                (text_hash, prompt_hash, model, result_json)
                VALUES (?, ?, ?, ?)
                """,
                (text_hash, PROMPT_HASH, MODEL, json.dumps(result))
            )
            db.commit()  # Save each result immediately
            api_calls += 1

            # Stay below the published 30 RPM Developer-plan limit
            time.sleep(2.1)

        completed += 1

        if index % 10 == 0 or index == len(rows):
            print(
                f"Progress: {completed}/{len(rows)} | "
                f"API calls: {api_calls} | Cache hits: {cache_hits}"
            )

print("\nBATCH COMPLETE")
print("Unique comments:", len(rows))
print("Completed:", completed)
print("New API calls:", api_calls)
print("Cache hits:", cache_hits)
print("Cache database:", CACHE)
