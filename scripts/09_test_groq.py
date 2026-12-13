
import os
import json
from pathlib import Path

import duckdb
from dotenv import load_dotenv
from groq import Groq

# Load project configuration
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL")

if not api_key or not model:
    raise ValueError("GROQ_API_KEY or GROQ_MODEL missing from .env")

# Read one distinct review comment
sample_path = ROOT / "data" / "gold" / "sample_reviews.parquet"

con = duckdb.connect()
review = con.execute(
    """
    SELECT comment_id, comment
    FROM read_parquet(?)
    ORDER BY comment_id
    LIMIT 1
    """,
    [str(sample_path)]
).fetchone()
con.close()

comment_id, comment = review

# Exact project classification schema
schema = {
    "type": "object",
    "properties": {
        "sentiment_label": {
            "type": "string",
            "enum": ["positive", "negative", "neutral"]
        },
        "sentiment_score": {
            "type": "number"
        },
        "topic": {
            "type": "string",
            "enum": [
                "food_quality", "delivery", "packaging",
                "pricing", "service", "app", "other"
            ]
        },
        "key_issue": {
            "type": ["string", "null"]
        }
    },
    "required": [
        "sentiment_label",
        "sentiment_score",
        "topic",
        "key_issue"
    ],
    "additionalProperties": False
}

system_prompt = """
You classify customer reviews for a food delivery app.

Classify sentiment from the review text only.
Do not infer sentiment from star ratings.

Rules:
- sentiment_label must be positive, negative, or neutral.
- sentiment_score must be between -1.0 and 1.0.
- topic must be one of the seven allowed categories.
- key_issue must be six words or fewer, or null if there is no issue.
- Return only the requested JSON object.
"""

client = Groq(api_key=api_key)

print("Testing Groq connection...")
print("Model:", model)
print("Review ID:", comment_id)
print("Review:", comment)

response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Classify this review:\n{comment}"}
    ],
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "review_classification",
            "strict": True,
            "schema": schema
        }
    }
)

result = json.loads(response.choices[0].message.content)

# Additional validation
assert result["sentiment_label"] in {
    "positive", "negative", "neutral"
}
assert -1.0 <= result["sentiment_score"] <= 1.0
assert result["topic"] in {
    "food_quality", "delivery", "packaging",
    "pricing", "service", "app", "other"
}
assert (
    result["key_issue"] is None
    or len(result["key_issue"].split()) <= 6
)

print("\nSUCCESS — Valid structured response")
print(json.dumps(result, indent=4))
print("\nModel used:", response.model)
