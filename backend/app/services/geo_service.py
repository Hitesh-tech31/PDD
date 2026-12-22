from __future__ import annotations

import ipaddress
import logging
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import settings
from app.utils.geo import estimate_walking_eta_minutes, haversine_km

logger = logging.getLogger("rechargeme.geo")

NOMINATIM_USER_AGENT = "RechargeMe-SmartPowerSharing/1.0"
FAST_TIMEOUT = httpx.Timeout(4.5, connect=2.5)
ROUTE_TIMEOUT = httpx.Timeout(6.0, connect=2.5)


def _is_public_ip(ip_str: Optional[str]) -> bool:
    if not ip_str:
        return False
    try:
        addr = ipaddress.ip_address(ip_str.strip())
        return addr.is_global
    except ValueError:
        return False


async def search_address(query: str, limit: int = 5) -> Dict[str, Any]:
    """Proxy address autocomplete/geocoding (Geoapify -> OpenRouteService -> Nominatim fallback)."""
    q = query.strip()
    if not q:
        return {"source": "none", "results": []}

    # 1. Geoapify if configured
    if settings.geoapify_configured:
        try:
            async with httpx.AsyncClient(timeout=FAST_TIMEOUT) as client:
                resp = await client.get(
                    "https://api.geoapify.com/v1/geocode/autocomplete",
                    params={"text": q, "limit": limit, "apiKey": settings.GEOAPIFY_API_KEY},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    results = [
                        {
                            "label": f["properties"].get("formatted", q),
                            "area_label": (
                                f["properties"].get("suburb")
                                or f["properties"].get("district")
                                or f["properties"].get("city")
                                or f["properties"].get("formatted", q)
                            ),
                            "lat": float(f["geometry"]["coordinates"][1]),
                            "lng": float(f["geometry"]["coordinates"][0]),
                        }
                        for f in data.get("features", [])
                    ]
                    return {"source": "geoapify", "results": results}
        except Exception as exc:
            logger.warning("Geoapify search fallback triggered: %s", type(exc).__name__)

    # 2. OpenRouteService Pelias Geocoding if configured
    if settings.ors_configured:
        try:
            async with httpx.AsyncClient(timeout=FAST_TIMEOUT) as client:
                resp = await client.get(
                    "https://api.openrouteservice.org/geocode/search",
                    params={"api_key": settings.OPENROUTESERVICE_API_KEY, "text": q, "size": limit},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    results = []
                    for f in data.get("features", []):
                        props = f.get("properties", {})
                        coords = f.get("geometry", {}).get("coordinates", [0, 0])
                        results.append(
                            {
                                "label": props.get("label", q),
                                "area_label": (
                                    props.get("neighbourhood")
                                    or props.get("locality")
                                    or props.get("county")
                                    or props.get("label", q)
                                ),
                                "lat": float(coords[1]),
                                "lng": float(coords[0]),
                            }
                        )
                    if results:
                        return {"source": "openrouteservice", "results": results}
        except Exception as exc:
            logger.warning("OpenRouteService search fallback triggered: %s", type(exc).__name__)

    # 3. Free OpenStreetMap Nominatim fallback
    try:
        async with httpx.AsyncClient(timeout=FAST_TIMEOUT, headers={"User-Agent": NOMINATIM_USER_AGENT}) as client:
            resp = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": q, "format": "jsonv2", "limit": limit, "addressdetails": 1},
            )
            if resp.status_code == 200:
                items = resp.json()
                results = []
                for it in items:
                    addr = it.get("address", {})
                    area = (
                        addr.get("neighbourhood")
                        or addr.get("suburb")
                        or addr.get("city_district")
                        or addr.get("city")
                        or addr.get("town")
                        or it.get("name")
                        or it.get("display_name", q)
                    )
                    results.append(
                        {
                            "label": it.get("display_name", q),
                            "area_label": area,
                            "lat": float(it["lat"]),
                            "lng": float(it["lon"]),
                        }
                    )
                return {"source": "nominatim", "results": results}
    except Exception as exc:
        logger.warning("Nominatim search fallback triggered: %s", type(exc).__name__)

    return {"source": "unavailable", "results": []}


async def reverse_geocode(lat: float, lng: float) -> Dict[str, Any]:
    """Convert coordinates into a public-friendly neighborhood/area label."""
    # 1. Geoapify
    if settings.geoapify_configured:
        try:
            async with httpx.AsyncClient(timeout=FAST_TIMEOUT) as client:
                resp = await client.get(
                    "https://api.geoapify.com/v1/geocode/reverse",
                    params={"lat": lat, "lon": lng, "apiKey": settings.GEOAPIFY_API_KEY},
                )
                if resp.status_code == 200:
                    feats = resp.json().get("features", [])
                    if feats:
                        props = feats[0].get("properties", {})
                        area = (
                            props.get("suburb")
                            or props.get("district")
                            or props.get("city")
                            or props.get("formatted")
                            or f"{lat:.4f}, {lng:.4f}"
                        )
                        return {
                            "source": "geoapify",
                            "label": props.get("formatted", area),
                            "area_label": area,
                            "lat": lat,
                            "lng": lng,
                        }
        except Exception as exc:
            logger.warning("Geoapify reverse fallback triggered: %s", type(exc).__name__)

    # 2. OpenRouteService
    if settings.ors_configured:
        try:
            async with httpx.AsyncClient(timeout=FAST_TIMEOUT) as client:
                resp = await client.get(
                    "https://api.openrouteservice.org/geocode/reverse",
                    params={"api_key": settings.OPENROUTESERVICE_API_KEY, "point.lat": lat, "point.lon": lng, "size": 1},
                )
                if resp.status_code == 200:
                    feats = resp.json().get("features", [])
                    if feats:
                        props = feats[0].get("properties", {})
                        area = (
                            props.get("neighbourhood")
                            or props.get("locality")
                            or props.get("county")
                            or props.get("label")
                            or f"{lat:.4f}, {lng:.4f}"
                        )
                        return {
                            "source": "openrouteservice",
                            "label": props.get("label", area),
                            "area_label": area,
                            "lat": lat,
                            "lng": lng,
                        }
        except Exception as exc:
            logger.warning("OpenRouteService reverse fallback triggered: %s", type(exc).__name__)

    # 3. Nominatim
    try:
        async with httpx.AsyncClient(timeout=FAST_TIMEOUT, headers={"User-Agent": NOMINATIM_USER_AGENT}) as client:
            resp = await client.get(
                "https://nominatim.openstreetmap.org/reverse",
                params={"lat": lat, "lon": lng, "format": "jsonv2"},
            )
            if resp.status_code == 200:
                data = resp.json()
                addr = data.get("address", {})
                area = (
                    addr.get("neighbourhood")
                    or addr.get("suburb")
                    or addr.get("city_district")
                    or addr.get("city")
                    or addr.get("town")
                    or f"{lat:.4f}, {lng:.4f}"
                )
                return {
                    "source": "nominatim",
                    "label": data.get("display_name", area),
                    "area_label": area,
                    "lat": lat,
                    "lng": lng,
                }
    except Exception as exc:
        logger.warning("Nominatim reverse fallback triggered: %s", type(exc).__name__)

    # 4. Offline coordinate fallback
    fallback = f"Near {lat:.4f}, {lng:.4f}"
    return {"source": "coordinates", "label": fallback, "area_label": fallback, "lat": lat, "lng": lng}


async def get_walking_route(
    from_lat: float,
    from_lng: float,
    to_lat: float,
    to_lng: float,
) -> Dict[str, Any]:
    """Calculate walking distance, ETA, and GeoJSON polyline via OpenRouteService/Geoapify/fallback."""
    # 1. OpenRouteService (preferred when configured — user provided key)
    if settings.ors_configured:
        try:
            async with httpx.AsyncClient(timeout=ROUTE_TIMEOUT) as client:
                resp = await client.post(
                    "https://api.openrouteservice.org/v2/directions/foot-walking/geojson",
                    headers={
                        "Authorization": settings.OPENROUTESERVICE_API_KEY,
                        "Content-Type": "application/json",
                    },
                    json={"coordinates": [[from_lng, from_lat], [to_lng, to_lat]]},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    feats = data.get("features", [])
                    if feats:
                        feat = feats[0]
                        summary = feat.get("properties", {}).get("summary", {})
                        dist_m = float(summary.get("distance", 0.0))
                        dur_s = float(summary.get("duration", 0.0))
                        coords_lng_lat = feat.get("geometry", {}).get("coordinates", [])
                        # Return [lat, lng] pairs ready for Leaflet Polyline
                        geometry = [[float(c[1]), float(c[0])] for c in coords_lng_lat]
                        return {
                            "source": "openrouteservice",
                            "distance_km": round(dist_m / 1000.0, 2),
                            "distance_meters": int(round(dist_m)),
                            "duration_minutes": max(1, int(round(dur_s / 60.0))),
                            "geometry": geometry,
                        }
        except Exception as exc:
            logger.warning("OpenRouteService routing fallback triggered: %s", type(exc).__name__)

    # 2. Geoapify routing if configured
    if settings.geoapify_configured:
        try:
            async with httpx.AsyncClient(timeout=ROUTE_TIMEOUT) as client:
                resp = await client.get(
                    "https://api.geoapify.com/v1/routing",
                    params={
                        "waypoints": f"{from_lat},{from_lng}|{to_lat},{to_lng}",
                        "mode": "walk",
                        "apiKey": settings.GEOAPIFY_API_KEY,
                    },
                )
                if resp.status_code == 200:
                    feats = resp.json().get("features", [])
                    if feats:
                        props = feats[0].get("properties", {})
                        dist_m = float(props.get("distance", 0.0))
                        dur_s = float(props.get("time", 0.0))
                        raw_lines = feats[0].get("geometry", {}).get("coordinates", [])
                        geometry: List[List[float]] = []
                        for line in raw_lines:
                            if line and isinstance(line[0], list):
                                geometry.extend([[float(c[1]), float(c[0])] for c in line])
                        return {
                            "source": "geoapify",
                            "distance_km": round(dist_m / 1000.0, 2),
                            "distance_meters": int(round(dist_m)),
                            "duration_minutes": max(1, int(round(dur_s / 60.0))),
                            "geometry": geometry,
                        }
        except Exception as exc:
            logger.warning("Geoapify routing fallback triggered: %s", type(exc).__name__)

    # 3. Haversine urban estimate fallback
    straight_km = haversine_km(from_lat, from_lng, to_lat, to_lng)
    est_km = round(straight_km * 1.25, 2)
    est_min = estimate_walking_eta_minutes(straight_km)
    return {
        "source": "estimate",
        "distance_km": est_km,
        "distance_meters": int(round(est_km * 1000)),
        "duration_minutes": est_min,
        "geometry": [[from_lat, from_lng], [to_lat, to_lng]],
    }


async def ip_locate(client_ip: Optional[str] = None) -> Dict[str, Any]:
    """Approximate city-level fallback when browser GPS is denied or unavailable.

    Uses the caller's public IP when deployed behind the internet; on localhost
    (127.0.0.1 / private IP), queries the local network's public IP so desktop
    testing resolves the user's approximate city.
    """
    target_ip = client_ip.strip() if _is_public_ip(client_ip) else ""

    # 1. ipwho.is (HTTPS, free, no key)
    try:
        url = f"https://ipwho.is/{target_ip}" if target_ip else "https://ipwho.is/"
        async with httpx.AsyncClient(timeout=FAST_TIMEOUT) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("success") is not False and data.get("latitude") is not None:
                    city = data.get("city") or ""
                    region = data.get("region") or ""
                    area = ", ".join(p for p in [city, region] if p) or "Approximate Area"
                    return {
                        "source": "network_ip",
                        "approximate": True,
                        "city": city,
                        "region": region,
                        "area_label": area,
                        "label": area,
                        "lat": round(float(data["latitude"]), 5),
                        "lng": round(float(data["longitude"]), 5),
                    }
    except Exception as exc:
        logger.warning("ipwho.is fallback triggered: %s", type(exc).__name__)

    # 2. ip-api.com (free JSON fallback)
    try:
        url = (
            f"http://ip-api.com/json/{target_ip}?fields=status,city,regionName,lat,lon"
            if target_ip
            else "http://ip-api.com/json/?fields=status,city,regionName,lat,lon"
        )
        async with httpx.AsyncClient(timeout=FAST_TIMEOUT) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "success" and data.get("lat") is not None:
                    city = data.get("city") or ""
                    region = data.get("regionName") or ""
                    area = ", ".join(p for p in [city, region] if p) or "Approximate Area"
                    return {
                        "source": "network_ip",
                        "approximate": True,
                        "city": city,
                        "region": region,
                        "area_label": area,
                        "label": area,
                        "lat": round(float(data["lat"]), 5),
                        "lng": round(float(data["lon"]), 5),
                    }
    except Exception as exc:
        logger.warning("ip-api.com fallback triggered: %s", type(exc).__name__)

    return {"source": "unavailable", "approximate": True, "area_label": "", "label": "", "lat": None, "lng": None}
