from sentence_transformers import CrossEncoder

from src.rag.retrieval import search_policies
from src.rag.embeddings import load_embedding_model


RERANKER_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def load_reranker():
    return CrossEncoder(RERANKER_MODEL_NAME)


def rerank_chunks(query, chunks, reranker, top_k=3):

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    if not chunks:
        return []

    # Create query-document pairs
    pairs = [
            (
            query,
            f"Document: {chunk['document_id']}\n"
            f"Section: {chunk['section']}\n"
            f"Content: {chunk['content']}"
            )
        for chunk in chunks
    ]

    # Calculate relevance scores
    scores = reranker.predict(pairs)

    # Preserve original chunk information
    reranked_chunks = []

    for chunk, score in zip(chunks, scores):
        reranked_chunk = {
            **chunk,
            "rerank_score": float(score)
        }

        reranked_chunks.append(reranked_chunk)

    # Sort by relevance score
    reranked_chunks.sort(
        key=lambda chunk: chunk["rerank_score"],
        reverse=True
    )

    return reranked_chunks[:top_k]


def search_with_reranking(
    query,
    model,
    reranker,
    candidate_k=10,
    top_k=3
):

    if not 0 < top_k <= candidate_k:
        raise ValueError(
            "Expected 0 < top_k <= candidate_k"
        )

    # Retrieve candidate chunks using vector search
    chunks = search_policies(
        query,
        model,
        top_k=candidate_k
    )

    # Rerank candidates and return the best results
    return rerank_chunks(
        query,
        chunks,
        reranker,
        top_k=top_k
    )


if __name__ == "__main__":

    model = load_embedding_model()
    reranker = load_reranker()

    queries = [
    "Missing product image requirements and resolution steps",
    "Product description requirements and steps to update, submit and reactivate a listing",
    "Restricted product approval requirements and resolution steps for reactivation"
    ]

    for query in queries:

        print(f"\nQuestion: {query}")

        original_results = search_policies(
            query,
            model,
            top_k=3
        )

        reranked_results = search_with_reranking(
            query,
            model,
            reranker,
            candidate_k=10,
            top_k=3
        )

        print("\n--- BEFORE RERANKING ---")

        for rank, chunk in enumerate(
            original_results, start=1
        ):
            print(
                f"{rank}. {chunk['source']} | "
                f"{chunk['section']} | "
                f"Similarity: {chunk['similarity']:.4f}"
            )

        print("\n--- AFTER RERANKING ---")

        for rank, chunk in enumerate(
            reranked_results, start=1
        ):
            print(
                f"{rank}. {chunk['source']} | "
                f"{chunk['section']} | "
                f"Similarity: {chunk['similarity']:.4f} | "
                f"Rerank score: {chunk['rerank_score']:.4f}"
            )