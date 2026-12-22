from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Literal, Optional

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_current_user, get_db
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview")
async def analytics_overview(
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    scope: Literal["personal", "community"] = Query(default="personal"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await analytics_service.get_analytics_overview(db, current_user, start_date, end_date, scope)


@router.get("/sessions")
async def analytics_sessions(
    granularity: Literal["daily", "weekly", "monthly"] = Query(default="weekly"),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    scope: Literal["personal", "community"] = Query(default="personal"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await analytics_service.get_sessions_trend(
        db, current_user, granularity, start_date, end_date, scope
    )


@router.get("/connectors")
async def analytics_connectors(
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    scope: Literal["personal", "community"] = Query(default="personal"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await analytics_service.get_connector_distribution(db, current_user, start_date, end_date, scope)


@router.get("/peak-hours")
async def analytics_peak_hours(
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    scope: Literal["personal", "community"] = Query(default="personal"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await analytics_service.get_peak_hours(db, current_user, start_date, end_date, scope)


@router.get("/impact")
async def analytics_impact(
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    scope: Literal["personal", "community"] = Query(default="personal"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await analytics_service.get_impact_metrics(db, current_user, start_date, end_date, scope)
