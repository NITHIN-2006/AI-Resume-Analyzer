from typing import Optional
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId

from app.database.mongo_client import get_database
from app.models.interview_model import InterviewModel


class InterviewRepository:
    """Encapsulates all Mongo access for the interviews collection."""

    def __init__(self):
        self.collection = get_database()[InterviewModel.collection_name]

    async def create_interview(
        self,
        user_id: str,
        job_title: str,
        years_of_experience: int,
        job_description: str,
        difficulty: str,
        total_questions: int,
    ) -> dict:
        doc = InterviewModel.new_interview_doc(
            user_id, job_title, years_of_experience, job_description, difficulty, total_questions
        )
        result = await self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def find_by_id(self, interview_id: str) -> Optional[dict]:
        try:
            oid = ObjectId(interview_id)
        except InvalidId:
            return None
        return await self.collection.find_one({"_id": oid})

    async def find_by_user(self, user_id: str, limit: int = 20) -> list[dict]:
        cursor = self.collection.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def append_question_answer(
        self, interview_id: str, question: str, answer: Optional[str], evaluation: Optional[dict]
    ) -> Optional[dict]:
        try:
            oid = ObjectId(interview_id)
        except InvalidId:
            return None

        entry = {"question": question, "answer": answer, "evaluation": evaluation}
        await self.collection.update_one(
            {"_id": oid},
            {
                "$push": {"questions": entry},
                "$set": {"updated_at": datetime.now(timezone.utc)},
            },
        )
        return await self.collection.find_one({"_id": oid})

    async def update_weak_areas(self, interview_id: str, weak_areas: list[str]) -> Optional[dict]:
        try:
            oid = ObjectId(interview_id)
        except InvalidId:
            return None

        await self.collection.update_one(
            {"_id": oid},
            {"$set": {"weak_areas": weak_areas, "updated_at": datetime.now(timezone.utc)}},
        )
        return await self.collection.find_one({"_id": oid})

    async def complete_interview(self, interview_id: str, final_report: dict) -> Optional[dict]:
        try:
            oid = ObjectId(interview_id)
        except InvalidId:
            return None

        await self.collection.update_one(
            {"_id": oid},
            {
                "$set": {
                    "status": "completed",
                    "final_report": final_report,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )
        return await self.collection.find_one({"_id": oid})