"""Text chunking strategies for RAG."""

from __future__ import annotations

from oef.rag.base import Chunk, Document


class TextChunker:
    """Splits documents into chunks by lines with a configurable window."""

    def __init__(self, *, chunk_size: int = 20, overlap: int = 5) -> None:
        if chunk_size < 1:
            raise ValueError("chunk_size must be >= 1")
        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be >= 0 and < chunk_size")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, document: Document) -> list[Chunk]:
        """Split ``document`` into overlapping line-based chunks."""
        lines = document.content.splitlines()
        if not lines:
            return []

        chunks: list[Chunk] = []
        step = self.chunk_size - self.overlap
        start = 0
        index = 0
        while start < len(lines):
            end = min(start + self.chunk_size, len(lines))
            text = "\n".join(lines[start:end])
            chunks.append(
                Chunk(
                    text=text,
                    document_source=document.source,
                    index=index,
                    metadata=dict(document.metadata),
                )
            )
            if end >= len(lines):
                break
            start += step
            index += 1
        return chunks
