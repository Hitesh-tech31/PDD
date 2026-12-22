from __future__ import annotations

from typing import Any, Dict, List, Optional

from bson import ObjectId
from fastapi import HTTPException, status

from app.core.security import encrypt_pin, generate_handover_pin, hash_pin, verify_pin
from app.models.borrow_request import build_borrow_request_doc, serialize_borrow_request
from app.schemas.borrow_request import BorrowRequestCreate
from app.services.email_service import send_request_notification_email
from app.utils.constants import MAX_PIN_ATTEMPTS
from app.utils.mongo import parse_object_id, str_id, utc_now


async def _hydrate_requests(db: Any, docs: List[Dict[str, Any]], viewer_id: str) -> List[Dict[str, Any]]:
    if not docs:
        return []

    charger_ids = list({d["charger_id"] for d in docs})
    user_ids = list({d["borrower_id"] for d in docs} | {d["lender_id"] for d in docs})
    req_ids = [d["_id"] for d in docs]

    chargers = await db.chargers.find({"_id": {"$in": charger_ids}}).to_list(length=len(charger_ids))
    users = await db.users.find({"_id": {"$in": user_ids}}).to_list(length=len(user_ids))
    viewer_oid = ObjectId(viewer_id)
    my_reviews = await db.reviews.find(
        {"request_id": {"$in": req_ids}, "reviewer_id": viewer_oid}
    ).to_list(length=len(req_ids))

    chargers_map = {str_id(c["_id"]): c for c in chargers}
    users_map = {str_id(u["_id"]): u for u in users}
    reviewed_set = {str_id(r["request_id"]) for r in my_reviews}

    return [
        serialize_borrow_request(
            doc,
            viewer_id=viewer_id,
            charger=chargers_map.get(str_id(doc["charger_id"])),
            borrower=users_map.get(str_id(doc["borrower_id"])),
            lender=users_map.get(str_id(doc["lender_id"])),
            reviewed_by_viewer=str_id(doc["_id"]) in reviewed_set,
        )
        for doc in docs
    ]


async def create_borrow_request(
    db: Any,
    borrower: Dict[str, Any],
    payload: BorrowRequestCreate,
) -> Dict[str, Any]:
    cid = parse_object_id(payload.charger_id, "charger_id")
    charger = await db.chargers.find_one({"_id": cid})
    if not charger:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Charger listing not found.")

    if charger["owner_id"] == borrower["_id"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot request your own charger.",
        )

    if charger.get("status") != "available":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This charger is not currently available for borrowing.",
        )

    if payload.needed_connector not in charger.get("connector_types", []):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The requested connector type is not supported by this charger.",
        )

    duplicate = await db.borrow_requests.find_one(
        {
            "charger_id": cid,
            "borrower_id": borrower["_id"],
            "status": {"$in": ["pending", "approved", "active"]},
        }
    )
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an open request for this charger.",
        )

    doc = build_borrow_request_doc(
        charger_id=cid,
        borrower_id=borrower["_id"],
        lender_id=charger["owner_id"],
        requested_duration_minutes=payload.requested_duration_minutes,
        needed_connector=payload.needed_connector,
        message=payload.message,
    )
    res = await db.borrow_requests.insert_one(doc)
    doc["_id"] = res.inserted_id

    lender = await db.users.find_one({"_id": charger["owner_id"]})
    if lender and (lender.get("preferences") or {}).get("email_notifications", True):
        await send_request_notification_email(
            lender["email"],
            "New RechargeMe Borrow Request",
            f"{borrower['name']} requested your {charger['title']} for {payload.requested_duration_minutes} minutes.",
        )

    items = await _hydrate_requests(db, [doc], str_id(borrower["_id"]))
    return items[0]


async def list_incoming_requests(
    db: Any,
    lender: Dict[str, Any],
    status_filter: Optional[str] = None,
) -> List[Dict[str, Any]]:
    query: Dict[str, Any] = {"lender_id": lender["_id"]}
    if status_filter and status_filter != "all":
        query["status"] = status_filter
    docs = await db.borrow_requests.find(query).sort("created_at", -1).to_list(length=200)
    return await _hydrate_requests(db, docs, str_id(lender["_id"]))


async def list_outgoing_requests(
    db: Any,
    borrower: Dict[str, Any],
    status_filter: Optional[str] = None,
) -> List[Dict[str, Any]]:
    query: Dict[str, Any] = {"borrower_id": borrower["_id"]}
    if status_filter and status_filter != "all":
        query["status"] = status_filter
    docs = await db.borrow_requests.find(query).sort("created_at", -1).to_list(length=200)
    return await _hydrate_requests(db, docs, str_id(borrower["_id"]))


async def get_request_detail(db: Any, request_id: str, viewer: Dict[str, Any]) -> Dict[str, Any]:
    rid = parse_object_id(request_id, "request_id")
    doc = await db.borrow_requests.find_one({"_id": rid})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if viewer["_id"] not in (doc["borrower_id"], doc["lender_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view this borrow request.",
        )
    items = await _hydrate_requests(db, [doc], str_id(viewer["_id"]))
    return items[0]


async def approve_request(db: Any, request_id: str, lender: Dict[str, Any]) -> Dict[str, Any]:
    rid = parse_object_id(request_id, "request_id")
    doc = await db.borrow_requests.find_one({"_id": rid})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if doc["lender_id"] != lender["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the lender can approve this request.")
    if doc["status"] != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot approve a request in '{doc['status']}' state.",
        )

    charger = await db.chargers.find_one({"_id": doc["charger_id"]})
    if not charger or charger.get("status") != "available":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This charger is currently unavailable or in use.",
        )

    # Double-booking prevention: ensure no other approved/active request exists on this charger
    conflicting = await db.borrow_requests.find_one(
        {
            "charger_id": doc["charger_id"],
            "_id": {"$ne": rid},
            "status": {"$in": ["approved", "active"]},
        }
    )
    if conflicting:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Another session is already approved or active for this charger.",
        )

    pickup_pin = generate_handover_pin()
    ctx = f"pickup:{str_id(rid)}"
    now = utc_now()
    updated = await db.borrow_requests.find_one_and_update(
        {"_id": rid, "status": "pending"},
        {
            "$set": {
                "status": "approved",
                "pickup_pin_hash": hash_pin(pickup_pin, ctx),
                "pickup_pin_enc": encrypt_pin(pickup_pin, ctx),
                "pickup_attempts": 0,
                "approved_at": now,
                "updated_at": now,
            }
        },
        return_document=True,
    )
    if not updated:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request state changed concurrently.")

    borrower = await db.users.find_one({"_id": doc["borrower_id"]})
    if borrower and (borrower.get("preferences") or {}).get("email_notifications", True):
        await send_request_notification_email(
            borrower["email"],
            "Borrow Request Approved!",
            f"{lender['name']} approved your request for {charger['title']}. Open RechargeMe to view your pickup PIN and meeting instructions.",
        )

    items = await _hydrate_requests(db, [updated], str_id(lender["_id"]))
    return items[0]


async def decline_request(db: Any, request_id: str, lender: Dict[str, Any]) -> Dict[str, Any]:
    rid = parse_object_id(request_id, "request_id")
    doc = await db.borrow_requests.find_one({"_id": rid})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if doc["lender_id"] != lender["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the lender can decline this request.")
    if doc["status"] not in ("pending", "approved"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot decline a request in '{doc['status']}' state.",
        )

    now = utc_now()
    updated = await db.borrow_requests.find_one_and_update(
        {"_id": rid, "status": {"$in": ["pending", "approved"]}},
        {
            "$set": {
                "status": "declined",
                "pickup_pin_hash": None,
                "pickup_pin_enc": None,
                "declined_at": now,
                "updated_at": now,
            }
        },
        return_document=True,
    )
    if not updated:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request could not be declined.")
    items = await _hydrate_requests(db, [updated], str_id(lender["_id"]))
    return items[0]


async def cancel_request(db: Any, request_id: str, borrower: Dict[str, Any]) -> Dict[str, Any]:
    rid = parse_object_id(request_id, "request_id")
    doc = await db.borrow_requests.find_one({"_id": rid})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if doc["borrower_id"] != borrower["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the borrower can cancel this request.")
    if doc["status"] not in ("pending", "approved"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot cancel a request in '{doc['status']}' state.",
        )

    now = utc_now()
    updated = await db.borrow_requests.find_one_and_update(
        {"_id": rid, "status": {"$in": ["pending", "approved"]}},
        {
            "$set": {
                "status": "cancelled",
                "pickup_pin_hash": None,
                "pickup_pin_enc": None,
                "cancelled_at": now,
                "updated_at": now,
            }
        },
        return_document=True,
    )
    if not updated:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request could not be cancelled.")
    items = await _hydrate_requests(db, [updated], str_id(borrower["_id"]))
    return items[0]


async def verify_pickup_pin(db: Any, request_id: str, lender: Dict[str, Any], pin: str) -> Dict[str, Any]:
    rid = parse_object_id(request_id, "request_id")
    doc = await db.borrow_requests.find_one({"_id": rid})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if doc["lender_id"] != lender["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the lender can confirm pickup handover.")
    if doc["status"] != "approved":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Pickup verification requires an 'approved' request (current: '{doc['status']}').",
        )

    attempts = int(doc.get("pickup_attempts", 0))
    if attempts >= MAX_PIN_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many incorrect PIN attempts. Cancel and recreate the request.",
        )

    pickup_ctx = f"pickup:{str_id(rid)}"
    if not verify_pin(pin, doc.get("pickup_pin_hash", ""), pickup_ctx):
        await db.borrow_requests.update_one(
            {"_id": rid},
            {"$inc": {"pickup_attempts": 1}, "$set": {"updated_at": utc_now()}},
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect pickup PIN.")

    now = utc_now()
    # Atomic lock on charger prevents overlapping active sessions
    locked_charger = await db.chargers.find_one_and_update(
        {"_id": doc["charger_id"], "status": "available"},
        {"$set": {"status": "in_use", "updated_at": now}},
        return_document=True,
    )
    if not locked_charger:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This charger is already in use or offline.",
        )

    return_pin = generate_handover_pin()
    return_ctx = f"return:{str_id(rid)}"
    updated = await db.borrow_requests.find_one_and_update(
        {"_id": rid, "status": "approved"},
        {
            "$set": {
                "status": "active",
                "pickup_pin_hash": None,
                "pickup_pin_enc": None,
                "return_pin_hash": hash_pin(return_pin, return_ctx),
                "return_pin_enc": encrypt_pin(return_pin, return_ctx),
                "return_attempts": 0,
                "started_at": now,
                "updated_at": now,
            }
        },
        return_document=True,
    )
    if not updated:
        # Roll back charger lock if request transitioned concurrently
        await db.chargers.update_one(
            {"_id": doc["charger_id"]},
            {"$set": {"status": "available", "updated_at": now}},
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Request state changed concurrently.")

    items = await _hydrate_requests(db, [updated], str_id(lender["_id"]))
    return items[0]


async def verify_return_pin(db: Any, request_id: str, lender: Dict[str, Any], pin: str) -> Dict[str, Any]:
    rid = parse_object_id(request_id, "request_id")
    doc = await db.borrow_requests.find_one({"_id": rid})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if doc["lender_id"] != lender["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the lender can confirm return handover.")
    if doc["status"] != "active":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Return verification requires an 'active' session (current: '{doc['status']}').",
        )

    attempts = int(doc.get("return_attempts", 0))
    if attempts >= MAX_PIN_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many incorrect return PIN attempts.",
        )

    return_ctx = f"return:{str_id(rid)}"
    if not verify_pin(pin, doc.get("return_pin_hash", ""), return_ctx):
        await db.borrow_requests.update_one(
            {"_id": rid},
            {"$inc": {"return_attempts": 1}, "$set": {"updated_at": utc_now()}},
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect return PIN.")

    now = utc_now()
    updated = await db.borrow_requests.find_one_and_update(
        {"_id": rid, "status": "active"},
        {
            "$set": {
                "status": "completed",
                "return_pin_hash": None,
                "return_pin_enc": None,
                "completed_at": now,
                "updated_at": now,
            }
        },
        return_document=True,
    )
    if not updated:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Session state changed concurrently.")

    # Automatically mark charger Available again
    await db.chargers.update_one(
        {"_id": doc["charger_id"]},
        {"$set": {"status": "available", "updated_at": now}},
    )

    items = await _hydrate_requests(db, [updated], str_id(lender["_id"]))
    return items[0]
