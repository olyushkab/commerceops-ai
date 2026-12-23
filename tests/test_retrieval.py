import pytest

from src.rag.embeddings import load_embedding_model
from src.rag.retrieval import search_policies


@pytest.fixture(scope="module")
def model():
    return load_embedding_model()


def test_search_policies(model):
    results = search_policies(
        "What are the product title requirements?",
        model,
        top_k=3
    )

    assert len(results) == 3

    for chunk in results:
        assert "chunk_id" in chunk
        assert "content" in chunk
        assert "source" in chunk
        assert "section" in chunk
        assert "similarity" in chunk


def test_relevant_policy_retrieval(model):
    results = search_policies(
        "What are the product title requirements?",
        model,
        top_k=3
    )

    assert any(
        chunk["source"] == "product_title.md"
        and chunk["section"] == "Requirements"
        for chunk in results
    )


def test_metadata_filtering(model):
    results = search_policies(
        "How do I reactivate my listing?",
        model,
        top_k=4,
        source="product_images.md"
    )

    assert len(results) == 4

    assert all(
        chunk["source"] == "product_images.md"
        for chunk in results
    )


def test_retrieval_order(model):
    results = search_policies(
        "Product image requirements",
        model,
        top_k=3
    )

    scores = [chunk["similarity"] for chunk in results]

    assert scores == sorted(scores, reverse=True)