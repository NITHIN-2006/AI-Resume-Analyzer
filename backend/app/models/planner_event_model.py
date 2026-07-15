from datetime import datetime, timezone
from typing import Optional


class PlannerEventModel:
    """Represents a calendar entry — either an interview date or a personal goal."""

    collection_name = "planner_events"

    @staticmethod
    def new_event_doc(
        user_id: str,
        title: str,
        event_type: str,  # "interview" | "goal" | "custom"
        event_date: datetime,
        description: Optional[str] = None,
        related_interview_id: Optional[str] = None,
    ) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "user_id": user_id,
            "title": title,
            "event_type": event_type,
            "event_date": event_date,
            "description": description,
            "related_interview_id": related_interview_id,  # links back to interviews collection, if applicable
            "completed": False,
            "created_at": now,
            "updated_at": now,
        }

    @staticmethod
    def to_public_dict(event: dict) -> dict:
        return {
            "id": str(event["_id"]),
            "title": event["title"],
            "event_type": event["event_type"],
            "event_date": event["event_date"],
            "description": event.get("description"),
            "related_interview_id": event.get("related_interview_id"),
            "completed": event.get("completed", False),
            "created_at": event["created_at"],
            "updated_at": event["updated_at"],
        }