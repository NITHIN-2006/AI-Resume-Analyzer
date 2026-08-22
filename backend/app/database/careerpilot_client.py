from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

_careerpilot_client: AsyncIOMotorClient | None = None


def get_careerpilot_client() -> AsyncIOMotorClient:
    global _careerpilot_client
    if _careerpilot_client is None:
        _careerpilot_client = AsyncIOMotorClient(settings.careerpilot_mongodb_url)
    return _careerpilot_client


def get_careerpilot_database():
    return get_careerpilot_client()[settings.careerpilot_mongodb_db_name]