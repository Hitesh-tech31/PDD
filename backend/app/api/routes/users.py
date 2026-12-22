from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, File, UploadFile

from app.api.dependencies import get_current_user, get_db
from app.models.user import serialize_user_private
from app.schemas.auth import MessageResponse
from app.schemas.user import ChangePasswordRequest, UserPrivateResponse, UserUpdateRequest
from app.services import auth_service
from app.services.media_service import upload_image_to_cloudinary

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/profile", response_model=UserPrivateResponse)
async def get_profile(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    return serialize_user_private(current_user)


@router.put("/profile", response_model=UserPrivateResponse)
async def update_profile(
    payload: UserUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await auth_service.update_user_profile(db, current_user, payload)


@router.post("/upload-avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, str]:
    result = await upload_image_to_cloudinary(file, folder="rechargeme/avatars")
    await auth_service.update_user_profile(db, current_user, UserUpdateRequest(profile_image=result["url"]))
    return result


@router.put("/change-password", response_model=MessageResponse)
async def change_password(
    payload: ChangePasswordRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, str]:
    return await auth_service.change_user_password(db, current_user, payload)


@router.delete("/account", response_model=MessageResponse)
async def delete_account(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, str]:
    return await auth_service.delete_user_account(db, current_user)


@router.get("/export")
async def export_data(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await auth_service.export_user_data(db, current_user)
