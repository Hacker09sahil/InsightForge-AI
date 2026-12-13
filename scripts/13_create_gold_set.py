
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "data/gold/review_labels_distinct.parquet"
OUTPUT = ROOT / "eval/gold_reviews.csv"

# Read the distinct comments and their LLM labels
df = pd.read_parquet(INPUT)

assert len(df) == 294
assert df["comment_id"].is_unique

# Stratified sample: 150 unique comments
gold, training = train_test_split(
    df,
    test_size=144,
    random_state=42,
    stratify=df["sentiment_label"]
)

# Export ONLY the text and blank human-label columns.
# Do not expose the LLM labels to the human annotator.
gold_output = gold[
    ["comment_id", "comment", "occurrence_count"]
].copy()

gold_output["human_sentiment"] = ""
gold_output["human_topic"] = ""

gold_output = gold_output.sort_values("comment_id")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
gold_output.to_csv(OUTPUT, index=False)

print("GOLD SET CREATED")
print("Gold comments:", len(gold_output))
print("Training comments reserved:", len(training))
print("Unique IDs:", gold_output["comment_id"].nunique())
print("LLM labels included in gold CSV:", False)
print("Output:", OUTPUT)

print("\nLLM sentiment distribution in gold sample (internal check):")
print(gold["sentiment_label"].value_counts().to_string())

assert len(gold_output) == 150
assert gold_output["human_sentiment"].eq("").all()
assert gold_output["human_topic"].eq("").all()
