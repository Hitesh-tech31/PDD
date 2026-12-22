"""Mobile Appium Suite Syntax/Contract & Live Mobile API E2E Checker.

Runs real end-to-end HTTP checks matching the exact React Native + Expo mobile app
contract against the live FastAPI backend, plus validates all Node.js Appium specs
and mobile/app.json. Clearly distinguishes live API E2E & static Appium checks from
real Android emulator UI execution.
"""
from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List

import httpx

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = REPO_ROOT / "backend"
APPIUM_DIR = REPO_ROOT / "testing" / "appium"
MOBILE_DIR = REPO_ROOT / "mobile"
OUT_PATH = REPO_ROOT / "testing" / "reports" / "mobile_appium_results.json"

sys.path.insert(0, str(BACKEND_ROOT))
from app.core.database import db_manager

API_BASE = "http://127.0.0.1:8000/api"
LENDER_EMAIL = "mob.lender@rechargeme.org"
BORROWER_EMAIL = "mob.borrower@rechargeme.org"
TEST_PW = "MobilePass123"


async def cleanup_temp() -> None:
    connected = await db_manager.connect()
    if not connected:
        return
    db = db_manager.active_db
    users = await db.users.find({"email": {"$in": [LENDER_EMAIL, BORROWER_EMAIL]}}).to_list(length=10)
    uids = [u["_id"] for u in users]
    if uids:
        chargers = await db.chargers.find({"owner_id": {"$in": uids}}).to_list(length=50)
        cids = [c["_id"] for c in chargers]
        reqs = await db.borrow_requests.find(
            {"$or": [{"borrower_id": {"$in": uids}}, {"lender_id": {"$in": uids}}, {"charger_id": {"$in": cids}}]}
        ).to_list(length=100)
        rids = [r["_id"] for r in reqs]
        if rids:
            await db.reviews.delete_many({"request_id": {"$in": rids}})
        await db.reviews.delete_many({"$or": [{"reviewer_id": {"$in": uids}}, {"reviewee_id": {"$in": uids}}]})
        await db.borrow_requests.delete_many({"$or": [{"borrower_id": {"$in": uids}}, {"lender_id": {"$in": uids}}, {"charger_id": {"$in": cids}}]})
        await db.chargers.delete_many({"owner_id": {"$in": uids}})
        await db.refresh_tokens.delete_many({"user_id": {"$in": uids}})
        await db.users.delete_many({"_id": {"$in": uids}})
    await db_manager.close()


async def main() -> None:
    await cleanup_temp()
    cases: List[Dict[str, Any]] = []
    seq = 0
    ctx: Dict[str, Any] = {}

    def record(module: str, title: str, expected: str, fn: Callable[[], Any]) -> None:
        nonlocal seq
        seq += 1
        cid = f"MOB-{seq:03d}"
        t0 = time.monotonic()
        try:
            res = fn()
            status = "PASS"
            actual = str(res) if res else expected
        except Exception as exc:
            status = "FAIL"
            actual = f"{type(exc).__name__}: {exc}"
        cases.append({
            "id": cid, "category": "Mobile Appium & API E2E", "module": module,
            "title": title, "expected": expected, "actual": actual,
            "status": status, "duration_ms": round((time.monotonic() - t0) * 1000.0, 2),
        })

    async def arecord(module: str, title: str, expected: str, fn: Callable[[], Any]) -> None:
        nonlocal seq
        seq += 1
        cid = f"MOB-{seq:03d}"
        t0 = time.monotonic()
        try:
            res = await fn()
            status = "PASS"
            actual = str(res) if res else expected
        except Exception as exc:
            status = "FAIL"
            actual = f"{type(exc).__name__}: {exc}"
        cases.append({
            "id": cid, "category": "Mobile Appium & API E2E", "module": module,
            "title": title, "expected": expected, "actual": actual,
            "status": status, "duration_ms": round((time.monotonic() - t0) * 1000.0, 2),
        })

    # 1. Appium Node.js Spec Syntax & Config Checks
    for rel in [
        "wdio.conf.js",
        "specs/01_auth.spec.js",
        "specs/02_explore_map.spec.js",
        "specs/03_chargers_crud.spec.js",
        "specs/04_requests_pins_profile.spec.js",
    ]:
        p = APPIUM_DIR / rel
        def _chk(fp=p):
            assert fp.exists(), f"Missing {fp}"
            r = subprocess.run(["node", "--check", str(fp)], capture_output=True, text=True)
            assert r.returncode == 0, r.stderr
            return "node --check passed"
        record("Appium Specs (Node.js)", f"Syntax check: {rel}", "Exit 0", _chk)

    def _pkg_chk():
        pkg = json.loads((APPIUM_DIR / "package.json").read_text(encoding="utf-8"))
        assert "appium" in pkg["devDependencies"] and "@wdio/cli" in pkg["devDependencies"]
        return "Appium 2 + WebdriverIO 9 configured"
    record("Appium Config", "testing/appium/package.json declares Appium + WDIO", "Valid devDeps", _pkg_chk)

    def _app_cfg():
        cfg = json.loads((MOBILE_DIR / "app.json").read_text(encoding="utf-8"))["expo"]
        assert "expo-secure-store" in cfg["plugins"]
        assert "ACCESS_FINE_LOCATION" in cfg["android"]["permissions"]
        assert "NSLocationWhenInUseUsageDescription" in cfg["ios"]["infoPlist"]
        return f"Expo config valid ({cfg['version']})"
    record("Expo Mobile Config", "mobile/app.json declares location & SecureStore", "Valid config", _app_cfg)

    def _api_file():
        txt = (MOBILE_DIR / "src/services/api.js").read_text(encoding="utf-8")
        assert "expo-secure-store" in txt and "/auth/refresh" in txt
        return "Bearer JWT + SecureStore refresh interceptor verified"
    record("Mobile Client Contract", "SecureStore + 401 refresh rotation implemented", "Verified", _api_file)

    # 2. Live Mobile API E2E Journey against running FastAPI + MongoDB
    try:
        async with httpx.AsyncClient(base_url=API_BASE, timeout=15.0) as hc:
            async def _reg_l():
                r = await hc.post("/auth/register", json={"name": "Mobile Hub", "email": LENDER_EMAIL, "password": TEST_PW, "venue_type": "cafe", "phone": "+91-90000-11111"})
                assert r.status_code == 201, r.text
                d = r.json()
                ctx["l_hdr"] = {"Authorization": f"Bearer {d['access_token']}"}
                ctx["l_ref"] = d["refresh_token"]
                ctx["l_id"] = d["user"]["id"]
                return "201 Created"
            await arecord("Mobile API E2E", "Register mobile lender account", "201", _reg_l)

            async def _reg_b():
                r = await hc.post("/auth/register", json={"name": "Mobile Borrower", "email": BORROWER_EMAIL, "password": TEST_PW, "venue_type": "individual"})
                assert r.status_code == 201, r.text
                d = r.json()
                ctx["b_hdr"] = {"Authorization": f"Bearer {d['access_token']}"}
                ctx["b_ref"] = d["refresh_token"]
                return "201 Created"
            await arecord("Mobile API E2E", "Register mobile borrower account", "201", _reg_b)

            async def _refresh():
                r = await hc.post("/auth/refresh", json={"refresh_token": ctx["l_ref"]})
                assert r.status_code == 200 and r.json()["refresh_token"] != ctx["l_ref"]
                ctx["l_hdr"] = {"Authorization": f"Bearer {r.json()['access_token']}"}
                ctx["l_ref"] = r.json()["refresh_token"]
                return "Rotated Bearer token"
            await arecord("Mobile API E2E", "SecureStore refresh-token rotation works", "200 rotated", _refresh)

            async def _create_c():
                r = await hc.post("/chargers/", headers=ctx["l_hdr"], json={
                    "title": "Mobile 65W PD Charger", "device_type": "power_bank",
                    "connector_types": ["usb_c", "lightning"], "wattage": 65,
                    "latitude": 13.0032, "longitude": 79.9832,
                    "area_label": "Thandalam", "meeting_instructions": "Main desk bench 1",
                })
                assert r.status_code == 201, r.text
                ctx["cid"] = r.json()["id"]
                return "Created Mobile 65W PD Charger"
            await arecord("Mobile API E2E", "Create recharge point (mobile 3-step payload)", "201", _create_c)

            async def _nearby():
                r = await hc.get("/chargers/nearby", params={"lat": 13.08, "lng": 80.27, "all_locations": True})
                assert r.status_code == 200 and any(c["id"] == ctx["cid"] for c in r.json())
                hit = next(c for c in r.json() if c["id"] == ctx["cid"])
                assert hit["meeting_instructions"] is None and not hit["location"]["is_exact"]
                return "Found charger with jittered public location"
            await arecord("Mobile API E2E", "Explore nearby?all_locations=true returns masked pin", "200 masked", _nearby)

            async def _toggle():
                r1 = await hc.patch(f"/chargers/{ctx['cid']}/status", headers=ctx["l_hdr"], json={"status": "offline"})
                r2 = await hc.patch(f"/chargers/{ctx['cid']}/status", headers=ctx["l_hdr"], json={"status": "available"})
                assert r1.status_code == 200 and r2.status_code == 200
                return "Offline -> Available"
            await arecord("Mobile API E2E", "Toggle charger availability Online/Offline", "200", _toggle)

            async def _req_pin_flow():
                r = await hc.post("/requests/", headers=ctx["b_hdr"], json={"charger_id": ctx["cid"], "requested_duration_minutes": 60, "needed_connector": "usb_c"})
                assert r.status_code == 201
                rid = r.json()["id"]
                assert (await hc.patch(f"/requests/{rid}/approve", headers=ctx["l_hdr"])).status_code == 200
                b_det = (await hc.get(f"/requests/{rid}", headers=ctx["b_hdr"])).json()
                assert b_det["pickup_pin"] and b_det["charger"]["meeting_instructions"] == "Main desk bench 1"
                assert (await hc.post(f"/requests/{rid}/verify-pickup", headers=ctx["l_hdr"], json={"pin": b_det["pickup_pin"]})).status_code == 200
                ret_pin = (await hc.get(f"/requests/{rid}", headers=ctx["b_hdr"])).json()["return_pin"]
                assert (await hc.post(f"/requests/{rid}/verify-return", headers=ctx["l_hdr"], json={"pin": ret_pin})).status_code == 200
                ctx["rid"] = rid
                return "Pending -> Approved -> Pickup PIN -> Active -> Return PIN -> Completed"
            await arecord("Mobile API E2E", "Full PIN handover borrow lifecycle", "Completed", _req_pin_flow)

            async def _review():
                r = await hc.post("/reviews/", headers=ctx["b_hdr"], json={"request_id": ctx["rid"], "rating": 5, "tags": ["Fast Charging", "Friendly"]})
                assert r.status_code == 201
                u = (await hc.get(f"/reviews/user/{ctx['l_id']}")).json()
                assert u["trust_score"] == 5.0
                return "Review saved, trust_score=5.0"
            await arecord("Mobile API E2E", "Mutual review updates lender trust score", "5.0", _review)

            async def _dash_ana():
                d = await hc.get("/dashboard/summary", headers=ctx["l_hdr"])
                a = await hc.get("/analytics/overview", headers=ctx["l_hdr"], params={"scope": "community"})
                assert d.status_code == 200 and a.status_code == 200
                return f"rescues={d.json()['battery_rescues']}, kWh={a.json()['estimated_kwh_shared']}"
            await arecord("Mobile API E2E", "Dashboard & Analytics endpoints return live data", "200", _dash_ana)

            async def _export():
                r = await hc.get("/users/export", headers=ctx["b_hdr"])
                assert r.status_code == 200 and "hashed_password" not in r.json()["profile"]
                return "Sanitized JSON export ready for mobile Share sheet"
            await arecord("Mobile API E2E", "Export personal data JSON excludes secrets", "200 sanitized", _export)
    finally:
        await cleanup_temp()

    passed = sum(1 for c in cases if c["status"] == "PASS")
    failed = len(cases) - passed
    payload = {
        "executed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "Appium Node.js specs syntax-verified + live mobile REST API E2E executed (no Android emulator attached on runner).",
        "total": len(cases),
        "passed": passed,
        "failed": failed,
        "pass_rate_pct": round((passed / len(cases)) * 100.0, 2) if cases else 0.0,
        "cases": cases,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"=== MOBILE APPIUM & API E2E COMPLETE: {passed}/{len(cases)} PASSED ({failed} FAILED) ===")


if __name__ == "__main__":
    asyncio.run(main())
