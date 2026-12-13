from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "eval/results/topic_negative_insights.csv"
OUTPUT = ROOT / "eval/results/topic_negative_rate.png"

df = pd.read_csv(INPUT)
df = df.sort_values("negative_review_rate_pct", ascending=True)

plt.figure(figsize=(10, 6))

bars = plt.barh(
    df["topic"],
    df["negative_review_rate_pct"]
)

plt.xlabel("Negative Review Rate (%)")
plt.ylabel("Review Topic")
plt.title("Negative Review Rate by Topic")
plt.xlim(0, max(df["negative_review_rate_pct"]) * 1.2)

for bar, value in zip(bars, df["negative_review_rate_pct"]):
    plt.text(
        value + 0.4,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.2f}%",
        va="center"
    )

plt.tight_layout()
plt.savefig(OUTPUT, dpi=300, bbox_inches="tight")
plt.show()

print(f"Chart saved: {OUTPUT}")
