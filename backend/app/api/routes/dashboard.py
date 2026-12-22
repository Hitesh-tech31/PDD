from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_current_user, get_db
from app.services import analytics_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
async def dashboard_summary(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await analytics_service.get_dashboard_summary(db, current_user)


@router.get("/active-session")
async def dashboard_active_session(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Optional[Dict[str, Any]]]:
    session = await analytics_service.get_active_session(db, current_user)
    return {"session": session}


@router.get("/recent-activity")
async def dashboard_recent_activity(
    limit: int = Query(default=8, ge=1, le=25),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> List[Dict[str, Any]]:
    return await analytics_service.get_recent_activity(db, current_user, limit=limit)


@router.get("/insights")
async def dashboard_insights(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> List[Dict[str, str]]:
    return await analytics_service.get_personalized_insights(db, current_user)
