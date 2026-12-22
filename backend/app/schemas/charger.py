from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

DeviceType = Literal[
    "power_bank",
    "wall_adapter",
    "laptop_charger",
    "wireless_magsafe",
    "venue_station",
]
ConnectorType = Literal[
    "usb_c",
    "lightning",
    "micro_usb",
    "usb_a",
    "wireless_qi",
    "laptop_usb_c_pd",
]
SharingType = Literal["free", "deposit", "paid"]
ChargerStatus = Literal["available", "in_use", "offline"]


class ChargerCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    device_type: DeviceType
    connector_types: List[ConnectorType] = Field(..., min_length=1)
    capacity_mah: Optional[int] = Field(default=None, ge=500, le=200000)
    wattage: int = Field(..., ge=5, le=300)
    cable_included: bool = True
    sharing_type: SharingType = "free"
    price_amount: float = Field(default=0.0, ge=0.0, le=500.0)
    available_hours: str = Field(default="09:00 - 21:00", min_length=2, max_length=80)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    area_label: str = Field(..., min_length=2, max_length=120)
    meeting_instructions: str = Field(..., min_length=4, max_length=400)
    image_url: Optional[str] = Field(default=None, max_length=500)
    notes: str = Field(default="", max_length=500)

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v.strip() == "":
            return None
        v = v.strip()
        if not (v.startswith("https://") or v.startswith("http://")):
            raise ValueError("Image URL must start with http:// or https://")
        return v

    @model_validator(mode="after")
    def validate_price(self) -> "ChargerCreateRequest":
        if self.sharing_type == "free":
            self.price_amount = 0.0
        elif self.price_amount <= 0:
            raise ValueError("Amount must be greater than 0 for deposit or paid listings.")
        return self


class ChargerUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=100)
    device_type: Optional[DeviceType] = None
    connector_types: Optional[List[ConnectorType]] = Field(default=None, min_length=1)
    capacity_mah: Optional[int] = Field(default=None, ge=500, le=200000)
    wattage: Optional[int] = Field(default=None, ge=5, le=300)
    cable_included: Optional[bool] = None
    sharing_type: Optional[SharingType] = None
    price_amount: Optional[float] = Field(default=None, ge=0.0, le=500.0)
    available_hours: Optional[str] = Field(default=None, min_length=2, max_length=80)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    area_label: Optional[str] = Field(default=None, min_length=2, max_length=120)
    meeting_instructions: Optional[str] = Field(default=None, min_length=4, max_length=400)
    image_url: Optional[str] = Field(default=None, max_length=500)
    notes: Optional[str] = Field(default=None, max_length=500)

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v.strip() == "":
            return None
        v = v.strip()
        if not (v.startswith("https://") or v.startswith("http://")):
            raise ValueError("Image URL must start with http:// or https://")
        return v


class ChargerStatusUpdateRequest(BaseModel):
    status: ChargerStatus


class ChargerLocationOut(BaseModel):
    lat: float
    lng: float
    is_exact: bool


class ChargerOwnerOut(BaseModel):
    id: str
    name: str
    venue_type: str
    trust_score: float
    total_reviews: int
    profile_image: Optional[str] = None
    phone: Optional[str] = None


class ChargerResponse(BaseModel):
    id: str
    owner_id: str
    owner: Optional[ChargerOwnerOut] = None
    title: str
    device_type: str
    connector_types: List[str]
    capacity_mah: Optional[int] = None
    wattage: int
    cable_included: bool
    sharing_type: str
    price_amount: float
    status: str
    available_hours: str
    location: ChargerLocationOut
    area_label: str
    meeting_instructions: Optional[str] = None
    image_url: Optional[str] = None
    notes: str = ""
    distance_km: Optional[float] = None
    walking_eta_minutes: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
