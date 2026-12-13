
import os
from pathlib import Path

import duckdb
import numpy as np
from dotenv import load_dotenv
from qdrant_client import QdrantClient, models

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

INPUT = ROOT / "data/gold/review_embeddings.parquet"
COLLECTION_NAME = "reviewlens_reviews"

client = QdrantClient(
    url=os.environ["QDRANT_URL"],
    api_key=os.environ["QDRANT_API_KEY"],
    timeout=60
)

con = duckdb.connect()
df = con.execute(
    "SELECT * FROM read_parquet(?)",
    [str(INPUT)]
).fetchdf()
con.close()

print(f"Loaded {len(df)} embedded reviews")

# Create collection if it does not exist
if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )
    print("Collection created:", COLLECTION_NAME)
else:
    print("Collection already exists:", COLLECTION_NAME)

# Upload in batches
batch_size = 64

for start in range(0, len(df), batch_size):
    batch = df.iloc[start:start + batch_size]

    points = []

    for _, row in batch.iterrows():
        payload = {
            "comment_id": int(row["comment_id"]),
            "comment": row["comment"],
            "occurrence_count": int(row["occurrence_count"]),
            "sentiment_label": row["sentiment_label"],
            "sentiment_score": float(row["sentiment_score"]),
            "topic": row["topic"],
            "key_issue": row["key_issue"],
            "model_version": row["model_version"]
        }

        vector = np.asarray(
            row["embedding"],
            dtype=np.float32
        ).tolist()

        points.append(
            models.PointStruct(
                id=int(row["comment_id"]),
                vector=vector,
                payload=payload
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    print(f"Uploaded {min(start + batch_size, len(df))}/{len(df)}")

# Verify collection
info = client.get_collection(COLLECTION_NAME)

print("\nQDRANT UPLOAD COMPLETE")
print("Collection:", COLLECTION_NAME)
print("Stored vectors:", info.points_count)
print("Vector dimensions:", info.config.params.vectors.size)

client.close()
