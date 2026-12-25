"""Tests for RAG base types."""

from oef.rag.base import Chunk, Document, RAGError, RetrievalResult


def test_document_creation():
    doc = Document(content="hello", source="file.py", metadata={"lang": "python"})
    assert doc.content == "hello"
    assert doc.source == "file.py"
    assert doc.metadata == {"lang": "python"}


def test_document_default_metadata():
    doc = Document(content="hello", source="file.py")
    assert doc.metadata == {}


def test_chunk_creation():
    chunk = Chunk(
        text="hello", document_source="file.py", index=0, metadata={"lang": "python"}
    )
    assert chunk.text == "hello"
    assert chunk.document_source == "file.py"
    assert chunk.index == 0
    assert chunk.metadata == {"lang": "python"}


def test_chunk_default_metadata():
    chunk = Chunk(text="hello", document_source="file.py", index=0)
    assert chunk.metadata == {}


def test_retrieval_result_creation():
    chunk = Chunk(text="hello", document_source="file.py", index=0)
    result = RetrievalResult(chunk=chunk, score=0.95)
    assert result.chunk is chunk
    assert result.score == 0.95


def test_rag_error_is_exception():
    err = RAGError("boom")
    assert str(err) == "boom"
    assert isinstance(err, Exception)
