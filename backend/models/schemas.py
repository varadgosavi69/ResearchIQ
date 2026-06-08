from pydantic import BaseModel
from typing import Optional


class DocumentInfo(BaseModel):
    id: str
    filename: str
    uploaded_at: str
    chunk_count: int
    file_type: str


class QueryRequest(BaseModel):
    question: str
    top_k: int = 5


class Citation(BaseModel):
    document: str
    page: Optional[int] = None
    excerpt: str


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
