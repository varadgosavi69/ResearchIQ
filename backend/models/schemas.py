from pydantic import BaseModel, Field
from typing import Optional


class DocumentInfo(BaseModel):
    id: str
    filename: str
    uploaded_at: str
    chunk_count: int
    file_type: str


class HistoryMessage(BaseModel):
    role: str
    content: str


class QueryRequest(BaseModel):
    # Bounds keep an unauthenticated endpoint from driving unbounded retrieval
    # and prompt cost.
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    history: list[HistoryMessage] = Field(default_factory=list, max_length=50)


class Citation(BaseModel):
    document: str
    page: Optional[int] = None
    excerpt: str


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
