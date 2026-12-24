"""Tests for the in-memory vector store."""

from oef.rag.base import Chunk, RAGError
from oef.rag.vector_store import InMemoryVectorStore, _cosine_similarity


def test_vector_store_add_and_len():
    store = InMemoryVectorStore()
    chunk = Chunk(text="hello", document_source="f.py", index=0)
    store.add(chunk, [1.0, 0.0])
    assert len(store) == 1


def test_vector_store_search_empty():
    store = InMemoryVectorStore()
    assert store.search([1.0, 0.0]) == []


def test_vector_store_search_top_k():
    store = InMemoryVectorStore()
    c1 = Chunk(text="a", document_source="f.py", index=0)
    c2 = Chunk(text="b", document_source="f.py", index=1)
    store.add(c1, [1.0, 0.0])
    store.add(c2, [0.0, 1.0])

    results = store.search([1.0, 0.0], top_k=1)
    assert len(results) == 1
    assert results[0].chunk is c1
    assert results[0].score == 1.0


def test_vector_store_search_sorted():
    store = InMemoryVectorStore()
    c1 = Chunk(text="a", document_source="f.py", index=0)
    c2 = Chunk(text="b", document_source="f.py", index=1)
    c3 = Chunk(text="c", document_source="f.py", index=2)
    store.add(c1, [1.0, 0.0])
    store.add(c2, [0.5, 0.5])
    store.add(c3, [0.0, 1.0])

    results = store.search([1.0, 0.0], top_k=3)
    assert results[0].chunk is c1
    assert results[1].chunk is c2
    assert results[2].chunk is c3


def test_vector_store_top_k_validation():
    store = InMemoryVectorStore()
    try:
        store.search([1.0, 0.0], top_k=0)
    except RAGError as exc:
        assert "top_k" in str(exc)
    else:
        raise AssertionError("Expected RAGError")


def test_vector_store_dimension_mismatch():
    store = InMemoryVectorStore()
    chunk = Chunk(text="a", document_source="f.py", index=0)
    store.add(chunk, [1.0, 0.0])
    try:
        store.search([1.0, 0.0, 0.0])
    except RAGError as exc:
        assert "dimension" in str(exc)
    else:
        raise AssertionError("Expected RAGError")


def test_cosine_similarity_zero_vectors():
    assert _cosine_similarity([0.0, 0.0], [1.0, 0.0]) == 0.0
    assert _cosine_similarity([1.0, 0.0], [0.0, 0.0]) == 0.0


def test_cosine_similarity_identical():
    score = _cosine_similarity([1.0, 2.0], [1.0, 2.0])
    assert abs(score - 1.0) < 1e-9


def test_cosine_similarity_orthogonal():
    assert _cosine_similarity([1.0, 0.0], [0.0, 1.0]) == 0.0
