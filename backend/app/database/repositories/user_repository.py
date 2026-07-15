from typing import Optional
from bson import ObjectId
from bson.errors import InvalidId

from app.database.mongo_client import get_database
from app.models.user_model import UserModel


class UserRepository:
    """Encapsulates all Mongo access for the users collection."""

    def __init__(self):
        self.collection = get_database()[UserModel.collection_name]

    async def find_by_email(self, email: str) -> Optional[dict]:
        return await self.collection.find_one({"email": email})

    async def find_by_id(self, user_id: str) -> Optional[dict]:
        try:
            oid = ObjectId(user_id)
        except InvalidId:
            return None
        return await self.collection.find_one({"_id": oid})

    async def create_user(self, name: str, email: str, hashed_password: str) -> dict:
        doc = UserModel.new_user_doc(name, email, hashed_password)
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc
    async def update_password(self, user_id: str, new_hashed_password: str) -> None:
        from datetime import datetime, timezone
        from bson import ObjectId

        await self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"password": new_hashed_password, "updated_at": datetime.now(timezone.utc)}},
        )