import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from models.schemas import DocumentInfo
from services.ingestion import ingest_file
from services.rag import get_embeddings
from storage.vector_store import add_document, remove_document, get_doc_metadata
import aiofiles

router = APIRouter()

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt", ".pptx"}
MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB — beyond any reasonable paper/deck


@router.post("/upload", response_model=DocumentInfo)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "No filename provided.")
    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            400, f"Unsupported type '{suffix}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Read with a hard ceiling — a huge upload would otherwise be embedded in
    # full, which is both a memory risk and an embedding-cost risk.
    raw = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File is larger than 25 MB.")

    doc_id = str(uuid.uuid4())
    filepath = UPLOAD_DIR / f"{doc_id}{suffix}"

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(raw)

    try:
        chunks = ingest_file(filepath, doc_id)
        embeddings = get_embeddings()
        metadata = {
            "id": doc_id,
            "filename": file.filename,
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
            "chunk_count": len(chunks),
            "file_type": suffix.lstrip("."),
        }
        add_document(doc_id, metadata, chunks, embeddings)
    except Exception as e:
        filepath.unlink(missing_ok=True)
        raise HTTPException(500, f"Failed to process document: {e}")

    return DocumentInfo(**metadata)


@router.get("/", response_model=list[DocumentInfo])
def list_documents():
    return [DocumentInfo(**m) for m in get_doc_metadata().values()]


@router.delete("/{doc_id}")
def delete_document(doc_id: str):
    try:
        embeddings = get_embeddings()
    except RuntimeError:
        embeddings = None

    if not remove_document(doc_id, embeddings):
        raise HTTPException(404, "Document not found")

    for f in UPLOAD_DIR.glob(f"{doc_id}.*"):
        f.unlink(missing_ok=True)

    return {"message": "Document deleted"}
