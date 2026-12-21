from sentence_transformers import SentenceTransformer
from src.rag.pipeline import build_chunks

MODEL_NAME = "all-MiniLM-L6-v2"

def load_embedding_model():
    return SentenceTransformer(MODEL_NAME)

def generate_embedding(text: str, model) -> list:
    embedding = model.encode(text, normalize_embeddings=True)
    return embedding.tolist()

def generate_embeddings(texts: list, model) -> list:
    embeddings = model.encode(texts, normalize_embeddings=True)
    return embeddings.tolist()

def calculate_similarity(embedding1: list, embedding2: list) -> float:
    return sum(
        a * b for a, b in zip(embedding1, embedding2)
    )

def embed_chunks(chunks: list, model) -> list:
    texts = []
    for chunk in chunks:
        text = (
            f"Document: {chunk['document_id']}\n"
            f"Section: {chunk['section']}\n"
            f"{chunk['content']}"
        )
        texts.append(text)
    embeddings = generate_embeddings(texts, model)
    embedded_chunks = []
    for chunk, embedding in zip(chunks, embeddings):
        embedded_chunk = {
            **chunk,
            "embedding": embedding
        }
        embedded_chunks.append(embedded_chunk)
    return embedded_chunks


if __name__ == "__main__":
    model = load_embedding_model()

    # Test 1: Generate a single embedding
    text = "How do I reactivate my product listing?"
    embedding = generate_embedding(text, model)

    print("Embedding dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])

    # Test 2: Compare semantic similarity
    texts = [
        "How do I reactivate my product listing?",
        "How can I restore my inactive listing?",
        "What is the weather today?"
    ]

    embeddings = generate_embeddings(texts, model)

    print("\nSimilar sentences:")
    print(calculate_similarity(embeddings[0], embeddings[1]))

    print("\nUnrelated sentences:")
    print(calculate_similarity(embeddings[0], embeddings[2]))

    # Test 3: Embed our policy documents
    chunks = build_chunks("data/policies")

    embedded_chunks = embed_chunks(chunks, model)

    print("\nTotal embedded chunks:", len(embedded_chunks))
    print("First chunk ID:", embedded_chunks[0]["chunk_id"])
    print(
        "Embedding dimensions:",
        len(embedded_chunks[0]["embedding"])
    )