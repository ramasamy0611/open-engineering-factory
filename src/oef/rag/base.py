"""Core RAG types: documents, chunks, embeddings, and protocols."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class Document:
    """A source document for RAG."""

    content: str
    source: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Chunk:
    """A piece of a document produced by a chunker."""

    text: str
    document_source: str
    index: int
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RetrievalResult:
    """A retrieved chunk with its similarity score."""

    chunk: Chunk
    score: float


@runtime_checkable
class Embedder(Protocol):
    """Produces vector embeddings for text."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return embedding vectors for each text."""
        ...

    @property
    def dimension(self) -> int:
        """Dimension of the embedding vectors."""
        ...


@runtime_checkable
class Retriever(Protocol):
    """Retrieves relevant chunks for a query."""

    def retrieve(self, query: str, *, top_k: int = 5) -> list[RetrievalResult]:
        """Return the top-k most relevant chunks for ``query``."""
        ...


class RAGError(Exception):
    """Raised when a RAG operation fails."""
