from __future__ import annotations

from typing import Any, Dict, List, Optional

from bson import ObjectId

from app.utils.geo import jitter_coordinates, round_public_distance_km, estimate_walking_eta_minutes
from app.utils.mongo import str_id, utc_now


def build_charger_doc(
    *,
    owner_id: ObjectId,
    title: str,
    device_type: str,
    connector_types: List[str],
    capacity_mah: Optional[int],
    wattage: int,
    cable_included: bool,
    sharing_type: str,
    price_amount: float,
    available_hours: str,
    latitude: float,
    longitude: float,
    area_label: str,
    meeting_instructions: str,
    image_url: Optional[str],
    notes: str,
    status: str = "available",
) -> Dict[str, Any]:
    now = utc_now()
    return {
        "owner_id": owner_id,
        "title": title.strip(),
        "device_type": device_type,
        "connector_types": list(dict.fromkeys(connector_types)),
        "capacity_mah": capacity_mah,
        "wattage": int(wattage),
        "cable_included": bool(cable_included),
        "sharing_type": sharing_type,
        "price_amount": 0.0 if sharing_type == "free" else round(float(price_amount or 0.0), 2),
        "status": status,
        "available_hours": available_hours.strip(),
        "location": {
            "type": "Point",
            "coordinates": [float(longitude), float(latitude)],
        },
        "area_label": area_label.strip(),
        "meeting_instructions": meeting_instructions.strip(),
        "image_url": image_url.strip() if image_url else None,
        "notes": notes.strip() if notes else "",
        "created_at": now,
        "updated_at": now,
    }


def serialize_charger(
    doc: Dict[str, Any],
    *,
    owner: Optional[Dict[str, Any]] = None,
    reveal_exact: bool = False,
    distance_km: Optional[float] = None,
    walking_eta_minutes: Optional[int] = None,
    privacy_radius_meters: int = 250,
    include_owner_phone: bool = False,
) -> Dict[str, Any]:
    """Serialize a charger document while strictly enforcing location privacy."""
    coords = doc["location"]["coordinates"]  # [lng, lat]
    exact_lng, exact_lat = float(coords[0]), float(coords[1])
    charger_id = str_id(doc["_id"])

    if reveal_exact:
        out_lat, out_lng = exact_lat, exact_lng
        is_exact = True
        instructions = doc.get("meeting_instructions")
    else:
        out_lat, out_lng = jitter_coordinates(exact_lat, exact_lng, charger_id, privacy_radius_meters)
        is_exact = False
        instructions = None

    public_distance: Optional[float] = None
    eta: Optional[int] = walking_eta_minutes
    if distance_km is not None:
        public_distance = round(distance_km, 2) if reveal_exact else round_public_distance_km(distance_km)
        if eta is None:
            eta = estimate_walking_eta_minutes(public_distance)

    owner_public = None
    if owner is not None:
        owner_public = {
            "id": str_id(owner["_id"]),
            "name": owner["name"],
            "venue_type": owner.get("venue_type", "individual"),
            "trust_score": round(float(owner.get("trust_score", 0.0)), 2),
            "total_reviews": int(owner.get("total_reviews", 0)),
            "profile_image": owner.get("profile_image"),
        }
        if reveal_exact and include_owner_phone and owner.get("phone"):
            owner_public["phone"] = owner["phone"]

    return {
        "id": charger_id,
        "owner_id": str_id(doc["owner_id"]),
        "owner": owner_public,
        "title": doc["title"],
        "device_type": doc["device_type"],
        "connector_types": doc.get("connector_types", []),
        "capacity_mah": doc.get("capacity_mah"),
        "wattage": int(doc.get("wattage", 0)),
        "cable_included": bool(doc.get("cable_included", True)),
        "sharing_type": doc.get("sharing_type", "free"),
        "price_amount": round(float(doc.get("price_amount", 0.0)), 2),
        "status": doc.get("status", "available"),
        "available_hours": doc.get("available_hours", "Flexible"),
        "location": {
            "lat": out_lat,
            "lng": out_lng,
            "is_exact": is_exact,
        },
        "area_label": doc.get("area_label", ""),
        "meeting_instructions": instructions,
        "image_url": doc.get("image_url"),
        "notes": doc.get("notes", ""),
        "distance_km": public_distance,
        "walking_eta_minutes": eta,
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }
