from __future__ import annotations

from typing import Any, Dict, List, Optional

from bson import ObjectId

from app.core.security import decrypt_pin
from app.utils.mongo import str_id, utc_now


def build_borrow_request_doc(
    *,
    charger_id: ObjectId,
    borrower_id: ObjectId,
    lender_id: ObjectId,
    requested_duration_minutes: int,
    needed_connector: str,
    message: Optional[str] = None,
) -> Dict[str, Any]:
    now = utc_now()
    return {
        "charger_id": charger_id,
        "borrower_id": borrower_id,
        "lender_id": lender_id,
        "status": "pending",
        "requested_duration_minutes": int(requested_duration_minutes),
        "needed_connector": needed_connector,
        "message": message.strip() if message else None,
        "pickup_pin_hash": None,
        "pickup_pin_enc": None,
        "return_pin_hash": None,
        "return_pin_enc": None,
        "pickup_attempts": 0,
        "return_attempts": 0,
        "approved_at": None,
        "started_at": None,
        "completed_at": None,
        "declined_at": None,
        "cancelled_at": None,
        "created_at": now,
        "updated_at": now,
    }


def serialize_borrow_request(
    doc: Dict[str, Any],
    *,
    viewer_id: str,
    charger: Optional[Dict[str, Any]] = None,
    borrower: Optional[Dict[str, Any]] = None,
    lender: Optional[Dict[str, Any]] = None,
    reviewed_by_viewer: bool = False,
) -> Dict[str, Any]:
    """Serialize a borrow request enforcing participant-only PIN & location visibility."""
    req_id = str_id(doc["_id"])
    borrower_id = str_id(doc["borrower_id"])
    lender_id = str_id(doc["lender_id"])
    status = doc.get("status", "pending")

    is_borrower = viewer_id == borrower_id
    is_lender = viewer_id == lender_id
    reveal_private_meeting = status in ("approved", "active") and (is_borrower or is_lender)

    # Security: only the borrower sees the plaintext PIN to share with lender at handover/return.
    pickup_pin: Optional[str] = None
    return_pin: Optional[str] = None
    if is_borrower and status == "approved":
        pickup_pin = decrypt_pin(doc.get("pickup_pin_enc"), f"pickup:{req_id}")
    if is_borrower and status == "active":
        return_pin = decrypt_pin(doc.get("return_pin_enc"), f"return:{req_id}")

    charger_summary: Optional[Dict[str, Any]] = None
    if charger is not None:
        coords = charger["location"]["coordinates"]
        charger_summary = {
            "id": str_id(charger["_id"]),
            "title": charger["title"],
            "device_type": charger["device_type"],
            "connector_types": charger.get("connector_types", []),
            "wattage": int(charger.get("wattage", 0)),
            "capacity_mah": charger.get("capacity_mah"),
            "sharing_type": charger.get("sharing_type", "free"),
            "price_amount": round(float(charger.get("price_amount", 0.0)), 2),
            "area_label": charger.get("area_label", ""),
            "status": charger.get("status", "available"),
            "image_url": charger.get("image_url"),
            "meeting_instructions": charger.get("meeting_instructions") if reveal_private_meeting else None,
            "exact_location": (
                {"lat": float(coords[1]), "lng": float(coords[0])} if reveal_private_meeting else None
            ),
        }

    def _safe_party(party: Optional[Dict[str, Any]], allow_phone: bool = False) -> Optional[Dict[str, Any]]:
        if party is None:
            return None
        out = {
            "id": str_id(party["_id"]),
            "name": party["name"],
            "venue_type": party.get("venue_type", "individual"),
            "trust_score": round(float(party.get("trust_score", 0.0)), 2),
            "total_reviews": int(party.get("total_reviews", 0)),
            "profile_image": party.get("profile_image"),
        }
        prefs = party.get("preferences") or {}
        if allow_phone and prefs.get("show_phone_after_approval") and party.get("phone"):
            out["phone"] = party["phone"]
        return out

    return {
        "id": req_id,
        "charger_id": str_id(doc["charger_id"]),
        "borrower_id": borrower_id,
        "lender_id": lender_id,
        "viewer_role": "borrower" if is_borrower else ("lender" if is_lender else "none"),
        "status": status,
        "requested_duration_minutes": int(doc.get("requested_duration_minutes", 60)),
        "needed_connector": doc.get("needed_connector", "usb_c"),
        "message": doc.get("message"),
        "pickup_pin": pickup_pin,
        "return_pin": return_pin,
        "has_pickup_pin": bool(doc.get("pickup_pin_hash")) and status == "approved",
        "has_return_pin": bool(doc.get("return_pin_hash")) and status == "active",
        "charger": charger_summary,
        "borrower": _safe_party(borrower, allow_phone=reveal_private_meeting and is_lender),
        "lender": _safe_party(lender, allow_phone=reveal_private_meeting and is_borrower),
        "reviewed_by_me": reviewed_by_viewer,
        "approved_at": doc.get("approved_at"),
        "started_at": doc.get("started_at"),
        "completed_at": doc.get("completed_at"),
        "declined_at": doc.get("declined_at"),
        "cancelled_at": doc.get("cancelled_at"),
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }
