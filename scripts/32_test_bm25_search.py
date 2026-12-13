
from pathlib import Path
import duckdb
import re
from rank_bm25 import BM25Okapi

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/gold/review_labels_distinct.parquet"

con = duckdb.connect()

df = con.execute(
    "SELECT * FROM read_parquet(?)",
    [str(INPUT)]
).fetchdf()

con.close()


def tokenize(text):
    return re.findall(r"\b[a-zA-Z]+\b", text.lower())


# Prepare BM25 corpus
corpus = [
    tokenize(comment)
    for comment in df["comment"].tolist()
]

bm25 = BM25Okapi(corpus)

query = "food cold delivery delayed"
query_tokens = tokenize(query)

scores = bm25.get_scores(query_tokens)

df["bm25_score"] = scores

results = df.nlargest(5, "bm25_score")

print("\nBM25 SEARCH RESULTS")
print("Query:", query)

for i, (_, row) in enumerate(results.iterrows(), start=1):
    print(f"\nResult {i}")
    print("BM25 score:", round(row["bm25_score"], 4))
    print("Comment:", row["comment"])
    print("Topic:", row["topic"])
    print("Sentiment:", row["sentiment_label"])
    print("Occurrences:", row["occurrence_count"])
