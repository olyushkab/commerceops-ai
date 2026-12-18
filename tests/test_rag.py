import pytest
from src.rag.ingestion import load_documents
from src.rag.chunking import (fixed_size_chunking, overlapping_chunking, section_based_chunking)
from src.rag.pipeline import (process_document, build_chunks, summarize_chunks)

def test_load_documents():
    documents = load_documents("data/policies")

    assert len(documents) == 4

    for doc in documents:
        assert "document_id" in doc
        assert "source" in doc
        assert "content" in doc
        assert len(doc["content"]) > 0


def test_invalid_directory(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_documents(str(tmp_path / "nonexistent"))


def test_path_is_not_directory(tmp_path):
    file = tmp_path / "example.md"
    file.write_text("Sample content")

    with pytest.raises(NotADirectoryError):
        load_documents(str(file))


def test_fixed_size_chunking():
    result = fixed_size_chunking("ABCDEFGHIJ", 4)

    assert result == ["ABCD", "EFGH", "IJ"]


def test_overlapping_chunking():
    result = overlapping_chunking("ABCDEFGHIJ", 4, 2)

    assert result == ["ABCD", "CDEF", "EFGH", "GHIJ"]


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        fixed_size_chunking("Hello", 0)

    with pytest.raises(ValueError):
        overlapping_chunking("Hello", 0)


def test_invalid_overlap():
    with pytest.raises(ValueError):
        overlapping_chunking("Hello", 4, 4)

    with pytest.raises(ValueError):
        overlapping_chunking("Hello", 4, -1)


def test_empty_text():
    assert fixed_size_chunking("") == []
    assert overlapping_chunking("") == []
    assert section_based_chunking("") == []


def test_section_based_chunking():
    text = (
        "## Requirements\n"
        "Product titles must be accurate.\n\n"
        "## Resolution\n"
        "Update the product title."
    )

    result = section_based_chunking(text)

    assert len(result) == 2

    assert result[0]["section"] == "Requirements"
    assert result[0]["content"] == "Product titles must be accurate."

    assert result[1]["section"] == "Resolution"
    assert result[1]["content"] == "Update the product title."


def test_process_document():
    document = {
        "document_id": "sample",
        "source": "sample.md",
        "content": "ABCDEFGHIJ"
    }

    chunks = process_document(
        document,
        strategy="fixed",
        chunk_size=4
    )

    assert len(chunks) == 3

    for i, chunk in enumerate(chunks, start=1):
        assert chunk["chunk_id"] == f"sample_{i:03d}"
        assert chunk["document_id"] == "sample"
        assert chunk["source"] == "sample.md"
        assert chunk["section"] == "Unspecified"
        assert chunk["chunk_index"] == i
        assert chunk["character_count"] == len(chunk["content"])

    assert [chunk["content"] for chunk in chunks] == [
        "ABCD", "EFGH", "IJ"
    ]


def test_unique_chunk_ids():
    chunks = build_chunks("data/policies")

    assert len(chunks) > 0

    chunk_ids = [chunk["chunk_id"] for chunk in chunks]

    assert len(chunk_ids) == len(set(chunk_ids))


def test_invalid_strategy():
    document = {
        "document_id": "sample",
        "source": "sample.md",
        "content": "Sample content"
    }

    with pytest.raises(ValueError):
        process_document(document, strategy="invalid")


def test_summarize_chunks():
    chunks = [
        {"document_id": "doc1", "character_count": 100},
        {"document_id": "doc1", "character_count": 200},
        {"document_id": "doc2", "character_count": 300}
    ]

    summary = summarize_chunks(chunks)

    assert summary["total_chunks"] == 3
    assert summary["total_documents"] == 2
    assert summary["total_characters"] == 600
    assert summary["average_chunk_length"] == 200
    assert summary["min_chunk_length"] == 100
    assert summary["max_chunk_length"] == 300


def test_empty_summary():
    summary = summarize_chunks([])

    assert all(value == 0 for value in summary.values())