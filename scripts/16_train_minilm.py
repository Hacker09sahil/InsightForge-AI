
from pathlib import Path
import json
import joblib
import pandas as pd

from sentence_transformers import SentenceTransformer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/gold/review_labels_distinct.parquet"
GOLD = ROOT / "eval/gold_reviews.csv"
MODEL_DIR = ROOT / "models"
RESULT_DIR = ROOT / "eval/results"

MODEL_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

# Reproduce the exact TF-IDF train/test split
df = pd.read_parquet(DATA)

gold_split, train_split = train_test_split(
    df,
    test_size=144,
    random_state=42,
    stratify=df["sentiment_label"]
)

gold = pd.read_csv(GOLD)

assert set(gold["comment_id"]) == set(gold_split["comment_id"])
assert set(train_split["comment_id"]).isdisjoint(set(gold["comment_id"]))

test = gold.merge(
    df[["comment_id", "sentiment_label", "topic"]],
    on="comment_id",
    validate="one_to_one"
)

X_train = train_split["comment"].fillna("").astype(str).tolist()
X_test = test["comment"].fillna("").astype(str).tolist()

print("Loading MiniLM on CPU...")

encoder = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)

print("Generating training embeddings...")
train_embeddings = encoder.encode(
    X_train,
    batch_size=32,
    show_progress_bar=True,
    convert_to_numpy=True
)

print("Generating test embeddings...")
test_embeddings = encoder.encode(
    X_test,
    batch_size=32,
    show_progress_bar=True,
    convert_to_numpy=True
)

targets = {
    "sentiment": ("sentiment_label", "human_sentiment"),
    "topic": ("topic", "human_topic")
}

all_results = {}

for name, (train_col, test_col) in targets.items():

    print("\n" + "=" * 45)
    print(name.upper())
    print("=" * 45)

    y_train = train_split[train_col]
    y_test = test[test_col]

    print("\nTraining label distribution:")
    print(y_train.value_counts())

    model = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    )

    model.fit(train_embeddings, y_train)
    predictions = model.predict(test_embeddings)

    accuracy = accuracy_score(y_test, predictions)
    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    labels = sorted(set(y_test) | set(predictions))

    print(f"\nAccuracy: {accuracy:.4f}")
    print(f"Macro-F1: {macro_f1:.4f}")

    print("\nClassification report:")
    print(
        classification_report(
            y_test,
            predictions,
            labels=labels,
            zero_division=0
        )
    )

    print("\nConfusion matrix:")
    print(pd.DataFrame(
        confusion_matrix(y_test, predictions, labels=labels),
        index=labels,
        columns=labels
    ))

    joblib.dump(
        model,
        MODEL_DIR / f"minilm_{name}.joblib"
    )

    all_results[name] = {
        "accuracy": round(float(accuracy), 4),
        "macro_f1": round(float(macro_f1), 4),
        "training_rows": len(y_train),
        "test_rows": len(y_test),
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
    }

with open(RESULT_DIR / "minilm_metrics.json", "w") as f:
    json.dump(all_results, f, indent=4)

print("\nMINILM TRAINING COMPLETE")
print(f"Models saved in: {MODEL_DIR}")
print(f"Metrics saved in: {RESULT_DIR}")
