from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserPreferences(BaseModel):
    email_notifications: bool = True
    in_app_notifications: bool = True
    request_alerts: bool = True
    return_reminders: bool = True
    privacy_radius_meters: int = Field(default=250, ge=100, le=1000)
    show_phone_after_approval: bool = False


class UserPrivateResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    phone: Optional[str] = None
    bio: Optional[str] = None
    default_area: Optional[str] = None
    profile_image: Optional[str] = None
    is_lender: bool = False
    venue_type: str = "individual"
    trust_score: float = 0.0
    total_reviews: int = 0
    preferences: UserPreferences
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class UserPublicResponse(BaseModel):
    id: str
    name: str
    profile_image: Optional[str] = None
    venue_type: str = "individual"
    is_lender: bool = False
    trust_score: float = 0.0
    total_reviews: int = 0
    phone: Optional[str] = None


class UserUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    phone: Optional[str] = Field(default=None, max_length=24)
    bio: Optional[str] = Field(default=None, max_length=400)
    default_area: Optional[str] = Field(default=None, max_length=120)
    profile_image: Optional[str] = Field(default=None, max_length=500)
    venue_type: Optional[Literal["individual", "cafe", "library", "shop", "campus"]] = None
    is_lender: Optional[bool] = None
    preferences: Optional[UserPreferences] = None

    @field_validator("profile_image")
    @classmethod
    def validate_image_url(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        if not (v.startswith("https://") or v.startswith("http://")):
            raise ValueError("Image URL must start with http:// or https://")
        return v


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        if not any(ch.isdigit() for ch in v) or not any(ch.isalpha() for ch in v):
            raise ValueError("Password must include both letters and numbers.")
        return v
