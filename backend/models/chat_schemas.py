from pydantic import BaseModel
from typing import List

class ChatRequest(BaseModel):
    question: str

class Citation(BaseModel):
    paper_id: int
    filename: str
    page: int
    snippet: str   # first 200 chars of the chunk text

class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]
