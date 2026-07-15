from fastapi import APIRouter, HTTPException, status, Depends

from app.schemas.auth_schemas import RegisterRequest, LoginRequest, RefreshRequest, UserPublic
from app.schemas.common_schemas import APIResponse
from app.auth.password_handler import hash_password, verify_password
from app.auth.jwt_handler import create_access_token, create_refresh_token, decode_token, verify_token_type
from app.auth.dependencies import get_current_user
from app.database.repositories.user_repository import UserRepository
from app.models.user_model import UserModel
from app.schemas.auth_schemas import (
    RegisterRequest, LoginRequest, RefreshRequest, UserPublic, ChangePasswordRequest,
)
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest):
    user_repo = UserRepository()

    existing = await user_repo.find_by_email(payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(payload.password)
    user = await user_repo.create_user(payload.name, payload.email, hashed)

    access_token = create_access_token(str(user["_id"]))
    refresh_token = create_refresh_token(str(user["_id"]))

    return APIResponse(
        success=True,
        message="Registered successfully",
        data={
            "user": UserModel.to_public_dict(user),
            "access_token": access_token,
            "refresh_token": refresh_token,
        },
    )


@router.post("/login", response_model=APIResponse)
async def login(payload: LoginRequest):
    user_repo = UserRepository()
    user = await user_repo.find_by_email(payload.email)

    if not user or not verify_password(payload.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token(str(user["_id"]))
    refresh_token = create_refresh_token(str(user["_id"]))

    return APIResponse(
        success=True,
        message="Login successful",
        data={
            "user": UserModel.to_public_dict(user),
            "access_token": access_token,
            "refresh_token": refresh_token,
        },
    )


@router.post("/refresh", response_model=APIResponse)
async def refresh_token(payload: RefreshRequest):
    decoded = decode_token(payload.refresh_token)
    if decoded is None or not verify_token_type(decoded, "refresh"):
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

    new_access_token = create_access_token(decoded["sub"])
    return APIResponse(
        success=True,
        message="Token refreshed",
        data={"access_token": new_access_token},
    )


@router.get("/me", response_model=APIResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return APIResponse(
        success=True,
        message="Current user fetched",
        data=UserModel.to_public_dict(current_user),
    )
@router.put("/change-password", response_model=APIResponse)
async def change_password(
    payload: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user),
):
    if not verify_password(payload.current_password, current_user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Current password is incorrect")

    if payload.current_password == payload.new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be different")

    user_repo = UserRepository()
    new_hashed = hash_password(payload.new_password)
    await user_repo.update_password(str(current_user["_id"]), new_hashed)

    return APIResponse(success=True, message="Password changed successfully", data=None, errors=None)