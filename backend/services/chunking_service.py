from typing import List


def chunk_page(
    page_text: str,
    paper_id: int,
    filename: str,
    page_number: int,
    chunk_size: int = 500,
    overlap: int = 50,
) -> List[dict]:
    """Split page_text into overlapping word-based chunks with source metadata."""
    if not page_text or not page_text.strip():
        return []

    words = page_text.split()
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        chunks.append(
            {
                "text": " ".join(chunk_words),
                "paper_id": paper_id,
                "filename": filename,
                "page_number": page_number,
            }
        )
        if end >= len(words):
            break
        start = end - overlap

    return chunks
