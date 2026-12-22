from __future__ import annotations

import hashlib
import hmac
import math
from typing import Tuple

from app.core.config import settings

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Return great-circle distance in kilometers between two WGS84 coordinates."""
    r_lat1 = math.radians(lat1)
    r_lat2 = math.radians(lat2)
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(r_lat1) * math.cos(r_lat2) * math.sin(d_lng / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1 - a)))
    return EARTH_RADIUS_KM * c


def estimate_walking_eta_minutes(distance_km: float, urban_factor: float = 1.25) -> int:
    """Estimate walking ETA in minutes assuming ~4.8 km/h walking speed."""
    walk_km = max(0.05, distance_km * urban_factor)
    minutes = (walk_km / 4.8) * 60.0
    return max(1, int(round(minutes)))


def round_public_distance_km(distance_km: float) -> float:
    """Round distance to nearest 0.1 km (100m) to mitigate trilateration attacks."""
    return round(round(distance_km * 10.0) / 10.0, 1)


def jitter_coordinates(
    lat: float,
    lng: float,
    entity_id: str,
    privacy_radius_meters: int = 250,
) -> Tuple[float, float]:
    """Deterministically jitter coordinates for public map privacy.

    Uses HMAC-SHA256 keyed with the backend secret so:
      - Public markers stay stable across refreshes (great UX)
      - Attackers cannot average repeated responses to pinpoint exact coords
    """
    radius = max(100, min(1000, int(privacy_radius_meters or 250)))
    digest = hmac.new(
        settings.JWT_SECRET_KEY.encode("utf-8"),
        f"jitter:{entity_id}".encode("utf-8"),
        hashlib.sha256,
    ).digest()

    angle = (int.from_bytes(digest[:4], "big") / 2**32) * 2.0 * math.pi
    # Place between 45% and 95% of privacy radius so it never lands right on top
    frac = 0.45 + 0.50 * (int.from_bytes(digest[4:8], "big") / 2**32)
    dist_m = radius * frac

    d_lat = (dist_m * math.cos(angle)) / 111_320.0
    cos_lat = max(0.01, math.cos(math.radians(lat)))
    d_lng = (dist_m * math.sin(angle)) / (111_320.0 * cos_lat)

    j_lat = max(-90.0, min(90.0, round(lat + d_lat, 5)))
    j_lng = max(-180.0, min(180.0, round(lng + d_lng, 5)))
    return j_lat, j_lng
