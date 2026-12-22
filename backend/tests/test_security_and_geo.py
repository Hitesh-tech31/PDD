from __future__ import annotations

import pytest

from app.core.config import settings
from app.core.rate_limit import rate_limiter


@pytest.mark.asyncio
async def test_rate_limiting_returns_429(client):
    rate_limiter.reset()
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_limit = settings.AUTH_RATE_LIMIT_PER_MINUTE
    settings.RATE_LIMIT_ENABLED = True
    settings.AUTH_RATE_LIMIT_PER_MINUTE = 2
    try:
        r1 = await client.post("/api/auth/login", json={"email": "x@example.com", "password": "wrong"})
        r2 = await client.post("/api/auth/login", json={"email": "x@example.com", "password": "wrong"})
        r3 = await client.post("/api/auth/login", json={"email": "x@example.com", "password": "wrong"})
        assert r1.status_code == 401
        assert r2.status_code == 401
        assert r3.status_code == 429
        assert "Retry-After" in r3.headers
    finally:
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.AUTH_RATE_LIMIT_PER_MINUTE = orig_limit
        rate_limiter.reset()


@pytest.mark.asyncio
async def test_change_password_and_account_deletion_guard(client):
    reg = await client.post(
        "/api/auth/register",
        json={"name": "Guard User", "email": "guard@example.com", "password": "OldPassword1"},
    )
    assert reg.status_code == 201
    tokens = reg.json()
    hdr = {"Authorization": f"Bearer {tokens['access_token']}"}

    # Change password with wrong current fails
    bad = await client.put(
        "/api/users/change-password",
        headers=hdr,
        json={"current_password": "NopePassword1", "new_password": "NewPassword2"},
    )
    assert bad.status_code == 400

    # Change password succeeds & revokes refresh tokens
    ok = await client.put(
        "/api/users/change-password",
        headers=hdr,
        json={"current_password": "OldPassword1", "new_password": "NewPassword2"},
    )
    assert ok.status_code == 200
    assert (
        await client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    ).status_code == 401

    # Delete account succeeds when no active session exists
    deleted = await client.delete("/api/users/account", headers=hdr)
    assert deleted.status_code == 200
    assert (await client.get("/api/auth/me", headers=hdr)).status_code == 401


@pytest.mark.asyncio
async def test_geo_route_respects_charger_privacy_and_bounds(client):
    # Invalid lat/lng rejected by Pydantic bounds
    bad = await client.get("/api/chargers/nearby", params={"lat": 120, "lng": 77})
    assert bad.status_code == 422

    lender = (
        await client.post(
            "/api/auth/register",
            json={"name": "Geo Lender", "email": "geolender@example.com", "password": "Password123"},
        )
    ).json()
    c = (
        await client.post(
            "/api/chargers/",
            headers={"Authorization": f"Bearer {lender['access_token']}"},
            json={
                "title": "Geo Privacy Charger",
                "device_type": "power_bank",
                "connector_types": ["usb_c"],
                "wattage": 20,
                "latitude": 12.9716,
                "longitude": 77.5946,
                "area_label": "MG Road",
                "meeting_instructions": "Hidden locker #7",
            },
        )
    ).json()

    # Public route to charger_id uses jittered destination (not exact)
    pub_route = await client.get(
        "/api/geo/route",
        params={"from_lat": 12.9700, "from_lng": 77.5930, "charger_id": c["id"]},
    )
    assert pub_route.status_code == 200
    assert pub_route.json()["destination_is_exact"] is False
    assert pub_route.json()["distance_meters"] > 0

    # Owner route to charger_id gets exact destination
    own_route = await client.get(
        "/api/geo/route",
        headers={"Authorization": f"Bearer {lender['access_token']}"},
        params={"from_lat": 12.9700, "from_lng": 77.5930, "charger_id": c["id"]},
    )
    assert own_route.status_code == 200
    assert own_route.json()["destination_is_exact"] is True

    # all_locations=true finds charger even when searching far away
    far_search = await client.get(
        "/api/chargers/nearby",
        params={"lat": 13.0827, "lng": 80.2707, "all_locations": True},
    )
    assert far_search.status_code == 200
    assert len(far_search.json()) == 1
    assert far_search.json()[0]["id"] == c["id"]
