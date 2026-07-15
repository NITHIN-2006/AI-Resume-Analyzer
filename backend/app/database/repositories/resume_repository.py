from typing import Optional
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId

from app.database.mongo_client import get_database
from app.models.resume_model import ResumeModel


class ResumeRepository:
    """Encapsulates all Mongo access for the resumes collection."""

    def __init__(self):
        self.collection = get_database()[ResumeModel.collection_name]

    async def create_resume(
        self,
        user_id: str,
        filename: str,
        raw_text: str,
        parsed_data: dict,
        job_description: str,
    ) -> dict:
        doc = ResumeModel.new_resume_doc(user_id, filename, raw_text, parsed_data, job_description)
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def update_analysis_result(self, resume_id: str, analysis_result: dict) -> Optional[dict]:
        try:
            oid = ObjectId(resume_id)
        except InvalidId:
            return None

        await self.collection.update_one(
            {"_id": oid},
            {"$set": {"analysis_result": analysis_result, "updated_at": datetime.now(timezone.utc)}},
        )
        return await self.collection.find_one({"_id": oid})

    async def find_by_id(self, resume_id: str) -> Optional[dict]:
        try:
            oid = ObjectId(resume_id)
        except InvalidId:
            return None
        return await self.collection.find_one({"_id": oid})

    async def find_by_user(self, user_id: str, limit: int = 20) -> list[dict]:
        cursor = self.collection.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
        return await cursor.to_list(length=limit)