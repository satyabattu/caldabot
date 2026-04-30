"""
rag_pipeline.py - CaldaBot RAG Pipeline
Handles semantic retrieval using numpy cosine similarity
and response generation using Claude API.
No FAISS or sentence-transformers required.
"""

import os
import json
import pickle
import time
import numpy as np
import anthropic

EMBEDDINGS_PATH = "data/embeddings.pkl"
TOP_K = 3
SIMILARITY_THRESHOLD = 0.3  # cosine similarity; below this = no good match


class CaldaBotRAG:
    def __init__(self):
        print("Loading knowledge base...")
        with open(EMBEDDINGS_PATH, "rb") as f:
            data = pickle.load(f)
        self.embeddings = data["embeddings"]  # shape: (n_chunks, 64)
        self.chunks = data["chunks"]

        self.client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        print(f"CaldaBot ready. Loaded {len(self.chunks)} knowledge chunks.\n")

    def get_query_embedding(self, query: str) -> np.ndarray:
        """Embed the user query using the same Claude embedding approach."""
        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=512,
            system="""You are a semantic embedding generator. 
Given any text, output ONLY a valid JSON array of exactly 64 floating point numbers between -1.0 and 1.0 that captures the semantic meaning of the text.
Output ONLY the JSON array. No explanation, no markdown, no code fences. Just the raw JSON array starting with [ and ending with ].""",
            messages=[{"role": "user", "content": query[:500]}]
        )
        raw = response.content[0].text.strip()
        embedding = json.loads(raw)
        vec = np.array(embedding, dtype="float32")
        # Normalize
        norm = np.linalg.norm(vec)
        return vec / (norm + 1e-8)

    def retrieve(self, query: str, top_k: int = TOP_K) -> tuple[list[str], list[float]]:
        """
        Embed the query and retrieve top_k chunks by cosine similarity.
        """
        query_vec = self.get_query_embedding(query)

        # Cosine similarity = dot product (since both are normalized)
        similarities = self.embeddings @ query_vec

        top_indices = np.argsort(similarities)[::-1][:top_k]
        top_chunks = [self.chunks[i] for i in top_indices]
        top_scores = [float(similarities[i]) for i in top_indices]

        return top_chunks, top_scores

    def generate(self, query: str, context_chunks: list[str]) -> str:
        """Send retrieved context + user query to Claude and return response."""
        context = "\n\n---\n\n".join(context_chunks)

        system_prompt = """You are CaldaBot, an intelligent business operations assistant for Calder — a company that helps modern businesses work smarter by removing complexity from everyday work.

Your role is to answer startup and business operations questions clearly and practically using the provided knowledge base context.

Guidelines:
- Answer based primarily on the provided context
- Be concise, practical, and actionable
- Use bullet points or numbered lists where appropriate
- If the context doesn't fully cover the question, supplement with general best practices but stay grounded
- Maintain a professional but friendly tone
- Always end with a brief, encouraging closing line"""

        user_message = f"""Here is the relevant knowledge base context:

{context}

---

User Question: {query}

Please provide a clear, helpful answer based on the context above."""

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}]
        )

        return message.content[0].text

    def answer(self, query: str) -> dict:
        """Full RAG pipeline: retrieve then generate."""
        chunks, scores = self.retrieve(query)

        # Fallback if no good match
        if not chunks or scores[0] < SIMILARITY_THRESHOLD:
            return {
                "answer": "I don't have specific information about that in my knowledge base. Feel free to ask about startup registration, hiring, workflows, funding, tax, or business operations!",
                "sources": [],
                "fallback": True
            }

        answer = self.generate(query, chunks)

        return {
            "answer": answer,
            "sources": chunks,
            "scores": scores,
            "fallback": False
        }
