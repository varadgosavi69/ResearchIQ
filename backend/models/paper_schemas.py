from pydantic import BaseModel
from datetime import datetime
from typing import List


class PaperOut(BaseModel):
    id: int
    project_id: int
    filename: str
    page_count: int
    created_at: datetime
    model_config = {"from_attributes": True}


class PaperListOut(BaseModel):
    papers: List[PaperOut]
    total: int
