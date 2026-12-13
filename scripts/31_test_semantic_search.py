
import os
from pathlib import Path

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

COLLECTION = "reviewlens_reviews"

client = QdrantClient(
    url=os.environ["QDRANT_URL"],
    api_key=os.environ["QDRANT_API_KEY"]
)

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)

query = "Food arrived cold and delivery was delayed"

query_vector = model.encode(
    query,
    normalize_embeddings=True
).tolist()

results = client.query_points(
    collection_name=COLLECTION,
    query=query_vector,
    limit=5,
    with_payload=True
).points

print("\nSEMANTIC SEARCH RESULTS")
print("Query:", query)

for i, point in enumerate(results, start=1):
    payload = point.payload

    print(f"\nResult {i}")
    print("Similarity:", round(point.score, 4))
    print("Comment:", payload["comment"])
    print("Topic:", payload["topic"])
    print("Sentiment:", payload["sentiment_label"])
    print("Occurrence count:", payload["occurrence_count"])

client.close()
