from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.schemas.charger import ConnectorType


class BorrowRequestCreate(BaseModel):
    charger_id: str = Field(..., min_length=12, max_length=64)
    requested_duration_minutes: int = Field(..., ge=15, le=720)
    needed_connector: ConnectorType
    message: Optional[str] = Field(default=None, max_length=300)


class VerifyPinRequest(BaseModel):
    pin: str = Field(..., min_length=4, max_length=4)

    @field_validator("pin")
    @classmethod
    def validate_digits(cls, v: str) -> str:
        s = v.strip()
        if not (len(s) == 4 and s.isdigit()):
            raise ValueError("PIN must be exactly 4 digits.")
        return s


class BorrowRequestChargerSummary(BaseModel):
    id: str
    title: str
    device_type: str
    connector_types: List[str]
    wattage: int
    capacity_mah: Optional[int] = None
    sharing_type: str
    price_amount: float
    area_label: str
    status: str
    image_url: Optional[str] = None
    meeting_instructions: Optional[str] = None
    exact_location: Optional[dict] = None


class BorrowRequestPartySummary(BaseModel):
    id: str
    name: str
    venue_type: str
    trust_score: float
    total_reviews: int
    profile_image: Optional[str] = None
    phone: Optional[str] = None


class BorrowRequestResponse(BaseModel):
    id: str
    charger_id: str
    borrower_id: str
    lender_id: str
    viewer_role: str
    status: str
    requested_duration_minutes: int
    needed_connector: str
    message: Optional[str] = None
    pickup_pin: Optional[str] = None
    return_pin: Optional[str] = None
    has_pickup_pin: bool = False
    has_return_pin: bool = False
    charger: Optional[BorrowRequestChargerSummary] = None
    borrower: Optional[BorrowRequestPartySummary] = None
    lender: Optional[BorrowRequestPartySummary] = None
    reviewed_by_me: bool = False
    approved_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    declined_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
