from fastapi import APIRouter, Depends
from datetime import datetime, timezone

from app.auth.dependencies import get_current_user
from app.schemas.profile_schemas import UpdateProfileRequest
from app.database.repositories.user_repository import UserRepository
from app.models.user_model import UserModel
from app.utils.response_builder import success_response

router = APIRouter(tags=["profile"])


@router.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    return success_response("Profile fetched", data=UserModel.to_public_dict(current_user))


@router.put("/profile")
async def update_profile(
    payload: UpdateProfileRequest,
    current_user: dict = Depends(get_current_user),
):
    user_repo = UserRepository()
    update_fields = {"updated_at": datetime.now(timezone.utc)}

    if payload.name is not None:
        update_fields["name"] = payload.name

    await user_repo.collection.update_one(
        {"_id": current_user["_id"]}, {"$set": update_fields}
    )
    updated_user = await user_repo.find_by_id(str(current_user["_id"]))

    return success_response("Profile updated", data=UserModel.to_public_dict(updated_user))