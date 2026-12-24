"""Tests for the text chunker."""

from oef.rag.base import Document
from oef.rag.chunker import TextChunker


def test_chunker_validation():
    try:
        TextChunker(chunk_size=0)
    except ValueError as exc:
        assert "chunk_size" in str(exc)
    else:
        raise AssertionError("Expected ValueError")

    try:
        TextChunker(chunk_size=5, overlap=5)
    except ValueError as exc:
        assert "overlap" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_chunker_empty_document():
    chunker = TextChunker()
    doc = Document(content="", source="empty.py")
    assert chunker.chunk(doc) == []


def test_chunker_single_chunk():
    chunker = TextChunker(chunk_size=10, overlap=0)
    doc = Document(content="line1\nline2\nline3", source="file.py")
    chunks = chunker.chunk(doc)
    assert len(chunks) == 1
    assert chunks[0].text == "line1\nline2\nline3"
    assert chunks[0].document_source == "file.py"
    assert chunks[0].index == 0


def test_chunker_multiple_chunks():
    chunker = TextChunker(chunk_size=2, overlap=0)
    doc = Document(content="a\nb\nc\nd\ne", source="file.py")
    chunks = chunker.chunk(doc)
    assert len(chunks) == 3
    assert chunks[0].text == "a\nb"
    assert chunks[1].text == "c\nd"
    assert chunks[2].text == "e"


def test_chunker_with_overlap():
    chunker = TextChunker(chunk_size=3, overlap=1)
    doc = Document(content="a\nb\nc\nd\ne", source="file.py")
    chunks = chunker.chunk(doc)
    assert len(chunks) == 2
    assert chunks[0].text == "a\nb\nc"
    assert chunks[1].text == "c\nd\ne"


def test_chunker_preserves_metadata():
    chunker = TextChunker(chunk_size=10, overlap=0)
    doc = Document(content="hello", source="file.py", metadata={"lang": "py"})
    chunks = chunker.chunk(doc)
    assert chunks[0].metadata == {"lang": "py"}
