"""Retriever: combines chunking, embedding, and vector search for RAG."""

from __future__ import annotations

from oef.rag.base import Chunk, Document, Embedder, RAGError, RetrievalResult, Retriever
from oef.rag.chunker import TextChunker
from oef.rag.vector_store import InMemoryVectorStore


class SimpleRetriever(Retriever):
    """Retriever that chunks documents, embeds them, and searches a vector store."""

    def __init__(
        self,
        *,
        embedder: Embedder,
        chunker: TextChunker | None = None,
        store: InMemoryVectorStore | None = None,
    ) -> None:
        self.embedder = embedder
        self.chunker = chunker if chunker is not None else TextChunker()
        self.store = store if store is not None else InMemoryVectorStore()
        self._indexed = False

    def index(self, documents: list[Document]) -> None:
        """Chunk, embed, and store all documents."""
        all_chunks: list[Chunk] = []
        for doc in documents:
            all_chunks.extend(self.chunker.chunk(doc))

        if not all_chunks:
            return

        texts = [c.text for c in all_chunks]
        vectors = self.embedder.embed(texts)
        if len(vectors) != len(all_chunks):
            raise RAGError(
                f"Embedder returned {len(vectors)} vectors for {len(all_chunks)} chunks"
            )

        for chunk, vector in zip(all_chunks, vectors, strict=True):
            self.store.add(chunk, vector)
        self._indexed = True

    def retrieve(self, query: str, *, top_k: int = 5) -> list[RetrievalResult]:
        """Return the top-k most relevant chunks for ``query``."""
        if not self._indexed:
            raise RAGError("No documents indexed; call index() first")
        query_vectors = self.embedder.embed([query])
        if not query_vectors:
            raise RAGError("Embedder returned no vector for query")
        return self.store.search(query_vectors[0], top_k=top_k)
