
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "data/gold/review_labels_distinct.parquet"
OUTPUT = ROOT / "data/gold/review_embeddings.parquet"

# Load distinct reviews
con = duckdb.connect()
df = con.execute(
    "SELECT * FROM read_parquet(?)",
    [str(INPUT)]
).fetchdf()
con.close()

print(f"Loaded {len(df):,} distinct reviews")

# Load lightweight embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("\nLoading MiniLM model...")
model = SentenceTransformer(MODEL_NAME, device="cpu")

# Generate embeddings
print("Generating embeddings...")

embeddings = model.encode(
    df["comment"].tolist(),
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
)

# Validate embedding dimensions
print("\nEmbedding shape:", embeddings.shape)

assert embeddings.shape == (len(df), 384)

# Store embeddings as lists in Parquet
df["embedding"] = [
    vector.astype(np.float32).tolist()
    for vector in embeddings
]

df.to_parquet(OUTPUT, index=False)

print("\nEMBEDDING GENERATION COMPLETE")
print("Total reviews:", len(df))
print("Embedding dimensions:", embeddings.shape[1])
print("Output:", OUTPUT)
