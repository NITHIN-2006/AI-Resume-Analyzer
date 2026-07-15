from datetime import datetime, timezone
from typing import Optional


class TodoModel:
    """Represents a single todo item in the 'todos' collection."""

    collection_name = "todos"

    @staticmethod
    def new_todo_doc(
        user_id: str,
        title: str,
        description: Optional[str] = None,
        due_date: Optional[datetime] = None,
        priority: str = "medium",  # "low" | "medium" | "high"
    ) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "user_id": user_id,
            "title": title,
            "description": description,
            "due_date": due_date,
            "priority": priority,
            "status": "pending",  # "pending" | "done"
            "created_at": now,
            "updated_at": now,
        }

    @staticmethod
    def to_public_dict(todo: dict) -> dict:
        return {
            "id": str(todo["_id"]),
            "title": todo["title"],
            "description": todo.get("description"),
            "due_date": todo.get("due_date"),
            "priority": todo.get("priority", "medium"),
            "status": todo["status"],
            "created_at": todo["created_at"],
            "updated_at": todo["updated_at"],
        }