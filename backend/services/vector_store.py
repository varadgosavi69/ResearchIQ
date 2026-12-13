"""
Project-scoped FAISS vector index for ResearchIQ.

Each project gets its own FAISS index persisted under
backend/vector_indices/{project_id}/.
"""

import json
import os
from pathlib import Path
from typing import List

import faiss
import numpy as np

from services.rag import get_embeddings

# Base directory for all persisted indices (relative to this file's parent's parent,
# i.e. backend/).
_BASE_DIR = Path(__file__).resolve().parent.parent / "vector_indices"


def _index_dir(project_id: int) -> Path:
    return _BASE_DIR / str(project_id)


def _index_path(project_id: int) -> Path:
    return _index_dir(project_id) / "index.faiss"


def _meta_path(project_id: int) -> Path:
    return _index_dir(project_id) / "metadata.json"


def _embed(texts: List[str]) -> np.ndarray:
    """Return a float32 numpy array of shape (n, dim)."""
    embeddings = get_embeddings()
    vectors = embeddings.embed_documents(texts)
    return np.array(vectors, dtype=np.float32)


def _load(project_id: int):
    """Load index and metadata from disk. Returns (faiss_index, metadata_list)."""
    index = faiss.read_index(str(_index_path(project_id)))
    with open(_meta_path(project_id), "r", encoding="utf-8") as f:
        metadata = json.load(f)
    return index, metadata


def _save(project_id: int, index, metadata: list) -> None:
    """Persist index and metadata to disk."""
    _index_dir(project_id).mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(_index_path(project_id)))
    with open(_meta_path(project_id), "w", encoding="utf-8") as f:
        json.dump(metadata, f)


def add_chunks(project_id: int, chunks: List[dict]) -> None:
    """Embed chunks and add to (or create) the project's FAISS index.

    Each chunk dict must have keys: text, paper_id, filename, page_number.
    """
    if not chunks:
        return

    texts = [c["text"] for c in chunks]
    vectors = _embed(texts)
    dim = vectors.shape[1]

    # Load existing index + metadata, or create new ones.
    if _index_path(project_id).exists():
        index, metadata = _load(project_id)
    else:
        index = faiss.IndexFlatL2(dim)
        metadata = []

    index.add(vectors)
    # Append one metadata entry per chunk (order matches vector positions).
    for chunk in chunks:
        metadata.append({
            "text": chunk["text"],
            "paper_id": chunk["paper_id"],
            "filename": chunk["filename"],
            "page_number": chunk["page_number"],
        })

    _save(project_id, index, metadata)


def search(project_id: int, query: str, k: int = 5) -> List[dict]:
    """Return up to k nearest chunks for the query.

    Each result dict has: text, paper_id, filename, page_number, score.
    Returns [] if no index exists for the project.
    """
    if not _index_path(project_id).exists():
        return []

    index, metadata = _load(project_id)
    if index.ntotal == 0:
        return []

    embeddings = get_embeddings()
    query_vec = np.array([embeddings.embed_query(query)], dtype=np.float32)

    actual_k = min(k, index.ntotal)
    distances, indices = index.search(query_vec, actual_k)

    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx < 0:
            continue
        entry = dict(metadata[idx])
        entry["score"] = float(dist)
        results.append(entry)

    return results


def delete_paper(project_id: int, paper_id: int) -> None:
    """Remove all vectors whose metadata has paper_id == paper_id.

    Rebuilds the index without those vectors. No-op if index does not exist.
    """
    if not _index_path(project_id).exists():
        return

    _, metadata = _load(project_id)

    surviving = [m for m in metadata if m["paper_id"] != paper_id]

    if not surviving:
        # No chunks remain — remove the index files entirely.
        _index_path(project_id).unlink(missing_ok=True)
        _meta_path(project_id).unlink(missing_ok=True)
        return

    # Re-embed only surviving chunks and rebuild.
    texts = [m["text"] for m in surviving]
    vectors = _embed(texts)
    dim = vectors.shape[1]

    new_index = faiss.IndexFlatL2(dim)
    new_index.add(vectors)

    _save(project_id, new_index, surviving)
