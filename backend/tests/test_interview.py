import pytest

pytestmark = pytest.mark.slow


async def test_start_interview_requires_auth(client):
    response = await client.post(
        "/interview/start",
        json={
            "job_title": "Backend Developer",
            "years_of_experience": 1,
            "job_description": "Python, FastAPI, MongoDB experience needed.",
            "difficulty": "Easy",
            "total_questions": 1,
        },
    )
    assert response.status_code == 403


async def test_interview_history_empty_for_new_user(client, auth_headers):
    response = await client.get("/interview/history", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["data"] == []


async def test_get_nonexistent_interview_returns_404(client, auth_headers):
    fake_id = "000000000000000000000000"
    response = await client.get(f"/interview/{fake_id}", headers=auth_headers)
    assert response.status_code == 404


async def test_start_interview_validation_rejects_bad_difficulty(client, auth_headers):
    response = await client.post(
        "/interview/start",
        json={
            "job_title": "Backend Developer",
            "years_of_experience": 1,
            "job_description": "Python, FastAPI, MongoDB experience needed.",
            "difficulty": "Impossible",  # not in Literal["Easy", "Medium", "Hard"]
            "total_questions": 1,
        },
        headers=auth_headers,
    )
    assert response.status_code == 422  # Pydantic validation error