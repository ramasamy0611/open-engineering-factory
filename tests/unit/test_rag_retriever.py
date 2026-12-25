"""Tests for the retriever."""

from oef.rag.base import Document, RAGError
from oef.rag.chunker import TextChunker
from oef.rag.retriever import SimpleRetriever
from oef.rag.vector_store import InMemoryVectorStore


class FakeEmbedder:
    def __init__(self, dimension=4):
        self._dim = dimension

    @property
    def dimension(self):
        return self._dim

    def embed(self, texts):
        vectors = []
        for text in texts:
            vec = [0.0] * self._dim
            for char in text.lower():
                idx = ord(char) % self._dim
                vec[idx] += 1.0
            vectors.append(vec)
        return vectors


def test_retriever_not_indexed_raises():
    retriever = SimpleRetriever(embedder=FakeEmbedder())
    try:
        retriever.retrieve("query")
    except RAGError as exc:
        assert "indexed" in str(exc)
    else:
        raise AssertionError("Expected RAGError")


def test_retriever_index_and_retrieve():
    embedder = FakeEmbedder()
    retriever = SimpleRetriever(
        embedder=embedder, chunker=TextChunker(chunk_size=10, overlap=0)
    )
    docs = [
        Document(content="python is great", source="a.py"),
        Document(content="java is verbose", source="b.java"),
    ]
    retriever.index(docs)

    results = retriever.retrieve("python", top_k=1)
    assert len(results) == 1
    assert "python" in results[0].chunk.text


def test_retriever_top_k():
    embedder = FakeEmbedder()
    retriever = SimpleRetriever(
        embedder=embedder, chunker=TextChunker(chunk_size=10, overlap=0)
    )
    docs = [
        Document(content="alpha beta gamma", source="a.py"),
        Document(content="delta epsilon zeta", source="b.py"),
        Document(content="eta theta iota", source="c.py"),
    ]
    retriever.index(docs)

    results = retriever.retrieve("alpha", top_k=2)
    assert len(results) == 2


def test_retriever_empty_documents():
    embedder = FakeEmbedder()
    retriever = SimpleRetriever(embedder=embedder)
    retriever.index([])
    try:
        retriever.retrieve("query")
    except RAGError as exc:
        assert "indexed" in str(exc)
    else:
        raise AssertionError("Expected RAGError")


def test_retriever_embedder_mismatch_raises():
    class BadEmbedder:
        @property
        def dimension(self):
            return 4

        def embed(self, texts):
            return [[0.0] * 4]  # only one vector for many chunks

    retriever = SimpleRetriever(
        embedder=BadEmbedder(), chunker=TextChunker(chunk_size=1, overlap=0)
    )
    docs = [Document(content="a\nb\nc", source="f.py")]
    try:
        retriever.index(docs)
    except RAGError as exc:
        assert "Embedder returned" in str(exc)
    else:
        raise AssertionError("Expected RAGError")


def test_retriever_uses_custom_store():
    store = InMemoryVectorStore()
    embedder = FakeEmbedder()
    retriever = SimpleRetriever(
        embedder=embedder, store=store, chunker=TextChunker(chunk_size=10, overlap=0)
    )
    retriever.index([Document(content="hello world", source="f.py")])
    assert len(store) == 1
    results = retriever.retrieve("hello", top_k=1)
    assert len(results) == 1
