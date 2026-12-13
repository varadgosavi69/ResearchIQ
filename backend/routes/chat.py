from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.connection import get_db
from database.models import ResearchProject, User
from auth.dependencies import get_current_user
from models.chat_schemas import ChatRequest, ChatResponse
from services import chat_service

router = APIRouter()

@router.post("/", response_model=ChatResponse)
def project_chat(
    project_id: int,
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return chat_service.chat(project_id, request.question, db)
