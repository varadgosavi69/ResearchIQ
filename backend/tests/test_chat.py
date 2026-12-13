"""
Tests for the project chat endpoint.

Gemini (rag.answer_question) and vector_store.search are mocked so no real
LLM or embedding calls are made.
"""
import io
import pytest
import fitz
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app


# ---------------------------------------------------------------------------
# Helpers (identical style to test_papers.py)
# ---------------------------------------------------------------------------

def make_pdf_bytes(text: str = "Hello world") -> bytes:
    """Generate a minimal valid PDF in memory using PyMuPDF."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    buf = io.BytesIO()
    doc.save(buf)
    doc.close()
    return buf.getvalue()


def register_and_login(client: TestClient, email: str, password: str = "Password123!") -> str:
    client.post("/api/auth/register", json={
        "full_name": "Test User",
        "email": email,
        "password": password,
    })
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]


def create_project(client: TestClient, token: str, name: str = "Chat Project") -> int:
    resp = client.post(
        "/api/projects/",
        json={"project_name": name, "description": ""},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def upload_pdf(client: TestClient, token: str, project_id: int) -> dict:
    """Upload a small generated PDF and return the first paper object."""
    pdf_bytes = make_pdf_bytes("Sample content for chat tests.")
    resp = client.post(
        f"/api/projects/{project_id}/papers/",
        files=[("files", ("sample.pdf", io.BytesIO(pdf_bytes), "application/pdf"))],
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    return resp.json()[0]


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_chat_with_citations(client):
    """POST /chat with mocked search returning 2 chunks → 200 with 2 citations."""
    token = register_and_login(client, "chat_cit@example.com")
    project_id = create_project(client, token)
    paper = upload_pdf(client, token, project_id)
    paper_id = paper["id"]

    mock_chunks = [
        {
            "text": "Context from page one.",
            "paper_id": paper_id,
            "filename": "sample.pdf",
            "page_number": 1,
            "score": 0.1,
        },
        {
            "text": "Context from page two.",
            "paper_id": paper_id,
            "filename": "sample.pdf",
            "page_number": 2,
            "score": 0.2,
        },
    ]

    with patch("services.vector_store.search", return_value=mock_chunks), \
         patch("services.rag.answer_question", return_value="Mocked answer"):
        resp = client.post(
            f"/api/projects/{project_id}/chat/",
            json={"question": "What is on page one?"},
            headers={"Authorization": f"Bearer {token}"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["answer"] == "Mocked answer"
    assert len(data["citations"]) == 2
    # First citation
    assert data["citations"][0]["paper_id"] == paper_id
    assert data["citations"][0]["filename"] == "sample.pdf"
    assert data["citations"][0]["page"] == 1
    # Second citation
    assert data["citations"][1]["paper_id"] == paper_id
    assert data["citations"][1]["filename"] == "sample.pdf"
    assert data["citations"][1]["page"] == 2


def test_chat_empty_project(client):
    """POST /chat when no papers are indexed → answer contains 'No papers'."""
    token = register_and_login(client, "chat_empty@example.com")
    project_id = create_project(client, token)

    with patch("services.vector_store.search", return_value=[]):
        resp = client.post(
            f"/api/projects/{project_id}/chat/",
            json={"question": "Anything?"},
            headers={"Authorization": f"Bearer {token}"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert "No papers" in data["answer"]


def test_chat_nonowner_blocked(client):
    """Second user POSTing to first user's project receives 404."""
    token1 = register_and_login(client, "chat_owner@example.com")
    token2 = register_and_login(client, "chat_other@example.com")
    project_id = create_project(client, token1)

    with patch("services.vector_store.search", return_value=[]):
        resp = client.post(
            f"/api/projects/{project_id}/chat/",
            json={"question": "Who owns this?"},
            headers={"Authorization": f"Bearer {token2}"},
        )

    assert resp.status_code == 404


def test_citations_correct_page(client):
    """Citation.page must match the page_number in the chunk returned by search."""
    token = register_and_login(client, "chat_page@example.com")
    project_id = create_project(client, token)
    paper = upload_pdf(client, token, project_id)

    mock_chunks = [
        {
            "text": "Deep in chapter three.",
            "paper_id": paper["id"],
            "filename": "sample.pdf",
            "page_number": 3,
            "score": 0.05,
        }
    ]

    with patch("services.vector_store.search", return_value=mock_chunks), \
         patch("services.rag.answer_question", return_value="Mocked answer"):
        resp = client.post(
            f"/api/projects/{project_id}/chat/",
            json={"question": "What is in chapter three?"},
            headers={"Authorization": f"Bearer {token}"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert len(data["citations"]) == 1
    assert data["citations"][0]["page"] == 3
