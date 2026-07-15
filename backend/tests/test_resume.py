import io
import pytest

pytestmark = pytest.mark.slow  # these hit real AI calls — slow on CPU


async def test_upload_resume_requires_auth(client):
    files = {"file": ("resume.pdf", b"%PDF-1.4 fake content", "application/pdf")}
    response = await client.post("/resume/upload", files=files)
    assert response.status_code == 403


async def test_upload_rejects_bad_file_type(client, auth_headers):
    files = {"file": ("resume.txt", b"plain text resume", "text/plain")}
    response = await client.post("/resume/upload", files=files, headers=auth_headers)
    assert response.status_code == 400


async def test_upload_rejects_empty_file(client, auth_headers):
    files = {"file": ("resume.pdf", b"", "application/pdf")}
    response = await client.post("/resume/upload", files=files, headers=auth_headers)
    assert response.status_code == 400


async def test_resume_history_empty_for_new_user(client, auth_headers):
    response = await client.get("/resume/history", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["data"] == []


async def test_get_nonexistent_resume_returns_404(client, auth_headers):
    fake_id = "000000000000000000000000"
    response = await client.get(f"/resume/{fake_id}", headers=auth_headers)
    assert response.status_code == 404