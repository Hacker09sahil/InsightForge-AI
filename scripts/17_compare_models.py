
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval" / "results"

def load_json(filename):
    path = RESULTS / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

llm = load_json("llm_vs_human.json")
tfidf = load_json("tfidf_metrics.json")
minilm = load_json("minilm_metrics.json")

rows = []

for task in ["sentiment", "topic"]:
    # LLM metrics
    llm_accuracy = llm[task]["accuracy"]
    llm_macro_f1 = llm[task]["classification_report"]["macro avg"]["f1-score"]

    rows.append({
        "Task": task.title(),
        "Model": "Groq LLM",
        "Accuracy": llm_accuracy,
        "Macro_F1": llm_macro_f1
    })

    # TF-IDF metrics
    rows.append({
        "Task": task.title(),
        "Model": "TF-IDF + Logistic Regression",
        "Accuracy": tfidf[task]["accuracy"],
        "Macro_F1": tfidf[task]["macro_f1"]
    })

    # MiniLM metrics
    rows.append({
        "Task": task.title(),
        "Model": "MiniLM + Logistic Regression",
        "Accuracy": minilm[task]["accuracy"],
        "Macro_F1": minilm[task]["macro_f1"]
    })

comparison = pd.DataFrame(rows)

comparison["Accuracy"] = comparison["Accuracy"].round(4)
comparison["Macro_F1"] = comparison["Macro_F1"].round(4)

print("\n" + "=" * 65)
print("REVIEWLENS MODEL COMPARISON")
print("=" * 65)

print(comparison.to_string(index=False))

# Save CSV
csv_path = RESULTS / "model_comparison.csv"
comparison.to_csv(csv_path, index=False)

# Save JSON
json_path = RESULTS / "model_comparison.json"
comparison.to_json(json_path, orient="records", indent=4)

print("\n" + "=" * 65)
print("COMPARISON REPORT GENERATED")
print("=" * 65)
print(f"CSV:  {csv_path}")
print(f"JSON: {json_path}")

print("\nEvaluation note:")
print(
    "LLM agreement metrics use user-reviewed labels that were initially "
    "proposed by the LLM. They are not independent benchmark results."
)
