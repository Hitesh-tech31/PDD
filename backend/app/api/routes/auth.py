from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_current_user, get_db
from app.core.rate_limit import auth_rate_limit
from app.models.user import serialize_user_private
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    LogoutRequest,
    MessageResponse,
    RefreshTokenRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
)
from app.schemas.user import UserPrivateResponse
from app.services import auth_service
from app.utils.mongo import str_id

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(auth_rate_limit("register"))],
)
async def register(payload: RegisterRequest, db: Any = Depends(get_db)) -> Dict[str, Any]:
    return await auth_service.register_user(db, payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(auth_rate_limit("login"))],
)
async def login(payload: LoginRequest, db: Any = Depends(get_db)) -> Dict[str, Any]:
    return await auth_service.login_user(db, payload)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    dependencies=[Depends(auth_rate_limit("refresh"))],
)
async def refresh(payload: RefreshTokenRequest, db: Any = Depends(get_db)) -> Dict[str, Any]:
    return await auth_service.refresh_access_token(db, payload.refresh_token)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    payload: LogoutRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, str]:
    return await auth_service.logout_user(db, str_id(current_user["_id"]), payload.refresh_token)


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    dependencies=[Depends(auth_rate_limit("forgot"))],
)
async def forgot_password(payload: ForgotPasswordRequest, db: Any = Depends(get_db)) -> Dict[str, Any]:
    return await auth_service.request_password_reset(db, payload)


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    dependencies=[Depends(auth_rate_limit("reset"))],
)
async def reset_password(payload: ResetPasswordRequest, db: Any = Depends(get_db)) -> Dict[str, str]:
    return await auth_service.reset_password(db, payload)


@router.get("/me", response_model=UserPrivateResponse)
async def me(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    return serialize_user_private(current_user)
