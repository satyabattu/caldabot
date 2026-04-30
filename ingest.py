"""
ingest.py - CaldaBot Knowledge Base Ingestion
Loads FAQ data, generates embeddings using Anthropic claude-sonnet-4-20250514,
and stores them as numpy arrays for cosine similarity search.
No FAISS or sentence-transformers required.
"""

import json
import os
import pickle
import time
import numpy as np
import anthropic

DATA_PATH = "data/faq.json"
EMBEDDINGS_PATH = "data/embeddings.pkl"


def load_faq(path: str) -> list[dict]:
    with open(path, "r") as f:
        return json.load(f)


def build_chunks(faq_data: list[dict]) -> list[str]:
    """Combine question + answer into a single chunk for embedding."""
    chunks = []
    for item in faq_data:
        chunk = f"Q: {item['question']}\nA: {item['answer']}"
        chunks.append(chunk)
    return chunks


def get_embedding(client: anthropic.Anthropic, text: str) -> list[float]:
    """
    Use Claude to generate a semantic embedding vector for a given text.
    Returns a 64-dimensional float vector.
    """
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=512,
        system="""You are a semantic embedding generator. 
Given any text, output ONLY a valid JSON array of exactly 64 floating point numbers between -1.0 and 1.0 that captures the semantic meaning of the text.
Output ONLY the JSON array. No explanation, no markdown, no code fences. Just the raw JSON array starting with [ and ending with ].""",
        messages=[{"role": "user", "content": text[:1000]}]
    )
    raw = response.content[0].text.strip()
    embedding = json.loads(raw)
    assert len(embedding) == 64, f"Expected 64 dims, got {len(embedding)}"
    return embedding


def embed_chunks(chunks: list[str]) -> np.ndarray:
    """Generate embeddings for all chunks."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set!")

    client = anthropic.Anthropic(api_key=api_key)
    all_embeddings = []

    for i, chunk in enumerate(chunks):
        print(f"  Embedding chunk {i+1}/{len(chunks)}...")
        embedding = get_embedding(client, chunk)
        all_embeddings.append(embedding)
        time.sleep(0.3)  # avoid rate limiting

    return np.array(all_embeddings, dtype="float32")


def cosine_normalize(embeddings: np.ndarray) -> np.ndarray:
    """Normalize embeddings so cosine similarity = dot product."""
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    return embeddings / (norms + 1e-8)


def save_artifacts(embeddings: np.ndarray, chunks: list[str]):
    with open(EMBEDDINGS_PATH, "wb") as f:
        pickle.dump({"embeddings": embeddings, "chunks": chunks}, f)
    print(f"Saved embeddings and chunks to {EMBEDDINGS_PATH}")


def main():
    print("=== CaldaBot Ingestion Pipeline ===")

    faq_data = load_faq(DATA_PATH)
    print(f"Loaded {len(faq_data)} FAQ entries from {DATA_PATH}")

    chunks = build_chunks(faq_data)
    print(f"Built {len(chunks)} chunks. Starting embedding...\n")

    embeddings = embed_chunks(chunks)
    embeddings = cosine_normalize(embeddings)

    save_artifacts(embeddings, chunks)
    print(f"\nIngestion complete! Embedded {len(chunks)} chunks.")
    print("Now run: streamlit run app.py")


if __name__ == "__main__":
    main()
