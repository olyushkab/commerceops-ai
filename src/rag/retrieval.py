from src.rag.vector_store import get_collection
from src.rag.embeddings import (
    generate_embedding,
    load_embedding_model
)


def retrieve_chunks(query, model, top_k=3, source=None):
    collection = get_collection()
    query_embedding = generate_embedding(query, model)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"source": source} if source else None,
        include=["documents", "metadatas", "distances"]
    )

    return results


def format_results(results: dict) -> list:
    formatted_results = []

    for chunk_id, document, metadata, distance in zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunk = {
            "chunk_id": chunk_id,
            "content": document,
            **metadata,
            "distance": distance,
            "similarity": 1 - distance
        }

        formatted_results.append(chunk)

    return formatted_results


def search_policies(query, model, top_k=3, source=None):
    results = retrieve_chunks(query, model, top_k, source)
    return format_results(results)


if __name__ == "__main__":
    model = load_embedding_model()

    # Test metadata filtering
    results = search_policies(
        "How do I reactivate my listing?",
        model,
        top_k=3,
        source="product_title.md"
    )

    print("\n--- FILTERED SEARCH ---")

    for result in results:
        print(result["source"], result["section"])

    # Test general semantic search
    queries = [
        "How do I reactivate a listing with a missing image?",
        "What are the product title requirements?",
        "Can I sell dietary supplements?"
    ]

    for query in queries:
        print(f"\nQuestion: {query}")

        results = search_policies(query, model)

        for result in results:
            print("\nSource:", result["source"])
            print("Section:", result["section"])
            print("Similarity:", round(result["similarity"], 4))
            print("Content:", result["content"])