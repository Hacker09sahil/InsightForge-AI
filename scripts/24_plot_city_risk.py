from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "eval/results/city_risk_insights.csv"
OUTPUT = ROOT / "eval/results/city_restaurant_risk.png"

df = pd.read_csv(INPUT)

df = df.sort_values("avg_risk_score", ascending=True)

plt.figure(figsize=(11, 8))

bars = plt.barh(
    df["city"],
    df["avg_risk_score"]
)

plt.xlabel("Average Restaurant Risk Score")
plt.ylabel("City")
plt.title("Top 20 Cities by Average Restaurant Risk")
plt.grid(axis="x", linestyle="--", alpha=0.3)

for bar, value in zip(bars, df["avg_risk_score"]):
    plt.text(
        value + 0.003,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.4f}",
        va="center",
        fontsize=8
    )

plt.tight_layout()
plt.savefig(OUTPUT, dpi=300, bbox_inches="tight")
plt.show()

print(f"Chart saved: {OUTPUT}")