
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
    raise ValueError("Check GROQ_API_KEY and GROQ_MODEL in .env")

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
    for attempt in range(3):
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

            result = json.loads(response.choices[0].message.content)
            validate_result(result)
            return result

        except (RateLimitError, APIConnectionError, InternalServerError):
            if attempt == 2:
                raise
            wait_seconds = 2 ** attempt
            print(f"Temporary API error. Retrying in {wait_seconds}s...")
            time.sleep(wait_seconds)

    raise RuntimeError("Classification failed")


# SQLite cache
CACHE.parent.mkdir(parents=True, exist_ok=True)

with sqlite3.connect(CACHE) as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS review_cache (
            text_hash TEXT NOT NULL,
            prompt_hash TEXT NOT NULL,
            model TEXT NOT NULL,
            result_json TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (text_hash, prompt_hash, model)
        )
    """)

    # Read first five distinct comments
    con = duckdb.connect()
    rows = con.execute(
        """
        SELECT comment_id, comment
        FROM read_parquet(?)
        ORDER BY comment_id
        LIMIT 5
        """,
        [str(SAMPLE)]
    ).fetchall()
    con.close()

    hits = 0
    misses = 0

    for comment_id, comment in rows:
        text_hash = sha256(comment)

        cached = db.execute(
            """
            SELECT result_json FROM review_cache
            WHERE text_hash = ? AND prompt_hash = ? AND model = ?
            """,
            (text_hash, PROMPT_HASH, MODEL)
        ).fetchone()

        if cached:
            result = json.loads(cached[0])
            hits += 1
            status = "CACHE HIT"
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
            misses += 1
            status = "API CALL"

        print(f"\nComment ID: {comment_id} | {status}")
        print("Comment:", comment)
        print("Label:", json.dumps(result))

    db.commit()

print("\nTEST COMPLETE")
print("Model:", MODEL)
print("API calls:", misses)
print("Cache hits:", hits)
print("Cache file:", CACHE)
