import chromadb
from src.rag.pipeline import build_chunks
from src.rag.embeddings import load_embedding_model, embed_chunks

DB_PATH = "data/chroma_db"
COLLECTION_NAME = "marketplace_policies"

def get_client():
    client = chromadb.PersistentClient(path = DB_PATH)
    return client

def get_collection():
    client = get_client()
    collection = client.get_or_create_collection(name=COLLECTION_NAME, configuration={"hnsw": {"space": "cosine"}})
    return collection

def store_chunks(chunks: list) -> int:
    collection = get_collection()
    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for chunk in chunks:
        ids.append(chunk["chunk_id"])
        embeddings.append(chunk["embedding"])
        documents.append(chunk["content"])

        metadata = {
            "document_id": chunk["document_id"],
            "source": chunk["source"],
            "section": chunk["section"],
            "chunk_index": chunk["chunk_index"],
            "character_count": chunk["character_count"]
        }

        metadatas.append(metadata)

    if not ids:
        return 0

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    return len(ids)

def get_collection_count() -> int:
    collection = get_collection()
    return collection.count()

def reset_collection():
    client = get_client()
    client.delete_collection(name=COLLECTION_NAME)

if __name__ == "__main__":
    model = load_embedding_model()
    chunks = build_chunks("data/policies")
    embedded_chunks = embed_chunks(chunks, model)
    print("Records before:", get_collection_count())
    stored_count = store_chunks(embedded_chunks)
    print("Chunks submitted:", stored_count)
    print("Records after:", get_collection_count())