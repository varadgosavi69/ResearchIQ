import logging
import os
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from database.connection import get_db
from database.models import ResearchProject, Paper, PaperPage, User
from models.paper_schemas import PaperOut, PaperListOut
from auth.dependencies import get_current_user
from services.pdf_service import validate_pdf, save_pdf, extract_pages
from services import chunking_service, vector_store

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=List[PaperOut], status_code=status.HTTP_201_CREATED)
def upload_papers(
    project_id: int,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload one or more PDF files to a project."""
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    result = []
    all_chunks = []
    for upload_file in files:
        validate_pdf(upload_file)
        file_bytes = upload_file.file.read()
        if len(file_bytes) > 20 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File exceeds 20 MB limit")
        file_path = save_pdf(file_bytes, upload_file.filename, project_id)
        pages_data = extract_pages(file_path)
        paper = Paper(
            project_id=project_id,
            filename=upload_file.filename,
            file_path=file_path,
            page_count=len(pages_data)
        )
        db.add(paper)
        db.flush()
        for page_number, text in pages_data:
            page_row = PaperPage(
                paper_id=paper.id,
                page_number=page_number,
                text=text
            )
            db.add(page_row)
            chunks = chunking_service.chunk_page(
                page_text=text,
                paper_id=paper.id,
                filename=upload_file.filename,
                page_number=page_number,
            )
            all_chunks.extend(chunks)
        db.commit()
        db.refresh(paper)
        result.append(paper)

    try:
        vector_store.add_chunks(project_id, all_chunks)
    except Exception as exc:
        logger.warning("Indexing failed for project %s: %s", project_id, exc)

    return result


@router.get("/", response_model=PaperListOut)
def list_papers(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all papers for a project."""
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    papers = db.query(Paper).filter(Paper.project_id == project_id).all()
    return PaperListOut(papers=papers, total=len(papers))


@router.delete("/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_paper(
    project_id: int,
    paper_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a paper and its physical file."""
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id,
        ResearchProject.user_id == current_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    paper = db.query(Paper).filter(
        Paper.id == paper_id,
        Paper.project_id == project_id
    ).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    if os.path.exists(paper.file_path):
        os.remove(paper.file_path)
    try:
        vector_store.delete_paper(project_id, paper_id)
    except Exception as exc:
        logger.warning("Failed to remove vectors for paper %s in project %s: %s", paper_id, project_id, exc)
    db.delete(paper)
    db.commit()
    return None
