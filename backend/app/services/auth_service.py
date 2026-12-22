from __future__ import annotations

from datetime import timedelta
from typing import Any, Dict, Optional

from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.core.config import settings
from app.core.security import (
    create_access_token,
    generate_opaque_token,
    hash_opaque_token,
    hash_password,
    password_needs_rehash,
    verify_password,
)
from app.models.user import build_user_doc, serialize_user_private
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from app.schemas.user import ChangePasswordRequest, UserUpdateRequest
from app.services.email_service import send_password_reset_email
from app.utils.mongo import ensure_utc, parse_object_id, str_id, utc_now


async def _issue_token_pair(db: Any, user_doc: Dict[str, Any]) -> Dict[str, Any]:
    user_id = str_id(user_doc["_id"])
    access_token = create_access_token(user_id=user_id, email=user_doc["email"])

    raw_refresh = generate_opaque_token(48)
    now = utc_now()
    expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    await db.refresh_tokens.insert_one(
        {
            "user_id": user_doc["_id"],
            "token_hash": hash_opaque_token(raw_refresh, "refresh"),
            "expires_at": expires_at,
            "revoked_at": None,
            "created_at": now,
        }
    )

    return {
        "access_token": access_token,
        "refresh_token": raw_refresh,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": serialize_user_private(user_doc),
    }


async def register_user(db: Any, payload: RegisterRequest) -> Dict[str, Any]:
    normalized_email = payload.email.strip().lower()
    existing = await db.users.find_one({"email": normalized_email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user_doc = build_user_doc(
        name=payload.name,
        email=normalized_email,
        hashed_password=hash_password(payload.password),
        phone=payload.phone,
        default_area=payload.default_area,
        venue_type=payload.venue_type,
    )
    try:
        res = await db.users.insert_one(user_doc)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )
    user_doc["_id"] = res.inserted_id
    return await _issue_token_pair(db, user_doc)


async def login_user(db: Any, payload: LoginRequest) -> Dict[str, Any]:
    normalized_email = payload.email.strip().lower()
    user_doc = await db.users.find_one({"email": normalized_email})
    if not user_doc or not verify_password(payload.password, user_doc.get("hashed_password", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if password_needs_rehash(user_doc["hashed_password"]):
        await db.users.update_one(
            {"_id": user_doc["_id"]},
            {"$set": {"hashed_password": hash_password(payload.password), "updated_at": utc_now()}},
        )

    return await _issue_token_pair(db, user_doc)


async def refresh_access_token(db: Any, raw_refresh_token: str) -> Dict[str, Any]:
    token_hash = hash_opaque_token(raw_refresh_token, "refresh")
    token_doc = await db.refresh_tokens.find_one({"token_hash": token_hash})
    if not token_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )

    now = utc_now()
    # Reuse detection: if a revoked token is presented, revoke all sessions for that user.
    if token_doc.get("revoked_at") is not None:
        await db.refresh_tokens.update_many(
            {"user_id": token_doc["user_id"], "revoked_at": None},
            {"$set": {"revoked_at": now}},
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked. Please sign in again.",
        )

    expires_at = ensure_utc(token_doc.get("expires_at"))
    if expires_at is None or expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired. Please sign in again.",
        )

    user_doc = await db.users.find_one({"_id": token_doc["user_id"]})
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account no longer exists.",
        )

    # Rotate old refresh token
    await db.refresh_tokens.update_one(
        {"_id": token_doc["_id"]},
        {"$set": {"revoked_at": now}},
    )
    return await _issue_token_pair(db, user_doc)


async def logout_user(db: Any, user_id: str, raw_refresh_token: Optional[str]) -> Dict[str, str]:
    now = utc_now()
    uid = parse_object_id(user_id, "user_id")
    if raw_refresh_token:
        token_hash = hash_opaque_token(raw_refresh_token, "refresh")
        await db.refresh_tokens.update_one(
            {"token_hash": token_hash, "user_id": uid, "revoked_at": None},
            {"$set": {"revoked_at": now}},
        )
    else:
        await db.refresh_tokens.update_many(
            {"user_id": uid, "revoked_at": None},
            {"$set": {"revoked_at": now}},
        )
    return {"message": "Logged out successfully."}


async def request_password_reset(db: Any, payload: ForgotPasswordRequest) -> Dict[str, Optional[str]]:
    normalized_email = payload.email.strip().lower()
    user_doc = await db.users.find_one({"email": normalized_email})
    generic_msg = "If an account exists for that email, a password reset link has been sent."

    if not user_doc:
        return {"message": generic_msg}

    raw_token = generate_opaque_token(32)
    now = utc_now()
    expires_at = now + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES)
    await db.password_reset_tokens.insert_one(
        {
            "user_id": user_doc["_id"],
            "token_hash": hash_opaque_token(raw_token, "reset"),
            "expires_at": expires_at,
            "used_at": None,
            "created_at": now,
        }
    )

    reset_url = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?token={raw_token}"
    await send_password_reset_email(normalized_email, reset_url)

    resp: Dict[str, Optional[str]] = {"message": generic_msg}
    # In local development without Resend configured, return token to keep E2E flows testable.
    if not settings.is_production and not settings.resend_configured:
        resp["dev_reset_token"] = raw_token
    return resp


async def reset_password(db: Any, payload: ResetPasswordRequest) -> Dict[str, str]:
    token_hash = hash_opaque_token(payload.token, "reset")
    token_doc = await db.password_reset_tokens.find_one({"token_hash": token_hash})
    now = utc_now()
    expires_at = ensure_utc(token_doc.get("expires_at")) if token_doc else None

    if not token_doc or token_doc.get("used_at") is not None or not expires_at or expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )

    await db.users.update_one(
        {"_id": token_doc["user_id"]},
        {"$set": {"hashed_password": hash_password(payload.new_password), "updated_at": now}},
    )
    await db.password_reset_tokens.update_one(
        {"_id": token_doc["_id"]},
        {"$set": {"used_at": now}},
    )
    # Revoke all existing refresh tokens on password reset
    await db.refresh_tokens.update_many(
        {"user_id": token_doc["user_id"], "revoked_at": None},
        {"$set": {"revoked_at": now}},
    )
    return {"message": "Password reset successfully. Please sign in with your new password."}


async def update_user_profile(db: Any, user_doc: Dict[str, Any], payload: UserUpdateRequest) -> Dict[str, Any]:
    updates: Dict[str, Any] = {}
    data = payload.model_dump(exclude_unset=True)
    for field in ("name", "phone", "bio", "default_area", "profile_image", "venue_type", "is_lender"):
        if field in data:
            val = data[field]
            updates[field] = val.strip() if isinstance(val, str) else val
    if "preferences" in data and data["preferences"] is not None:
        current_prefs = user_doc.get("preferences") or {}
        updates["preferences"] = {**current_prefs, **data["preferences"]}

    if not updates:
        return serialize_user_private(user_doc)

    updates["updated_at"] = utc_now()
    updated = await db.users.find_one_and_update(
        {"_id": user_doc["_id"]},
        {"$set": updates},
        return_document=True,
    )
    return serialize_user_private(updated or user_doc)


async def change_user_password(db: Any, user_doc: Dict[str, Any], payload: ChangePasswordRequest) -> Dict[str, str]:
    if not verify_password(payload.current_password, user_doc.get("hashed_password", "")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    now = utc_now()
    await db.users.update_one(
        {"_id": user_doc["_id"]},
        {"$set": {"hashed_password": hash_password(payload.new_password), "updated_at": now}},
    )
    await db.refresh_tokens.update_many(
        {"user_id": user_doc["_id"], "revoked_at": None},
        {"$set": {"revoked_at": now}},
    )
    return {"message": "Password updated successfully. Please sign in again on other devices."}


async def delete_user_account(db: Any, user_doc: Dict[str, Any]) -> Dict[str, str]:
    uid = user_doc["_id"]
    active_session = await db.borrow_requests.find_one(
        {
            "$or": [{"borrower_id": uid}, {"lender_id": uid}],
            "status": {"$in": ["approved", "active"]},
        }
    )
    if active_session:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Complete or cancel any approved or active sharing sessions before deleting your account.",
        )

    # Clean up owned chargers, tokens, pending requests, and user record
    await db.chargers.delete_many({"owner_id": uid})
    await db.refresh_tokens.delete_many({"user_id": uid})
    await db.password_reset_tokens.delete_many({"user_id": uid})
    await db.borrow_requests.update_many(
        {"$or": [{"borrower_id": uid}, {"lender_id": uid}], "status": "pending"},
        {"$set": {"status": "cancelled", "cancelled_at": utc_now(), "updated_at": utc_now()}},
    )
    await db.users.delete_one({"_id": uid})
    return {"message": "Account deleted successfully."}


async def export_user_data(db: Any, user_doc: Dict[str, Any]) -> Dict[str, Any]:
    uid = user_doc["_id"]
    chargers = await db.chargers.find({"owner_id": uid}).to_list(length=500)
    requests = await db.borrow_requests.find(
        {"$or": [{"borrower_id": uid}, {"lender_id": uid}]}
    ).to_list(length=1000)
    reviews_given = await db.reviews.find({"reviewer_id": uid}).to_list(length=1000)
    reviews_received = await db.reviews.find({"reviewee_id": uid}).to_list(length=1000)

    def _clean(doc: Dict[str, Any]) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for k, v in doc.items():
            if k in ("hashed_password", "pickup_pin_hash", "pickup_pin_enc", "return_pin_hash", "return_pin_enc"):
                continue
            if hasattr(v, "isoformat"):
                out[k] = v.isoformat()
            elif k == "_id" or k.endswith("_id"):
                out[k] = str(v)
            else:
                out[k] = v
        return out

    return {
        "exported_at": utc_now().isoformat(),
        "profile": _clean(user_doc),
        "chargers": [_clean(c) for c in chargers],
        "borrow_requests": [_clean(r) for r in requests],
        "reviews_given": [_clean(rv) for rv in reviews_given],
        "reviews_received": [_clean(rv) for rv in reviews_received],
    }
