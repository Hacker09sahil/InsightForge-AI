
import os
import re
from pathlib import Path

import duckdb
from dotenv import load_dotenv
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

COLLECTION = "reviewlens_reviews"
INPUT = ROOT / "data/gold/review_labels_distinct.parquet"

# Load reviews for BM25
con = duckdb.connect()
df = con.execute(
    "SELECT * FROM read_parquet(?)",
    [str(INPUT)]
).fetchdf()
con.close()


def tokenize(text):
    return re.findall(r"\b[a-zA-Z]+\b", text.lower())


corpus = [tokenize(c) for c in df["comment"].tolist()]
bm25 = BM25Okapi(corpus)

# Load embedding model
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)

# Connect to Qdrant
client = QdrantClient(
    url=os.environ["QDRANT_URL"],
    api_key=os.environ["QDRANT_API_KEY"]
)


def hybrid_search(query, top_k=5, candidate_k=10):
    query_vector = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    # Semantic retrieval
    semantic_results = client.query_points(
        collection_name=COLLECTION,
        query=query_vector,
        limit=candidate_k,
        with_payload=True
    ).points

    # BM25 retrieval
    bm25_scores = bm25.get_scores(tokenize(query))
    bm25_indices = bm25_scores.argsort()[::-1][:candidate_k]

    # Reciprocal Rank Fusion
    rrf_scores = {}
    payloads = {}

    for rank, point in enumerate(semantic_results, start=1):
        point_id = int(point.id)
        rrf_scores[point_id] = rrf_scores.get(point_id, 0) + 1 / (60 + rank)
        payloads[point_id] = point.payload

    for rank, idx in enumerate(bm25_indices, start=1):
        point_id = int(df.iloc[idx]["comment_id"])
        rrf_scores[point_id] = rrf_scores.get(point_id, 0) + 1 / (60 + rank)

        if point_id not in payloads:
            row = df.iloc[idx]
            payloads[point_id] = row.to_dict()

    ranked = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )[:top_k]

    return [
        {
            "comment_id": point_id,
            "rrf_score": rrf_scores[point_id],
            "payload": payloads[point_id]
        }
        for point_id in ranked
    ]


if __name__ == "__main__":
    query = "Food arrived cold and delivery was delayed"

    results = hybrid_search(query)

    print("\nHYBRID SEARCH RESULTS")
    print("Query:", query)

    for i, result in enumerate(results, start=1):
        payload = result["payload"]

        print(f"\nResult {i}")
        print("RRF score:", round(result["rrf_score"], 6))
        print("Comment:", payload["comment"])
        print("Topic:", payload["topic"])
        print("Sentiment:", payload["sentiment_label"])
        print("Occurrences:", payload["occurrence_count"])

    client.close()
