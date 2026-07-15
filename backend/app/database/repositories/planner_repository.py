from typing import Optional
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId

from app.database.mongo_client import get_database
from app.models.planner_event_model import PlannerEventModel


class PlannerRepository:
    """Encapsulates all Mongo access for the planner_events collection."""

    def __init__(self):
        self.collection = get_database()[PlannerEventModel.collection_name]

    async def create_event(
        self,
        user_id: str,
        title: str,
        event_type: str,
        event_date: datetime,
        description: Optional[str] = None,
        related_interview_id: Optional[str] = None,
    ) -> dict:
        doc = PlannerEventModel.new_event_doc(
            user_id, title, event_type, event_date, description, related_interview_id
        )
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def find_by_id(self, event_id: str) -> Optional[dict]:
        try:
            oid = ObjectId(event_id)
        except InvalidId:
            return None
        return await self.collection.find_one({"_id": oid})

    async def find_by_user(
        self,
        user_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        event_type: Optional[str] = None,
        limit: int = 100,
    ) -> list[dict]:
        query = {"user_id": user_id}

        if start_date or end_date:
            query["event_date"] = {}
            if start_date:
                query["event_date"]["$gte"] = start_date
            if end_date:
                query["event_date"]["$lte"] = end_date

        if event_type:
            query["event_type"] = event_type

        cursor = self.collection.find(query).sort("event_date", 1).limit(limit)
        return await cursor.to_list(length=limit)

    async def update_event(self, event_id: str, updates: dict) -> Optional[dict]:
        try:
            oid = ObjectId(event_id)
        except InvalidId:
            return None

        updates["updated_at"] = datetime.now(timezone.utc)
        await self.collection.update_one({"_id": oid}, {"$set": updates})
        return await self.collection.find_one({"_id": oid})

    async def delete_event(self, event_id: str) -> bool:
        try:
            oid = ObjectId(event_id)
        except InvalidId:
            return False
        result = await self.collection.delete_one({"_id": oid})
        return result.deleted_count > 0