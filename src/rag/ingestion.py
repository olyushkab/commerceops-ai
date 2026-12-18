from pathlib import Path

def load_documents(directory: str) -> list:
    path = Path(directory)

    if not path.exists():
        raise FileNotFoundError("Directory does not exist")
    
    if not path.is_dir():
        raise NotADirectoryError("This is not a directory")

    documents = []
    files = sorted(path.glob("*.md"))
    for file in files:
        text = file.read_text(encoding="utf-8").strip()
        if not text:
            continue
        file_name = file.stem
        full_file_name = file.name
        doc = {}
        doc["document_id"] = file_name
        doc["source"] = full_file_name
        doc["content"] = text
        documents.append(doc)
    return documents

if __name__=="__main__":
    documents = load_documents("data/policies")
    print(len(documents))

    for doc in documents:
        print(doc["document_id"])
        print(doc["source"])
        print(len(doc["content"]))
        print(doc["content"][:100])