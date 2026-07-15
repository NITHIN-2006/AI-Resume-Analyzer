import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from main import app
import app.database.mongo_client as mongo_client_module


@pytest_asyncio.fixture(autouse=True)
async def reset_mongo_client():
    """
    Motor's client is cached globally and bound to whatever event loop existed
    when it was created. pytest-asyncio creates a fresh event loop per test
    function, so the cached client must be reset each test to avoid
    'Event loop is closed' errors on the second+ test that touches Mongo.
    """
    mongo_client_module._client = None
    yield
    if mongo_client_module._client is not None:
        mongo_client_module._client.close()
        mongo_client_module._client = None


@pytest_asyncio.fixture
async def client():
    """Async test client wired directly to the FastAPI app (no real network calls)."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def auth_headers(client):
    """
    Registers a throwaway test user and returns Authorization headers
    ready to use in subsequent requests.
    """
    import uuid
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"

    response = await client.post(
        "/auth/register",
        json={"name": "Test User", "email": email, "password": "TestPass123!"},
    )
    assert response.status_code == 201, response.text

    access_token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {access_token}"}