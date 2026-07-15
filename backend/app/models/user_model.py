from datetime import datetime, timezone
from typing import Optional
from bson import ObjectId


class UserModel:
    """Represents the shape of a user document in the 'users' collection."""

    collection_name = "users"

    @staticmethod
    def new_user_doc(name: str, email: str, hashed_password: str) -> dict:
        now = datetime.now(timezone.utc)
        return {
            "name": name,
            "email": email,
            "password": hashed_password,
            "created_at": now,
            "updated_at": now,
            "interview_history": [],
            "resume_history": [],
        }

    @staticmethod
    def to_public_dict(user: dict) -> dict:
        """Strip sensitive fields before returning a user to the client."""
        return {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "created_at": user["created_at"],
            "updated_at": user["updated_at"],
        }