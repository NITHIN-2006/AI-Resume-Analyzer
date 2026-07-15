from pydantic import BaseModel, Field
from typing import Optional, Literal


class StartInterviewRequest(BaseModel):
    job_title: str = Field(..., min_length=2, max_length=150)
    years_of_experience: int = Field(..., ge=0, le=50)
    job_description: str = Field(..., min_length=10)
    difficulty: Literal["Easy", "Medium", "Hard"] = "Medium"
    total_questions: int = Field(default=5, ge=1, le=20)


class SubmitAnswerRequest(BaseModel):
    interview_id: str
    answer: str = Field(..., min_length=1)


class InterviewIdParam(BaseModel):
    interview_id: str