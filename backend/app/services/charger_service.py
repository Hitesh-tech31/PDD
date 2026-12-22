from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from bson import ObjectId
from fastapi import HTTPException, status

from app.models.charger import build_charger_doc, serialize_charger
from app.schemas.charger import ChargerCreateRequest, ChargerUpdateRequest
from app.utils.mongo import parse_object_id, str_id, utc_now


async def _load_users_map(db: Any, user_ids: List[ObjectId]) -> Dict[str, Dict[str, Any]]:
    unique_ids = list({uid for uid in user_ids if uid is not None})
    if not unique_ids:
        return {}
    docs = await db.users.find({"_id": {"$in": unique_ids}}).to_list(length=len(unique_ids))
    return {str_id(d["_id"]): d for d in docs}


async def _has_approved_request(db: Any, charger_id: ObjectId, viewer_id: ObjectId) -> bool:
    doc = await db.borrow_requests.find_one(
        {
            "charger_id": charger_id,
            "borrower_id": viewer_id,
            "status": {"$in": ["approved", "active"]},
        }
    )
    return doc is not None


async def create_charger(db: Any, owner: Dict[str, Any], payload: ChargerCreateRequest) -> Dict[str, Any]:
    doc = build_charger_doc(
        owner_id=owner["_id"],
        title=payload.title,
        device_type=payload.device_type,
        connector_types=list(payload.connector_types),
        capacity_mah=payload.capacity_mah,
        wattage=payload.wattage,
        cable_included=payload.cable_included,
        sharing_type=payload.sharing_type,
        price_amount=payload.price_amount,
        available_hours=payload.available_hours,
        latitude=payload.latitude,
        longitude=payload.longitude,
        area_label=payload.area_label,
        meeting_instructions=payload.meeting_instructions,
        image_url=payload.image_url,
        notes=payload.notes,
        status="available",
    )
    res = await db.chargers.insert_one(doc)
    doc["_id"] = res.inserted_id

    if not owner.get("is_lender"):
        await db.users.update_one(
            {"_id": owner["_id"]},
            {"$set": {"is_lender": True, "updated_at": utc_now()}},
        )

    return serialize_charger(doc, owner=owner, reveal_exact=True)


async def list_my_chargers(db: Any, owner: Dict[str, Any]) -> List[Dict[str, Any]]:
    docs = await db.chargers.find({"owner_id": owner["_id"]}).sort("created_at", -1).to_list(length=200)
    return [serialize_charger(d, owner=owner, reveal_exact=True) for d in docs]


async def get_charger_by_id(
    db: Any,
    charger_id: str,
    viewer: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    cid = parse_object_id(charger_id, "charger_id")
    doc = await db.chargers.find_one({"_id": cid})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Charger listing not found.")

    owner = await db.users.find_one({"_id": doc["owner_id"]})
    owner_prefs = (owner or {}).get("preferences") or {}
    privacy_radius = int(owner_prefs.get("privacy_radius_meters", 250))

    reveal_exact = False
    include_owner_phone = False
    if viewer is not None:
        if viewer["_id"] == doc["owner_id"]:
            reveal_exact = True
        elif await _has_approved_request(db, cid, viewer["_id"]):
            reveal_exact = True
            include_owner_phone = bool(owner_prefs.get("show_phone_after_approval", False))

    return serialize_charger(
        doc,
        owner=owner,
        reveal_exact=reveal_exact,
        privacy_radius_meters=privacy_radius,
        include_owner_phone=include_owner_phone,
    )


async def list_nearby_chargers(
    db: Any,
    *,
    lat: float,
    lng: float,
    radius_km: float = 5.0,
    connector_type: Optional[str] = None,
    device_type: Optional[str] = None,
    sharing_type: Optional[str] = None,
    min_wattage: Optional[int] = None,
    max_wattage: Optional[int] = None,
    status_filter: Optional[str] = None,
    min_rating: Optional[float] = None,
    q: Optional[str] = None,
    limit: int = 50,
    all_locations: bool = False,
    viewer: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    query: Dict[str, Any] = {}
    if status_filter and status_filter != "all":
        query["status"] = status_filter
    else:
        # Exclude offline chargers from public discovery unless explicitly requested
        query["status"] = {"$in": ["available", "in_use"]}

    if connector_type:
        query["connector_types"] = connector_type
    if device_type:
        query["device_type"] = device_type
    if sharing_type:
        query["sharing_type"] = sharing_type
    if min_wattage is not None or max_wattage is not None:
        watt_cond: Dict[str, Any] = {}
        if min_wattage is not None:
            watt_cond["$gte"] = int(min_wattage)
        if max_wattage is not None:
            watt_cond["$lte"] = int(max_wattage)
        query["wattage"] = watt_cond

    geo_near_spec: Dict[str, Any] = {
        "near": {"type": "Point", "coordinates": [float(lng), float(lat)]},
        "distanceField": "distance_meters",
        "spherical": True,
        "query": query,
    }
    if not all_locations:
        geo_near_spec["maxDistance"] = float(radius_km) * 1000.0

    pipeline: List[Dict[str, Any]] = [
        {"$geoNear": geo_near_spec},
        {"$limit": min(max(limit * 2, limit), 200)},
    ]

    cursor = await db.chargers.aggregate(pipeline)
    docs = await cursor.to_list(length=200)
    owners_map = await _load_users_map(db, [d["owner_id"] for d in docs])

    # Load any chargers for which the authenticated viewer already has an approved/active request
    approved_charger_ids: set[str] = set()
    if viewer is not None and docs:
        cids = [d["_id"] for d in docs]
        approved_reqs = await db.borrow_requests.find(
            {
                "charger_id": {"$in": cids},
                "borrower_id": viewer["_id"],
                "status": {"$in": ["approved", "active"]},
            }
        ).to_list(length=len(cids))
        approved_charger_ids = {str_id(r["charger_id"]) for r in approved_reqs}

    search_pat = re.compile(re.escape(q.strip()), re.IGNORECASE) if q and q.strip() else None

    results: List[Dict[str, Any]] = []
    for doc in docs:
        owner = owners_map.get(str_id(doc["owner_id"]))
        if min_rating is not None and min_rating > 0:
            score = float((owner or {}).get("trust_score", 0.0))
            if score < min_rating:
                continue

        if search_pat is not None:
            owner_name = (owner or {}).get("name", "")
            haystack = " ".join(
                [doc.get("title", ""), doc.get("area_label", ""), doc.get("notes", ""), owner_name]
            )
            if not search_pat.search(haystack):
                continue

        cid_str = str_id(doc["_id"])
        is_owner = viewer is not None and viewer["_id"] == doc["owner_id"]
        is_approved = cid_str in approved_charger_ids
        reveal_exact = is_owner or is_approved

        owner_prefs = (owner or {}).get("preferences") or {}
        privacy_radius = int(owner_prefs.get("privacy_radius_meters", 250))
        distance_km = float(doc.get("distance_meters", 0.0)) / 1000.0

        results.append(
            serialize_charger(
                doc,
                owner=owner,
                reveal_exact=reveal_exact,
                distance_km=distance_km,
                privacy_radius_meters=privacy_radius,
                include_owner_phone=is_approved and bool(owner_prefs.get("show_phone_after_approval", False)),
            )
        )
        if len(results) >= limit:
            break

    return results


async def update_charger(
    db: Any,
    charger_id: str,
    owner: Dict[str, Any],
    payload: ChargerUpdateRequest,
) -> Dict[str, Any]:
    cid = parse_object_id(charger_id, "charger_id")
    existing = await db.chargers.find_one({"_id": cid})
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Charger listing not found.")
    if existing["owner_id"] != owner["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own listings.")

    data = payload.model_dump(exclude_unset=True)
    updates: Dict[str, Any] = {}
    for field in (
        "title",
        "device_type",
        "connector_types",
        "capacity_mah",
        "wattage",
        "cable_included",
        "sharing_type",
        "price_amount",
        "available_hours",
        "area_label",
        "meeting_instructions",
        "image_url",
        "notes",
    ):
        if field in data:
            val = data[field]
            if field == "connector_types" and val is not None:
                val = list(dict.fromkeys(val))
            elif isinstance(val, str):
                val = val.strip()
            updates[field] = val

    # Handle location coordinate updates atomically
    if "latitude" in data or "longitude" in data:
        coords = existing["location"]["coordinates"]
        new_lng = float(data["longitude"]) if data.get("longitude") is not None else float(coords[0])
        new_lat = float(data["latitude"]) if data.get("latitude") is not None else float(coords[1])
        updates["location"] = {"type": "Point", "coordinates": [new_lng, new_lat]}

    new_sharing = updates.get("sharing_type", existing.get("sharing_type", "free"))
    new_price = updates.get("price_amount", existing.get("price_amount", 0.0))
    if new_sharing == "free":
        updates["price_amount"] = 0.0
    elif float(new_price or 0.0) <= 0:
        raise HTTPException(
            status_code=422,
            detail="Amount must be greater than 0 for deposit or paid listings.",
        )

    updates["updated_at"] = utc_now()
    updated = await db.chargers.find_one_and_update(
        {"_id": cid},
        {"$set": updates},
        return_document=True,
    )
    return serialize_charger(updated or existing, owner=owner, reveal_exact=True)


async def update_charger_status(
    db: Any,
    charger_id: str,
    owner: Dict[str, Any],
    new_status: str,
) -> Dict[str, Any]:
    cid = parse_object_id(charger_id, "charger_id")
    existing = await db.chargers.find_one({"_id": cid})
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Charger listing not found.")
    if existing["owner_id"] != owner["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own listings.")

    if new_status in ("available", "offline"):
        active_req = await db.borrow_requests.find_one({"charger_id": cid, "status": "active"})
        if active_req:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot change availability while an active borrowing session is in progress.",
            )

    updated = await db.chargers.find_one_and_update(
        {"_id": cid},
        {"$set": {"status": new_status, "updated_at": utc_now()}},
        return_document=True,
    )
    return serialize_charger(updated or existing, owner=owner, reveal_exact=True)


async def delete_charger(db: Any, charger_id: str, owner: Dict[str, Any]) -> Dict[str, str]:
    cid = parse_object_id(charger_id, "charger_id")
    existing = await db.chargers.find_one({"_id": cid})
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Charger listing not found.")
    if existing["owner_id"] != owner["_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own listings.")

    active_or_approved = await db.borrow_requests.find_one(
        {"charger_id": cid, "status": {"$in": ["approved", "active"]}}
    )
    if active_or_approved:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a listing with an approved or active session.",
        )

    await db.borrow_requests.update_many(
        {"charger_id": cid, "status": "pending"},
        {"$set": {"status": "cancelled", "cancelled_at": utc_now(), "updated_at": utc_now()}},
    )
    await db.chargers.delete_one({"_id": cid})
    return {"message": "Charger listing deleted successfully."}
