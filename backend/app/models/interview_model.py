from datetime import datetime, timezone
from typing import Optional


class InterviewModel:
    """Represents the shape of an interview session document in the 'interviews' collection."""

    collection_name = "interviews"

    @staticmethod
    def new_interview_doc(
        user_id: str,
        job_title: str,
        years_of_experience: int,
        job_description: str,
        difficulty: str,
        total_questions: int,
    ) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "user_id": user_id,
            "job_title": job_title,
            "years_of_experience": years_of_experience,
            "job_description": job_description,
            "difficulty": difficulty,
            "total_questions": total_questions,
            "questions": [],       # list of {question, answer, evaluation}
            "weak_areas": [],      # accumulated from evaluations, feeds into next question prompt
            "status": "in_progress",  # in_progress | completed
            "final_report": None,
            "created_at": now,
            "updated_at": now,
        }

    @staticmethod
    def to_public_dict(interview: dict) -> dict:
        return {
            "id": str(interview["_id"]),
            "job_title": interview["job_title"],
            "years_of_experience": interview["years_of_experience"],
            "difficulty": interview["difficulty"],
            "total_questions": interview["total_questions"],
            "questions": interview["questions"],
            "status": interview["status"],
            "final_report": interview.get("final_report"),
            "created_at": interview["created_at"],
            "updated_at": interview["updated_at"],
        }