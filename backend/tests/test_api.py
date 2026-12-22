from __future__ import annotations

import pytest


async def register_and_login(client, name: str, email: str, password: str = "Power1234", venue_type: str = "individual"):
    resp = await client.post(
        "/api/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
            "venue_type": venue_type,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


@pytest.mark.asyncio
async def test_health_endpoint(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


@pytest.mark.asyncio
async def test_auth_register_login_refresh_and_reuse_detection(client):
    reg = await register_and_login(client, "Alice Charger", "alice@example.com")
    assert reg["token_type"] == "bearer"
    assert reg["user"]["email"] == "alice@example.com"
    assert "hashed_password" not in reg["user"]

    # Duplicate email rejected
    dup = await client.post(
        "/api/auth/register",
        json={"name": "Alice 2", "email": "alice@example.com", "password": "Power1234"},
    )
    assert dup.status_code == 409

    # Invalid login rejected
    bad = await client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "WrongPassword1"},
    )
    assert bad.status_code == 401

    # Valid login works
    login = await client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "Power1234"},
    )
    assert login.status_code == 200
    tokens = login.json()

    # Protected /me endpoint works
    me = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["name"] == "Alice Charger"

    # Refresh token rotates cleanly
    refreshed = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refreshed.status_code == 200
    new_tokens = refreshed.json()
    assert new_tokens["refresh_token"] != tokens["refresh_token"]

    # Reusing rotated refresh token fails (reuse detection)
    reuse = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert reuse.status_code == 401

    # And the family was revoked so even the rotated token is invalidated
    post_reuse = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": new_tokens["refresh_token"]},
    )
    assert post_reuse.status_code == 401


@pytest.mark.asyncio
async def test_forgot_and_reset_password_flow(client):
    await register_and_login(client, "Dana User", "dana@example.com", "OldPass123")
    forgot = await client.post("/api/auth/forgot-password", json={"email": "dana@example.com"})
    assert forgot.status_code == 200
    token = forgot.json().get("dev_reset_token")
    assert token is not None

    reset = await client.post(
        "/api/auth/reset-password",
        json={"token": token, "new_password": "NewPass456"},
    )
    assert reset.status_code == 200

    # Old password fails, new works
    old_login = await client.post("/api/auth/login", json={"email": "dana@example.com", "password": "OldPass123"})
    assert old_login.status_code == 401
    new_login = await client.post("/api/auth/login", json={"email": "dana@example.com", "password": "NewPass456"})
    assert new_login.status_code == 200


@pytest.mark.asyncio
async def test_charger_crud_ownership_nearby_and_location_privacy(client):
    lender = await register_and_login(client, "Lender Leo", "leo@example.com", venue_type="cafe")
    other = await register_and_login(client, "Other Sam", "sam@example.com")
    l_hdr = {"Authorization": f"Bearer {lender['access_token']}"}
    o_hdr = {"Authorization": f"Bearer {other['access_token']}"}

    exact_lat, exact_lng = 12.9716, 77.5946
    create_resp = await client.post(
        "/api/chargers/",
        headers=l_hdr,
        json={
            "title": "Anker 65W PD Power Bank",
            "device_type": "power_bank",
            "connector_types": ["usb_c", "laptop_usb_c_pd"],
            "capacity_mah": 20000,
            "wattage": 65,
            "cable_included": True,
            "sharing_type": "free",
            "available_hours": "09:00 - 20:00",
            "latitude": exact_lat,
            "longitude": exact_lng,
            "area_label": "MG Road Metro Area",
            "meeting_instructions": "Ask for Leo at Counter 2 beside the green lamp.",
            "notes": "Bring student ID for long borrows.",
        },
    )
    assert create_resp.status_code == 201, create_resp.text
    charger = create_resp.json()
    cid = charger["id"]
    assert charger["location"]["is_exact"] is True
    assert charger["meeting_instructions"] == "Ask for Leo at Counter 2 beside the green lamp."

    # Another charger further away with different connector
    await client.post(
        "/api/chargers/",
        headers=l_hdr,
        json={
            "title": "Old Micro-USB Brick",
            "device_type": "wall_adapter",
            "connector_types": ["micro_usb"],
            "wattage": 10,
            "cable_included": True,
            "sharing_type": "free",
            "latitude": 13.05,
            "longitude": 77.70,
            "area_label": "Far East District",
            "meeting_instructions": "Secret room 99",
        },
    )

    # Non-owner cannot edit/delete/status-toggle
    assert (await client.put(f"/api/chargers/{cid}", headers=o_hdr, json={"title": "Hacked"})).status_code == 403
    assert (await client.patch(f"/api/chargers/{cid}/status", headers=o_hdr, json={"status": "offline"})).status_code == 403
    assert (await client.delete(f"/api/chargers/{cid}", headers=o_hdr)).status_code == 403

    # Nearby query filters by radius & connector AND hides exact coordinates + instructions
    nearby = await client.get(
        "/api/chargers/nearby",
        params={"lat": 12.9720, "lng": 77.5950, "radius_km": 3, "connector_type": "usb_c", "min_wattage": 45},
    )
    assert nearby.status_code == 200
    items = nearby.json()
    assert len(items) == 1
    pub = items[0]
    assert pub["id"] == cid
    assert pub["meeting_instructions"] is None
    assert pub["location"]["is_exact"] is False
    # Jittered coords must differ from exact coords
    assert (pub["location"]["lat"], pub["location"]["lng"]) != (exact_lat, exact_lng)
    assert pub["area_label"] == "MG Road Metro Area"
    assert pub["walking_eta_minutes"] >= 1

    # Public detail endpoint also hides instructions & exact coords
    detail = await client.get(f"/api/chargers/{cid}", headers=o_hdr)
    assert detail.status_code == 200
    assert detail.json()["meeting_instructions"] is None
    assert detail.json()["location"]["is_exact"] is False

    # Owner updates charger cleanly
    upd = await client.put(f"/api/chargers/{cid}", headers=l_hdr, json={"wattage": 100})
    assert upd.status_code == 200
    assert upd.json()["wattage"] == 100


@pytest.mark.asyncio
async def test_full_borrow_request_pin_lifecycle_double_booking_reviews_and_analytics(client):
    lender = await register_and_login(client, "Maya Lender", "maya@example.com")
    b1 = await register_and_login(client, "Ben Borrower", "ben@example.com")
    b2 = await register_and_login(client, "Cara Borrower", "cara@example.com")
    l_hdr = {"Authorization": f"Bearer {lender['access_token']}"}
    b1_hdr = {"Authorization": f"Bearer {b1['access_token']}"}
    b2_hdr = {"Authorization": f"Bearer {b2['access_token']}"}

    # Update lender preference to share phone after approval
    await client.put(
        "/api/users/profile",
        headers=l_hdr,
        json={
            "phone": "+1-555-0199",
            "preferences": {
                "email_notifications": False,
                "in_app_notifications": True,
                "request_alerts": True,
                "return_reminders": True,
                "privacy_radius_meters": 250,
                "show_phone_after_approval": True,
            },
        },
    )

    c_resp = await client.post(
        "/api/chargers/",
        headers=l_hdr,
        json={
            "title": "Baseus 30W Fast Power Bank",
            "device_type": "power_bank",
            "connector_types": ["usb_c", "lightning"],
            "capacity_mah": 10000,
            "wattage": 30,
            "cable_included": True,
            "sharing_type": "free",
            "latitude": 12.9716,
            "longitude": 77.5946,
            "area_label": "Central Library",
            "meeting_instructions": "Table 4 near silent zone entrance.",
        },
    )
    cid = c_resp.json()["id"]

    # Both borrowers request the charger while pending
    r1_resp = await client.post(
        "/api/requests/",
        headers=b1_hdr,
        json={"charger_id": cid, "requested_duration_minutes": 60, "needed_connector": "usb_c", "message": "At 6% battery!"},
    )
    assert r1_resp.status_code == 201
    r1 = r1_resp.json()
    rid1 = r1["id"]
    # Before approval, meeting instructions & phone MUST be hidden
    assert r1["charger"]["meeting_instructions"] is None
    assert r1["lender"].get("phone") is None

    r2_resp = await client.post(
        "/api/requests/",
        headers=b2_hdr,
        json={"charger_id": cid, "requested_duration_minutes": 45, "needed_connector": "lightning"},
    )
    assert r2_resp.status_code == 201
    rid2 = r2_resp.json()["id"]

    # Borrower cannot approve their own request
    assert (await client.patch(f"/api/requests/{rid1}/approve", headers=b1_hdr)).status_code == 403

    # Lender approves r1
    appr = await client.patch(f"/api/requests/{rid1}/approve", headers=l_hdr)
    assert appr.status_code == 200
    assert appr.json()["status"] == "approved"
    # Lender MUST NOT receive plaintext pickup_pin
    assert appr.json()["pickup_pin"] is None
    assert appr.json()["has_pickup_pin"] is True

    # Double-booking prevention: approving r2 while r1 is approved fails with 409
    appr2 = await client.patch(f"/api/requests/{rid2}/approve", headers=l_hdr)
    assert appr2.status_code == 409

    # Borrower b1 fetches approved request -> sees pickup_pin, exact meeting instructions & phone
    b1_detail = await client.get(f"/api/requests/{rid1}", headers=b1_hdr)
    assert b1_detail.status_code == 200
    b1_data = b1_detail.json()
    pickup_pin = b1_data["pickup_pin"]
    assert pickup_pin and len(pickup_pin) == 4 and pickup_pin.isdigit()
    assert b1_data["charger"]["meeting_instructions"] == "Table 4 near silent zone entrance."
    assert b1_data["lender"]["phone"] == "+1-555-0199"

    # Uninvolved user b2 cannot view r1
    assert (await client.get(f"/api/requests/{rid1}", headers=b2_hdr)).status_code == 403

    # Wrong pickup PIN rejected
    wrong_pin = "0000" if pickup_pin != "0000" else "9999"
    bad_pick = await client.post(
        f"/api/requests/{rid1}/verify-pickup",
        headers=l_hdr,
        json={"pin": wrong_pin},
    )
    assert bad_pick.status_code == 400

    # Correct pickup PIN activates session and marks charger in_use
    good_pick = await client.post(
        f"/api/requests/{rid1}/verify-pickup",
        headers=l_hdr,
        json={"pin": pickup_pin},
    )
    assert good_pick.status_code == 200
    assert good_pick.json()["status"] == "active"

    c_after_pick = await client.get(f"/api/chargers/{cid}", headers=l_hdr)
    assert c_after_pick.json()["status"] == "in_use"

    # Cannot delete charger during active session
    assert (await client.delete(f"/api/chargers/{cid}", headers=l_hdr)).status_code == 409

    # Borrower sees return_pin while active
    b1_active = (await client.get(f"/api/requests/{rid1}", headers=b1_hdr)).json()
    return_pin = b1_active["return_pin"]
    assert return_pin and len(return_pin) == 4 and return_pin.isdigit()

    # Lender verifies return PIN -> completes session & restores charger to available
    done = await client.post(
        f"/api/requests/{rid1}/verify-return",
        headers=l_hdr,
        json={"pin": return_pin},
    )
    assert done.status_code == 200
    assert done.json()["status"] == "completed"
    c_after_ret = await client.get(f"/api/chargers/{cid}", headers=l_hdr)
    assert c_after_ret.json()["status"] == "available"

    # Mutual reviews update trust_score
    rev1 = await client.post(
        "/api/reviews/",
        headers=b1_hdr,
        json={"request_id": rid1, "rating": 5, "tags": ["Fast Charging", "Friendly"], "comment": "Saved my day!"},
    )
    assert rev1.status_code == 201
    # Duplicate review rejected
    rev_dup = await client.post(
        "/api/reviews/",
        headers=b1_hdr,
        json={"request_id": rid1, "rating": 4, "tags": ["Punctual"]},
    )
    assert rev_dup.status_code == 409

    rev2 = await client.post(
        "/api/reviews/",
        headers=l_hdr,
        json={"request_id": rid1, "rating": 4, "tags": ["Punctual"]},
    )
    assert rev2.status_code == 201

    lender_reviews = (await client.get(f"/api/reviews/user/{lender['user']['id']}")).json()
    assert lender_reviews["trust_score"] == 5.0
    assert lender_reviews["total_reviews"] == 1

    borrower_reviews = (await client.get(f"/api/reviews/user/{b1['user']['id']}")).json()
    assert borrower_reviews["trust_score"] == 4.0
    assert borrower_reviews["total_reviews"] == 1

    # Dashboard & Analytics compute live MongoDB values
    dash = (await client.get("/api/dashboard/summary", headers=l_hdr)).json()
    assert dash["battery_rescues"] == 1
    assert dash["total_listings"] == 1
    assert dash["trust_score"] == 5.0

    overview = (await client.get("/api/analytics/overview", headers=l_hdr)).json()
    assert overview["completed_sessions"] == 1
    assert overview["lent_count"] == 2
    assert overview["estimated_kwh_shared"] > 0

    connectors = (await client.get("/api/analytics/connectors", headers=l_hdr)).json()
    assert connectors["total"] == 2
    assert any(c["connector"] == "usb_c" for c in connectors["distribution"])

    peaks = (await client.get("/api/analytics/peak-hours", headers=l_hdr)).json()
    assert sum(h["sessions"] for h in peaks["by_hour"]) == 2

    impact = (await client.get("/api/analytics/impact", headers=l_hdr)).json()
    assert impact["total_battery_rescues"] == 1

    # Personal data export excludes sensitive password hash & PINs
    exported = (await client.get("/api/users/export", headers=b1_hdr)).json()
    assert "hashed_password" not in exported["profile"]
    for req_item in exported["borrow_requests"]:
        assert "pickup_pin_hash" not in req_item
        assert "pickup_pin_enc" not in req_item
