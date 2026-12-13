from pathlib import Path
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)


def ingest_file(filepath: Path, doc_id: str) -> list[Document]:
    suffix = filepath.suffix.lower()

    if suffix == ".pdf":
        docs = _load_pdf(filepath)
    elif suffix in (".docx", ".doc"):
        docs = _load_docx(filepath)
    elif suffix == ".txt":
        docs = _load_txt(filepath)
    elif suffix == ".pptx":
        docs = _load_pptx(filepath)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    for doc in docs:
        doc.metadata["doc_id"] = doc_id
        doc.metadata["source"] = filepath.name

    return _splitter.split_documents(docs)


def _load_pdf(filepath: Path) -> list[Document]:
    from langchain_community.document_loaders import PyPDFLoader
    return PyPDFLoader(str(filepath)).load()


def _load_docx(filepath: Path) -> list[Document]:
    from langchain_community.document_loaders import Docx2txtLoader
    return Docx2txtLoader(str(filepath)).load()


def _load_txt(filepath: Path) -> list[Document]:
    from langchain_community.document_loaders import TextLoader
    return TextLoader(str(filepath), encoding="utf-8").load()


def _load_pptx(filepath: Path) -> list[Document]:
    from pptx import Presentation
    prs = Presentation(str(filepath))
    docs = []
    for i, slide in enumerate(prs.slides):
        text_parts = [
            shape.text
            for shape in slide.shapes
            if hasattr(shape, "text") and shape.text.strip()
        ]
        content = "\n".join(text_parts).strip()
        if content:
            docs.append(Document(page_content=content, metadata={"page": i + 1}))
    return docs
