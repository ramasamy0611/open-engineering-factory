"""In-memory vector store for RAG embeddings."""

from __future__ import annotations

import math

from oef.rag.base import Chunk, RAGError, RetrievalResult


class InMemoryVectorStore:
    """Stores embedding vectors in memory and supports cosine similarity search."""

    def __init__(self) -> None:
        self._vectors: list[tuple[Chunk, list[float]]] = []

    def add(self, chunk: Chunk, vector: list[float]) -> None:
        """Store ``chunk`` with its ``vector``."""
        self._vectors.append((chunk, list(vector)))

    def search(
        self, query_vector: list[float], *, top_k: int = 5
    ) -> list[RetrievalResult]:
        """Return the top-k chunks by cosine similarity to ``query_vector``."""
        if top_k < 1:
            raise RAGError("top_k must be >= 1")
        if not self._vectors:
            return []

        scored: list[tuple[float, Chunk]] = []
        for chunk, vector in self._vectors:
            score = _cosine_similarity(query_vector, vector)
            scored.append((score, chunk))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            RetrievalResult(chunk=chunk, score=score) for score, chunk in scored[:top_k]
        ]

    def __len__(self) -> int:
        return len(self._vectors)


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    if len(a) != len(b):
        raise RAGError("vector dimension mismatch")
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)
