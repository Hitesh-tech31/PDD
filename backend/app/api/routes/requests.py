from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import get_current_user, get_db
from app.core.rate_limit import request_rate_limit
from app.schemas.borrow_request import BorrowRequestCreate, BorrowRequestResponse, VerifyPinRequest
from app.services import request_service

router = APIRouter(prefix="/requests", tags=["Borrow Requests"])


@router.post(
    "/",
    response_model=BorrowRequestResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(request_rate_limit("create_request"))],
)
async def create_request(
    payload: BorrowRequestCreate,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await request_service.create_borrow_request(db, current_user, payload)


@router.get("/incoming", response_model=List[BorrowRequestResponse])
async def get_incoming_requests(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> List[Dict[str, Any]]:
    return await request_service.list_incoming_requests(db, current_user, status_filter)


@router.get("/outgoing", response_model=List[BorrowRequestResponse])
async def get_outgoing_requests(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> List[Dict[str, Any]]:
    return await request_service.list_outgoing_requests(db, current_user, status_filter)


@router.get("/{request_id}", response_model=BorrowRequestResponse)
async def get_request(
    request_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await request_service.get_request_detail(db, request_id, current_user)


@router.patch("/{request_id}/approve", response_model=BorrowRequestResponse)
async def approve_request(
    request_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await request_service.approve_request(db, request_id, current_user)


@router.patch("/{request_id}/decline", response_model=BorrowRequestResponse)
async def decline_request(
    request_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await request_service.decline_request(db, request_id, current_user)


@router.patch("/{request_id}/cancel", response_model=BorrowRequestResponse)
async def cancel_request(
    request_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await request_service.cancel_request(db, request_id, current_user)


@router.post("/{request_id}/verify-pickup", response_model=BorrowRequestResponse)
async def verify_pickup(
    request_id: str,
    payload: VerifyPinRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await request_service.verify_pickup_pin(db, request_id, current_user, payload.pin)


@router.post("/{request_id}/verify-return", response_model=BorrowRequestResponse)
async def verify_return(
    request_id: str,
    payload: VerifyPinRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Any = Depends(get_db),
) -> Dict[str, Any]:
    return await request_service.verify_return_pin(db, request_id, current_user, payload.pin)
