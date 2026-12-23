def fixed_size_chunking(text: str, chunk_size: int = 300) -> list:
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    chunks = []
    for i in range(0,len(text),chunk_size):
        chunk = text[i:i+chunk_size]
        chunks.append(chunk)
    return chunks


def overlapping_chunking(text: str, chunk_size: int = 300, overlap: int = 50) -> list:
    if chunk_size <= 0:
        raise ValueError("Chunk size cannot be zero or negative")
    if overlap < 0:
        raise ValueError("Overlap cannot be negative")
    if overlap >= chunk_size:
        raise ValueError("overlap cannot be larger or equal than chunk size")
    
    step_size = chunk_size - overlap
    chunks = []
    for i in range(0,len(text),step_size):
        chunk = text[i:i+chunk_size]
        chunks.append(chunk)

        if i + chunk_size >= len(text):
            break
    return chunks


def section_based_chunking(text: str) -> list:
    chunks = []

    current_section = "Introduction"
    current_lines = []

    for line in text.splitlines():

        # Skip document titles
        if line.startswith("# "):
            continue

        # Detect a new section
        if line.startswith("## "):

            content = "\n".join(current_lines).strip()

            if content:
                chunks.append({
                    "section": current_section,
                    "content": content
                })

            current_section = line.removeprefix("## ").strip()
            current_lines = []

        else:
            current_lines.append(line)

    # Save the final section
    content = "\n".join(current_lines).strip()

    if content:
        chunks.append({
            "section": current_section,
            "content": content
        })

    return chunks


if __name__ == "__main__":
    from src.rag.ingestion import load_documents

    documents = load_documents("data/policies")
    text = documents[0]["content"]

    fixed_chunks = fixed_size_chunking(text)
    overlapping_chunks = overlapping_chunking(text)
    section_chunks = section_based_chunking(text)

    print("\n--- FIXED-SIZE CHUNKING ---")
    print(f"Total chunks: {len(fixed_chunks)}")

    for i, chunk in enumerate(fixed_chunks, start=1):
        print(f"\nChunk {i} ({len(chunk)} characters):")
        print(chunk)

    print("\n--- OVERLAPPING CHUNKING ---")
    print(f"Total chunks: {len(overlapping_chunks)}")

    for i, chunk in enumerate(overlapping_chunks, start=1):
        print(f"\nChunk {i} ({len(chunk)} characters):")
        print(chunk)

    print("\n--- SECTION-BASED CHUNKING ---")
    print(f"Total chunks: {len(section_chunks)}")

    for i, chunk in enumerate(section_chunks, start=1):
        print(f"\nChunk {i}: {chunk['section']}")
        print(f"Characters: {len(chunk['content'])}")
        print(chunk["content"])