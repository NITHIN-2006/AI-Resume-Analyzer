from typing import Optional
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId

from app.database.mongo_client import get_database
from app.models.todo_model import TodoModel


class TodoRepository:
    """Encapsulates all Mongo access for the todos collection."""

    def __init__(self):
        self.collection = get_database()[TodoModel.collection_name]

    async def create_todo(
        self,
        user_id: str,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[datetime] = None,
        priority: str = "medium",
    ) -> dict:
        doc = TodoModel.new_todo_doc(user_id, title, description, due_date, priority)
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def find_by_id(self, todo_id: str) -> Optional[dict]:
        try:
            oid = ObjectId(todo_id)
        except InvalidId:
            return None
        return await self.collection.find_one({"_id": oid})

    async def find_by_user(self, user_id: str, status: Optional[str] = None, limit: int = 100) -> list[dict]:
        query = {"user_id": user_id}
        if status:
            query["status"] = status

        # Pending todos first (sorted by due date), then done ones
        cursor = self.collection.find(query).sort([("status", 1), ("due_date", 1)]).limit(limit)
        return await cursor.to_list(length=limit)

    async def update_todo(self, todo_id: str, updates: dict) -> Optional[dict]:
        try:
            oid = ObjectId(todo_id)
        except InvalidId:
            return None

        updates["updated_at"] = datetime.now(timezone.utc)
        await self.collection.update_one({"_id": oid}, {"$set": updates})
        return await self.collection.find_one({"_id": oid})

    async def delete_todo(self, todo_id: str) -> bool:
        try:
            oid = ObjectId(todo_id)
        except InvalidId:
            return False
        result = await self.collection.delete_one({"_id": oid})
        return result.deleted_count > 0