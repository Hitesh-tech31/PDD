from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.api.dependencies import get_optional_current_user
from app.core.database import db_manager
from app.core.rate_limit import get_client_ip
from app.services import charger_service, geo_service

router = APIRouter(prefix="/geo", tags=["Geo Proxy"])


@router.get("/ip-locate")
async def ip_locate_me(request: Request) -> Dict[str, Any]:
    return await geo_service.ip_locate(get_client_ip(request))


@router.get("/search")
async def search_location(
    q: str = Query(..., min_length=2, max_length=200),
    limit: int = Query(default=5, ge=1, le=10),
) -> Dict[str, Any]:
    return await geo_service.search_address(q, limit=limit)


@router.get("/reverse")
async def reverse_location(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lng: float = Query(..., ge=-180.0, le=180.0),
) -> Dict[str, Any]:
    return await geo_service.reverse_geocode(lat, lng)


@router.get("/route")
async def walking_route(
    from_lat: float = Query(..., ge=-90.0, le=90.0),
    from_lng: float = Query(..., ge=-180.0, le=180.0),
    to_lat: Optional[float] = Query(default=None, ge=-90.0, le=90.0),
    to_lng: Optional[float] = Query(default=None, ge=-180.0, le=180.0),
    charger_id: Optional[str] = Query(default=None),
    viewer: Optional[Dict[str, Any]] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    dest_lat, dest_lng = to_lat, to_lng
    is_exact = False

    if charger_id:
        db = db_manager.active_db
        if db is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database unavailable.",
            )
        # Respects privacy: returns jittered coords unless caller owns or has approved/active request
        charger = await charger_service.get_charger_by_id(db, charger_id, viewer=viewer)
        dest_lat = charger["location"]["lat"]
        dest_lng = charger["location"]["lng"]
        is_exact = charger["location"]["is_exact"]
    elif dest_lat is None or dest_lng is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either charger_id or both to_lat and to_lng.",
        )

    route = await geo_service.get_walking_route(from_lat, from_lng, float(dest_lat), float(dest_lng))
    route["destination_is_exact"] = is_exact
    return route
