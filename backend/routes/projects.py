"""
Research project management routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database.connection import get_db
from database.models import User, ResearchProject, ResearchPaper, Conversation
from models.project_schemas import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectDetailResponse
from auth.dependencies import get_current_user

router = APIRouter()


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new research project.
    
    Requires authentication.
    """
    new_project = ResearchProject(
        user_id=current_user.id,
        project_name=project_data.project_name,
        description=project_data.description
    )
    
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    
    return new_project


@router.get("/", response_model=List[ProjectResponse])
def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all projects owned by the current user.
    
    Requires authentication.
    """
    projects = db.query(ResearchProject).filter(
        ResearchProject.user_id == current_user.id
    ).order_by(ResearchProject.updated_at.desc()).all()
    
    return projects


@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific project with details.
    
    Requires authentication and ownership.
    """
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Count related items
    paper_count = db.query(ResearchPaper).filter(
        ResearchPaper.project_id == project_id
    ).count()
    
    conversation_count = db.query(Conversation).filter(
        Conversation.project_id == project_id
    ).count()
    
    # Convert to response model
    project_dict = {
        "id": project.id,
        "user_id": project.user_id,
        "project_name": project.project_name,
        "description": project.description,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
        "paper_count": paper_count,
        "conversation_count": conversation_count
    }
    
    return project_dict


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a research project.
    
    Requires authentication and ownership.
    """
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Update fields if provided
    if project_data.project_name is not None:
        project.project_name = project_data.project_name
    if project_data.description is not None:
        project.description = project_data.description
    
    db.commit()
    db.refresh(project)
    
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a research project.
    
    Requires authentication and ownership.
    Cascades to delete related papers and conversations.
    """
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    db.delete(project)
    db.commit()
    
    return None
