from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal


class CreateEventRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    event_type: Literal["interview", "goal", "custom"] = "custom"
    event_date: datetime
    description: Optional[str] = None
    related_interview_id: Optional[str] = None


class UpdateEventRequest(BaseModel):
    title: Optional[str] = None
    event_date: Optional[datetime] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class CreateTodoRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Literal["low", "medium", "high"] = "medium"


class UpdateTodoRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Optional[Literal["low", "medium", "high"]] = None
    status: Optional[Literal["pending", "done"]] = None