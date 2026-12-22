from __future__ import annotations

from typing import Any, Dict, Optional

from app.utils.mongo import str_id, utc_now


def default_preferences() -> Dict[str, Any]:
    return {
        "email_notifications": True,
        "in_app_notifications": True,
        "request_alerts": True,
        "return_reminders": True,
        "privacy_radius_meters": 250,
        "show_phone_after_approval": False,
    }


def build_user_doc(
    *,
    name: str,
    email: str,
    hashed_password: str,
    phone: Optional[str] = None,
    bio: Optional[str] = None,
    default_area: Optional[str] = None,
    venue_type: str = "individual",
) -> Dict[str, Any]:
    now = utc_now()
    return {
        "name": name.strip(),
        "email": email.strip().lower(),
        "hashed_password": hashed_password,
        "phone": phone.strip() if phone else None,
        "bio": bio.strip() if bio else None,
        "default_area": default_area.strip() if default_area else None,
        "profile_image": None,
        "is_lender": venue_type != "individual",
        "venue_type": venue_type,
        "trust_score": 0.0,
        "total_reviews": 0,
        "preferences": default_preferences(),
        "created_at": now,
        "updated_at": now,
    }


def serialize_user_private(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Full user profile returned strictly to the authenticated owner."""
    prefs = {**default_preferences(), **(doc.get("preferences") or {})}
    return {
        "id": str_id(doc["_id"]),
        "name": doc["name"],
        "email": doc["email"],
        "phone": doc.get("phone"),
        "bio": doc.get("bio"),
        "default_area": doc.get("default_area"),
        "profile_image": doc.get("profile_image"),
        "is_lender": bool(doc.get("is_lender", False)),
        "venue_type": doc.get("venue_type", "individual"),
        "trust_score": round(float(doc.get("trust_score", 0.0)), 2),
        "total_reviews": int(doc.get("total_reviews", 0)),
        "preferences": prefs,
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }


def serialize_user_public(doc: Dict[str, Any], include_phone: bool = False) -> Dict[str, Any]:
    """Safe public representation omitting email, password hash, and private prefs."""
    data: Dict[str, Any] = {
        "id": str_id(doc["_id"]),
        "name": doc["name"],
        "profile_image": doc.get("profile_image"),
        "venue_type": doc.get("venue_type", "individual"),
        "is_lender": bool(doc.get("is_lender", False)),
        "trust_score": round(float(doc.get("trust_score", 0.0)), 2),
        "total_reviews": int(doc.get("total_reviews", 0)),
    }
    if include_phone and doc.get("phone"):
        data["phone"] = doc["phone"]
    return data
