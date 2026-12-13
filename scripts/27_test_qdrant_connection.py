import os
from pathlib import Path
from dotenv import load_dotenv
from qdrant_client import QdrantClient

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

if not QDRANT_URL or not QDRANT_API_KEY:
    raise ValueError("Qdrant credentials missing from .env")

client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    timeout=30
)

collections = client.get_collections()

print("QDRANT CLOUD CONNECTION SUCCESSFUL")
print("Cluster is reachable.")
print("Existing collections:", len(collections.collections))

client.close()