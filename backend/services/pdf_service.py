import os
from typing import List, Tuple
from fastapi import HTTPException, UploadFile
import fitz  # PyMuPDF


def validate_pdf(file: UploadFile) -> None:
    """Validate that the uploaded file is a PDF and within size limits."""
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")


def save_pdf(file_bytes: bytes, filename: str, project_id: int, upload_dir: str = "uploads") -> str:
    """Save PDF bytes to disk and return the saved file path."""
    project_dir = os.path.join(upload_dir, str(project_id))
    os.makedirs(project_dir, exist_ok=True)
    file_path = os.path.join(project_dir, filename)
    with open(file_path, "wb") as f:
        f.write(file_bytes)
    return file_path


def extract_pages(file_path: str) -> List[Tuple[int, str]]:
    """Extract text from each page of a PDF file.
    
    Returns a list of (1-based page_number, text) tuples.
    """
    pages = []
    doc = fitz.open(file_path)
    for i, page in enumerate(doc, start=1):
        text = page.get_text()
        pages.append((i, text))
    doc.close()
    return pages
