
from pathlib import Path
import json

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)
import joblib

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data/gold/review_labels_distinct.parquet"
GOLD = ROOT / "eval/gold_reviews.csv"
MODEL_DIR = ROOT / "models"
RESULT_DIR = ROOT / "eval/results"

MODEL_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

# Reproduce the exact split used for the gold set
df = pd.read_parquet(DATA)

gold_split, train_split = train_test_split(
    df,
    test_size=144,
    random_state=42,
    stratify=df["sentiment_label"]
)

# Confirm no comment leakage
gold = pd.read_csv(GOLD)

assert set(gold["comment_id"]) == set(gold_split["comment_id"])
assert set(train_split["comment_id"]).isdisjoint(
    set(gold["comment_id"])
)

# Human-reviewed test labels
test = gold.merge(
    pd.read_parquet(DATA)[["comment_id", "sentiment_label", "topic"]],
    on="comment_id",
    validate="one_to_one"
)

X_train = train_split["comment"].fillna("")
X_test = test["comment"].fillna("")

targets = {
    "sentiment": ("sentiment_label", "human_sentiment"),
    "topic": ("topic", "human_topic")
}

all_results = {}

for name, (train_col, test_col) in targets.items():

    y_train = train_split[train_col]
    y_test = test[test_col]

    print(f"\n{'=' * 45}")
    print(name.upper())
    print("=" * 45)

    print("\nTraining label distribution:")
    print(y_train.value_counts().to_string())

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=(1, 2),
                min_df=1,
                max_features=10000,
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    print(f"\nAccuracy: {accuracy:.4f}")
    print(f"Macro-F1: {macro_f1:.4f}")

    print("\nClassification report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    labels = sorted(set(y_test) | set(predictions))

    print("\nConfusion matrix:")
    print(pd.DataFrame(
        confusion_matrix(y_test, predictions, labels=labels),
        index=labels,
        columns=labels
    ))

    joblib.dump(
        model,
        MODEL_DIR / f"tfidf_{name}.joblib"
    )

    all_results[name] = {
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1),
        "training_rows": len(X_train),
        "test_rows": len(X_test)
    }

with open(
    RESULT_DIR / "tfidf_metrics.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(all_results, f, indent=4)

print("\nTF-IDF TRAINING COMPLETE")
print("Models saved in:", MODEL_DIR)
print("Metrics saved in:", RESULT_DIR)
