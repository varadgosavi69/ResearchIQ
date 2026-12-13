import io
import pytest
import fitz
from fastapi.testclient import TestClient
from main import app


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
    """Register a user and return a JWT token."""
    client.post("/api/auth/register", json={
        "full_name": "Test User",
        "email": email,
        "password": password
    })
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]


def create_project(client: TestClient, token: str, name: str = "Test Project") -> int:
    """Create a project and return its id."""
    resp = client.post(
        "/api/projects/",
        json={"project_name": name, "description": ""},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_upload_pdf_success(client):
    token = register_and_login(client, "uploader@example.com")
    project_id = create_project(client, token)
    pdf_bytes = make_pdf_bytes("Page content")
    resp = client.post(
        f"/api/projects/{project_id}/papers/",
        files=[("files", ("test.pdf", io.BytesIO(pdf_bytes), "application/pdf"))],
        headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 201
    data = resp.json()
    assert len(data) == 1
    assert data[0]["filename"] == "test.pdf"
    assert data[0]["page_count"] == 1
    assert data[0]["project_id"] == project_id


def test_list_papers(client):
    token = register_and_login(client, "lister@example.com")
    project_id = create_project(client, token)
    pdf_bytes = make_pdf_bytes()
    for name in ["a.pdf", "b.pdf"]:
        client.post(
            f"/api/projects/{project_id}/papers/",
            files=[("files", (name, io.BytesIO(pdf_bytes), "application/pdf"))],
            headers={"Authorization": f"Bearer {token}"}
        )
    resp = client.get(
        f"/api/projects/{project_id}/papers/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert len(data["papers"]) == 2


def test_delete_paper(client):
    token = register_and_login(client, "deleter@example.com")
    project_id = create_project(client, token)
    pdf_bytes = make_pdf_bytes()
    upload_resp = client.post(
        f"/api/projects/{project_id}/papers/",
        files=[("files", ("del.pdf", io.BytesIO(pdf_bytes), "application/pdf"))],
        headers={"Authorization": f"Bearer {token}"}
    )
    assert upload_resp.status_code == 201
    paper_id = upload_resp.json()[0]["id"]
    del_resp = client.delete(
        f"/api/projects/{project_id}/papers/{paper_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert del_resp.status_code == 204
    list_resp = client.get(
        f"/api/projects/{project_id}/papers/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert list_resp.json()["total"] == 0


def test_nonowner_blocked(client):
    token1 = register_and_login(client, "owner@example.com")
    token2 = register_and_login(client, "other@example.com")
    project_id = create_project(client, token1)
    pdf_bytes = make_pdf_bytes()
    resp = client.post(
        f"/api/projects/{project_id}/papers/",
        files=[("files", ("x.pdf", io.BytesIO(pdf_bytes), "application/pdf"))],
        headers={"Authorization": f"Bearer {token2}"}
    )
    assert resp.status_code == 404


def test_invalid_file_type_rejected(client):
    token = register_and_login(client, "badfile@example.com")
    project_id = create_project(client, token)
    resp = client.post(
        f"/api/projects/{project_id}/papers/",
        files=[("files", ("note.txt", io.BytesIO(b"hello"), "text/plain"))],
        headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 400
