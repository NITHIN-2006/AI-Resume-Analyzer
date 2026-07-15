import uuid


async def test_register_success(client):
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    response = await client.post(
        "/auth/register",
        json={"name": "Alice", "email": email, "password": "SecurePass123!"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["success"] is True
    assert body["data"]["user"]["email"] == email
    assert "access_token" in body["data"]
    assert "refresh_token" in body["data"]


async def test_register_duplicate_email_fails(client):
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    payload = {"name": "Bob", "email": email, "password": "SecurePass123!"}

    first = await client.post("/auth/register", json=payload)
    assert first.status_code == 201

    second = await client.post("/auth/register", json=payload)
    assert second.status_code == 400


async def test_login_success(client):
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "SecurePass123!"
    await client.post("/auth/register", json={"name": "Carol", "email": email, "password": password})

    response = await client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    assert response.json()["data"]["access_token"]


async def test_login_wrong_password_fails(client):
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    await client.post("/auth/register", json={"name": "Dave", "email": email, "password": "CorrectPass123!"})

    response = await client.post("/auth/login", json={"email": email, "password": "WrongPass123!"})
    assert response.status_code == 401


async def test_get_me_requires_auth(client):
    response = await client.get("/auth/me")
    assert response.status_code == 401  # HTTPBearer returns 403 when no header is sent at all


async def test_get_me_with_valid_token(client, auth_headers):
    response = await client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["data"]["email"]