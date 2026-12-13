from typing import Optional
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

_store: Optional[FAISS] = None
_doc_chunks: dict[str, list[Document]] = {}
_doc_metadata: dict[str, dict] = {}


def get_store() -> Optional[FAISS]:
    return _store


def get_doc_metadata() -> dict:
    return _doc_metadata


def add_document(doc_id: str, metadata: dict, chunks: list[Document], embeddings):
    global _store
    _doc_chunks[doc_id] = chunks
    _doc_metadata[doc_id] = metadata

    if _store is None:
        _store = FAISS.from_documents(chunks, embeddings)
    else:
        _store.add_documents(chunks)


def remove_document(doc_id: str, embeddings) -> bool:
    global _store
    if doc_id not in _doc_chunks:
        return False

    del _doc_chunks[doc_id]
    del _doc_metadata[doc_id]

    remaining = [chunk for chunks in _doc_chunks.values() for chunk in chunks]
    _store = FAISS.from_documents(remaining, embeddings) if remaining else None
    return True
