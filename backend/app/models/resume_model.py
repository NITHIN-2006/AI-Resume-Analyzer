from datetime import datetime, timezone
from typing import Optional


class ResumeModel:
    """Represents the shape of a resume analysis document in the 'resumes' collection."""

    collection_name = "resumes"

    @staticmethod
    def new_resume_doc(
        user_id: str,
        filename: str,
        raw_text: str,
        parsed_data: dict,
        job_description: str,
        analysis_result: Optional[dict] = None,
    ) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "user_id": user_id,
            "filename": filename,
            "raw_text": raw_text,
            "parsed_data": parsed_data,        # education, experience, projects, skills, etc.
            "job_description": job_description,
            "analysis_result": analysis_result,  # ats_score, keyword_match, etc. (filled after analysis)
            "created_at": now,
            "updated_at": now,
        }

    @staticmethod
    def to_public_dict(resume: dict) -> dict:
        return {
            "id": str(resume["_id"]),
            "filename": resume["filename"],
            "parsed_data": resume["parsed_data"],
            "job_description": resume["job_description"],
            "analysis_result": resume.get("analysis_result"),
            "created_at": resume["created_at"],
            "updated_at": resume["updated_at"],
        }