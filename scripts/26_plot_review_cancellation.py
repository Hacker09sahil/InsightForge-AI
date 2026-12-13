from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "eval/results/review_cancellation_correlation.csv"
OUTPUT = ROOT / "eval/results/review_cancellation_scatter.png"

df = pd.read_csv(INPUT)

pearson = df["negative_review_rate_pct"].corr(
    df["cancellation_rate_pct"]
)

plt.figure(figsize=(10, 6))

plt.scatter(
    df["negative_review_rate_pct"],
    df["cancellation_rate_pct"],
    alpha=0.25,
    s=12
)

plt.xlabel("Negative Review Rate (%)")
plt.ylabel("Cancellation Rate (%)")
plt.title(f"Negative Reviews vs Cancellations (Pearson r = {pearson:.4f})")

plt.tight_layout()
plt.savefig(OUTPUT, dpi=300, bbox_inches="tight")
plt.show()

print(f"Chart saved: {OUTPUT}")