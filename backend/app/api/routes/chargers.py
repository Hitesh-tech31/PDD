from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Query, UploadFile, status

from app.api.dependencies import get_current_user, get_db, get_optional_current_user
from app.schemas.auth import MessageResponse
from app.schemas.charger import (
    ChargerCreateRequest,
    ChargerResponse,
    ChargerStatusUpdateRequest,
    ChargerUpdateRequest,
)
from app.services import charger_service
from app.services.media_service import upload_image_to_cloudinary

router = APIRouter(prefix="/chargers", tags=["Chargers"])


@router.post("/", response_model=ChargerResponse, status_code=status.HTTP_201_CREATED)
async def create_charger(
    payload: ChargerCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await charger_service.create_charger(db, current_user, payload)


@router.post("/upload-image")
async def upload_charger_image(
    file: UploadFile = File(...),
    _: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, str]:
    return await upload_image_to_cloudinary(file, folder="rechargeme/chargers")


@router.get("/nearby", response_model=List[ChargerResponse])
async def get_nearby_chargers(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lng: float = Query(..., ge=-180.0, le=180.0),
    radius_km: float = Query(default=5.0, gt=0.1, le=100.0),
    all_locations: bool = Query(default=False),
    connector_type: Optional[str] = Query(default=None),
    device_type: Optional[str] = Query(default=None),
    sharing_type: Optional[str] = Query(default=None),
    min_wattage: Optional[int] = Query(default=None, ge=0, le=300),
    max_wattage: Optional[int] = Query(default=None, ge=5, le=300),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    min_rating: Optional[float] = Query(default=None, ge=0.0, le=5.0),
    q: Optional[str] = Query(default=None, max_length=100),
    limit: int = Query(default=50, ge=1, le=100),
    viewer: Optional[Dict[str, Any]] = Depends(get_optional_current_user),
    db: Any = Depends(get_db),
) -> List[Dict[str, Any]]:
    return await charger_service.list_nearby_chargers(
        db,
        lat=lat,
        lng=lng,
        radius_km=radius_km,
        all_locations=all_locations,
        connector_type=connector_type,
        device_type=device_type,
        sharing_type=sharing_type,
        min_wattage=min_wattage,
        max_wattage=max_wattage,
        status_filter=status_filter,
        min_rating=min_rating,
        q=q,
        limit=limit,
        viewer=viewer,
    )


@router.get("/mine", response_model=List[ChargerResponse])
async def get_my_chargers(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> List[Dict[str, Any]]:
    return await charger_service.list_my_chargers(db, current_user)


@router.get("/{charger_id}", response_model=ChargerResponse)
async def get_charger(
    charger_id: str,
    viewer: Optional[Dict[str, Any]] = Depends(get_optional_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await charger_service.get_charger_by_id(db, charger_id, viewer=viewer)


@router.put("/{charger_id}", response_model=ChargerResponse)
async def update_charger(
    charger_id: str,
    payload: ChargerUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await charger_service.update_charger(db, charger_id, current_user, payload)


@router.patch("/{charger_id}/status", response_model=ChargerResponse)
async def patch_charger_status(
    charger_id: str,
    payload: ChargerStatusUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await charger_service.update_charger_status(db, charger_id, current_user, payload.status)


@router.delete("/{charger_id}", response_model=MessageResponse)
async def delete_charger(
    charger_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, str]:
    return await charger_service.delete_charger(db, charger_id, current_user)
