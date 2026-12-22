from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_current_user, get_db
from app.schemas.review import ReviewCreateRequest, ReviewResponse
from app.services import review_service

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(
    payload: ReviewCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await review_service.create_review(db, current_user, payload)


@router.get("/user/{user_id}")
async def get_user_reviews(user_id: str, db: Any = Depends(get_db)) -> Dict[str, Any]:
    return await review_service.get_reviews_for_user(db, user_id)


@router.get("/request/{request_id}", response_model=List[ReviewResponse])
async def get_request_reviews(
    request_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> List[Dict[str, Any]]:
    return await review_service.get_reviews_for_request(db, request_id, current_user)
