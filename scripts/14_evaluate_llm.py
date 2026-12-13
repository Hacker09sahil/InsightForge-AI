
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    cohen_kappa_score,
    classification_report,
    confusion_matrix
)

ROOT = Path(__file__).resolve().parents[1]

GOLD = ROOT / "eval/gold_reviews.csv"
LLM = ROOT / "data/gold/review_labels_distinct.parquet"
OUTPUT = ROOT / "eval/results/llm_vs_human.json"

gold = pd.read_csv(GOLD)
llm = pd.read_parquet(LLM)

# Join by unique comment ID
df = gold.merge(
    llm[["comment_id", "sentiment_label", "topic"]],
    on="comment_id",
    how="left",
    validate="one_to_one"
)

assert len(df) == 150
assert df["sentiment_label"].notna().all()
assert df["topic"].notna().all()

results = {}

for target, prediction, name, labels in [
    (
        "human_sentiment",
        "sentiment_label",
        "sentiment",
        ["positive", "negative", "neutral"]
    ),
    (
        "human_topic",
        "topic",
        "topic",
        [
            "food_quality", "delivery", "packaging",
            "pricing", "service", "app", "other"
        ]
    )
]:
    y_true = df[target]
    y_pred = df[prediction]

    results[name] = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "cohen_kappa": float(
            cohen_kappa_score(y_true, y_pred)
        ),
        "classification_report": classification_report(
            y_true,
            y_pred,
            labels=labels,
            output_dict=True,
            zero_division=0
        ),
        "confusion_matrix": confusion_matrix(
            y_true,
            y_pred,
            labels=labels
        ).tolist(),
        "class_order": labels
    }

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4)

for name, result in results.items():
    print(f"\n{'=' * 45}")
    print(name.upper())
    print("=" * 45)
    print(f"Accuracy: {result['accuracy']:.4f}")
    print(f"Cohen's kappa: {result['cohen_kappa']:.4f}")
    print("\nClass-wise report:")

    report = pd.DataFrame(
        result["classification_report"]
    ).T

    print(report.round(3).to_string())

    print("\nConfusion matrix:")
    print(pd.DataFrame(
        result["confusion_matrix"],
        index=result["class_order"],
        columns=result["class_order"]
    ))

print("\nEVALUATION COMPLETE")
print("Saved:", OUTPUT)
