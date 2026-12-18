from src.rag.ingestion import load_documents
from src.rag.chunking import (
    fixed_size_chunking,
    overlapping_chunking,
    section_based_chunking
)

def process_document(document: dict, strategy: str = "section", chunk_size: int = 300, overlap: int = 50) -> list:
    text = document["content"]

    if strategy == "fixed":
        chunks = fixed_size_chunking(text, chunk_size)

    elif strategy == "overlap":
        chunks = overlapping_chunking(text, chunk_size, overlap)

    elif strategy == "section":
        chunks = section_based_chunking(text)

    else:
        raise ValueError(f"Unsupported chunking strategy: {strategy}")

    processed_chunks = []

    for chunk in chunks:
        if strategy == "section":
            section = chunk["section"]
            content = chunk["content"]
        else:
            section = "Unspecified"
            content = chunk

        if not content.strip():
            continue

        i = len(processed_chunks) + 1

        processed_chunk = {
            "chunk_id": f"{document['document_id']}_{i:03d}",
            "document_id": document["document_id"],
            "source": document["source"],
            "section": section,
            "content": content,
            "chunk_index": i,
            "character_count": len(content)
        }

        processed_chunks.append(processed_chunk)

    return processed_chunks


def build_chunks(directory: str, strategy: str = "section", chunk_size: int = 300, overlap: int = 50) -> list:
    documents = load_documents(directory)
    all_chunks = []

    for document in documents:
        chunks = process_document(
            document,
            strategy,
            chunk_size,
            overlap
        )

        all_chunks.extend(chunks)

    return all_chunks


def summarize_chunks(chunks: list) -> dict:
    lengths = [chunk["character_count"] for chunk in chunks]
    unique_documents = {
        chunk["document_id"] for chunk in chunks
    }

    return {
        "total_chunks": len(chunks),
        "total_documents": len(unique_documents),
        "total_characters": sum(lengths),
        "average_chunk_length": round(
            sum(lengths) / len(lengths), 2
        ) if lengths else 0,
        "min_chunk_length": min(lengths) if lengths else 0,
        "max_chunk_length": max(lengths) if lengths else 0
    }


if __name__ == "__main__":

    for strategy in ["fixed", "overlap", "section"]:

        chunks = build_chunks(
            "data/policies",
            strategy=strategy
        )

        print(f"\n--- {strategy.upper()} CHUNKING ---")

        summary = summarize_chunks(chunks)

        for key, value in summary.items():
            print(f"{key}: {value}")

        if chunks:
            print("\nFirst chunk:")
            print(chunks[0])