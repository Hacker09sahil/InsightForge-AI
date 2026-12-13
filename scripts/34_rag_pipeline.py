
import os
import re
from pathlib import Path

import duckdb
from dotenv import load_dotenv
from groq import Groq
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

COLLECTION = "reviewlens_reviews"
INPUT = ROOT / "data/gold/review_labels_distinct.parquet"

# Load review dataset for BM25
con = duckdb.connect()
df = con.execute(
    "SELECT * FROM read_parquet(?)",
    [str(INPUT)]
).fetchdf()
con.close()


def tokenize(text):
    return re.findall(r"\b[a-zA-Z]+\b", text.lower())


bm25 = BM25Okapi(
    [tokenize(comment) for comment in df["comment"].tolist()]
)

# Load embedding model
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)

# Connect to Qdrant
qdrant = QdrantClient(
    url=os.environ["QDRANT_URL"],
    api_key=os.environ["QDRANT_API_KEY"]
)

# Connect to Groq
groq_client = Groq(
    api_key=os.environ["GROQ_API_KEY"]
)

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def hybrid_search(query, top_k=5, candidate_k=10):
    query_vector = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    semantic_results = qdrant.query_points(
        collection_name=COLLECTION,
        query=query_vector,
        limit=candidate_k,
        with_payload=True
    ).points

    bm25_scores = bm25.get_scores(tokenize(query))
    bm25_indices = bm25_scores.argsort()[::-1][:candidate_k]

    rrf_scores = {}
    payloads = {}

    for rank, point in enumerate(semantic_results, start=1):
        point_id = int(point.id)
        rrf_scores[point_id] = (
            rrf_scores.get(point_id, 0) + 1 / (60 + rank)
        )
        payloads[point_id] = point.payload

    for rank, idx in enumerate(bm25_indices, start=1):
        point_id = int(df.iloc[idx]["comment_id"])

        rrf_scores[point_id] = (
            rrf_scores.get(point_id, 0) + 1 / (60 + rank)
        )

        if point_id not in payloads:
            payloads[point_id] = df.iloc[idx].to_dict()

    ranked = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )[:top_k]

    return [
        payloads[point_id]
        for point_id in ranked
    ]



def generate_answer(question):
    retrieved_reviews = hybrid_search(
        question,
        top_k=10,
        candidate_k=20
    )

    context = "\n".join(
        [
            f"Review: {r['comment']} | "
            f"Topic: {r['topic']} | "
            f"Sentiment: {r['sentiment_label']} | "
            f"Occurrences: {r['occurrence_count']}"
            for r in retrieved_reviews
        ]
    )

    prompt = f"""
You are ReviewLens, an AI-powered restaurant review analyst.

Answer the user's question using only the retrieved review context.

Rules:
- Identify up to three distinct complaint themes when supported by evidence.
- Explain each theme using an actual retrieved review example.
- Do not invent complaints or review examples.
- Do not repeat the same complaint using different wording.
- If fewer than three distinct themes are supported, explicitly say so.
- Distinguish retrieved examples from overall dataset statistics.
- Occurrence counts represent repeated synthetic comment occurrences,
  not unique customers.
- Do not claim retrieved reviews represent all customers.
- Mention uncertainty when evidence is insufficient.
- Be concise and business-focused.
- Select distinct complaint themes; do not count overlapping
  descriptions of the same underlying complaint as separate themes.
- Prefer supporting review examples that demonstrate different
  issues. If evidence overlaps, explain the overlap explicitly.

Retrieved review context:
{context}

User question:
{question}
"""

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=700
    )

    return response.choices[0].message.content, retrieved_reviews



if __name__ == "__main__":
    question = (
        "What problems are customers reporting "
        "about food quality and delivery?"
    )

    print("\nREVIEWLENS RAG ANSWER")
    print("Question:", question)

    answer, sources = generate_answer(question)

    print("\nAI ANSWER:\n")
    print(answer)

    print("\nRETRIEVED REVIEW EVIDENCE:")

    for i, review in enumerate(sources, start=1):
        print(f"\n{i}. {review['comment']}")
        print(
            f"   Topic: {review['topic']} | "
            f"Sentiment: {review['sentiment_label']} | "
            f"Occurrences: {review['occurrence_count']}"
        )

    qdrant.close()
