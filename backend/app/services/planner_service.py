from typing import Optional
from datetime import datetime

from app.database.repositories.planner_repository import PlannerRepository
from app.database.repositories.todo_repository import TodoRepository


class PlannerService:
    """
    Business logic for calendar events and todos. Thin wrapper over the
    repositories for now — kept as a service layer so future logic
    (e.g. reminders, auto-linking interviews) has a natural home.
    """

    def __init__(self):
        self.planner_repo = PlannerRepository()
        self.todo_repo = TodoRepository()

    # ---------- Calendar events ----------

    async def create_event(
        self,
        user_id: str,
        title: str,
        event_type: str,
        event_date: datetime,
        description: Optional[str] = None,
        related_interview_id: Optional[str] = None,
    ) -> dict:
        return await self.planner_repo.create_event(
            user_id, title, event_type, event_date, description, related_interview_id
        )

    async def auto_create_interview_event(
        self, user_id: str, interview_id: str, job_title: str, event_date: datetime
    ) -> dict:
        """Called from interview_service when an interview session starts, so it auto-appears on the calendar."""
        return await self.planner_repo.create_event(
            user_id=user_id,
            title=f"Mock Interview: {job_title}",
            event_type="interview",
            event_date=event_date,
            description="Auto-created when interview session started.",
            related_interview_id=interview_id,
        )

    async def list_events(
        self,
        user_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        event_type: Optional[str] = None,
    ) -> list[dict]:
        return await self.planner_repo.find_by_user(user_id, start_date, end_date, event_type)

    async def update_event(self, event_id: str, updates: dict) -> Optional[dict]:
        clean_updates = {k: v for k, v in updates.items() if v is not None}
        if not clean_updates:
            return await self.planner_repo.find_by_id(event_id)
        return await self.planner_repo.update_event(event_id, clean_updates)

    async def delete_event(self, event_id: str) -> bool:
        return await self.planner_repo.delete_event(event_id)

    # ---------- Todos ----------

    async def create_todo(
        self,
        user_id: str,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[datetime] = None,
        priority: str = "medium",
    ) -> dict:
        return await self.todo_repo.create_todo(user_id, title, description, due_date, priority)

    async def list_todos(self, user_id: str, status: Optional[str] = None) -> list[dict]:
        return await self.todo_repo.find_by_user(user_id, status)

    async def update_todo(self, todo_id: str, updates: dict) -> Optional[dict]:
        clean_updates = {k: v for k, v in updates.items() if v is not None}
        if not clean_updates:
            return await self.todo_repo.find_by_id(todo_id)
        return await self.todo_repo.update_todo(todo_id, clean_updates)

    async def delete_todo(self, todo_id: str) -> bool:
        return await self.todo_repo.delete_todo(todo_id)


planner_service = PlannerService()