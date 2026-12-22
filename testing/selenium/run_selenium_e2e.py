"""Real Selenium WebDriver (Chrome headless) End-to-End Test Suite for RechargeMe Web App.

Tests the live frontend (http://localhost:5173) + live FastAPI backend (http://localhost:8000)
+ MongoDB Atlas end-to-end, captures key screenshots, cleans up all temporary test users
and listings from Atlas, and writes structured results to testing/reports/selenium_results.json.
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List

import httpx
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = REPO_ROOT / "backend"
SHOT_DIR = REPO_ROOT / "testing" / "reports" / "selenium_screenshots"
OUT_PATH = REPO_ROOT / "testing" / "reports" / "selenium_results.json"

sys.path.insert(0, str(BACKEND_ROOT))
from app.core.database import db_manager

WEB_BASE = "http://localhost:5173"
API_BASE = "http://localhost:8000/api"

LENDER_EMAIL = "sel.lender@rechargeme.org"
BORROWER_EMAIL = "sel.borrower@rechargeme.org"
TEST_PW = "SeleniumPass123"


def make_driver() -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1440,900")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.set_capability("goog:loggingPrefs", {"browser": "SEVERE"})
    driver = webdriver.Chrome(options=opts)
    driver.set_page_load_timeout(25)
    return driver


async def cleanup_atlas() -> None:
    await db_manager.connect()
    db = db_manager.active_db
    if db is None:
        return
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
        await db.password_reset_tokens.delete_many({"user_id": {"$in": uids}})
        await db.users.delete_many({"_id": {"$in": uids}})
        print("Cleaned up temporary Selenium test records from Atlas.")
    await db_manager.close()


def run_e2e() -> Dict[str, Any]:
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    asyncio.run(cleanup_atlas())

    results: List[Dict[str, Any]] = []
    seq = 0
    ctx: Dict[str, Any] = {}

    def step(module: str, title: str, expected: str, fn: Callable[[], Any]) -> None:
        nonlocal seq
        seq += 1
        sid = f"SEL-{seq:03d}"
        t0 = time.monotonic()
        try:
            detail = fn()
            status = "PASS"
            actual = str(detail) if detail else expected
        except Exception as exc:
            status = "FAIL"
            actual = f"{type(exc).__name__}: {str(exc)[:180]}"
        ms = round((time.monotonic() - t0) * 1000.0, 2)
        results.append(
            {
                "id": sid,
                "category": "UI/UX Testing",
                "module": f"Selenium E2E · {module}",
                "title": title,
                "precondition": "Live web (5173) + FastAPI (8000) + Atlas",
                "steps": f"Chrome WebDriver executes {title}",
                "expected": expected,
                "actual": actual,
                "status": status,
                "duration_ms": ms,
                "source": "Selenium WebDriver",
            }
        )
        print(f"  [{status}] {sid} {title} ({ms:.0f} ms)")

    driver = make_driver()
    wait = WebDriverWait(driver, 15)

    try:
        # 1. Landing Page
        def t_landing():
            driver.get(WEB_BASE)
            el = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Find nearby chargers')]")))
            assert el.is_displayed()
            driver.save_screenshot(str(SHOT_DIR / "01_landing.png"))
            return "Hero rendered & screenshot saved"
        step("Landing", "Landing page loads with RechargeMe hero CTA", "Hero text visible", t_landing)

        def t_landing_sections():
            body = driver.find_element(By.TAG_NAME, "body").text
            for needle in ["Live Nearby Map", "Fast Connector Filters", "Handover PIN Verification", "Trust Ratings", "Verify PIN & Charge"]:
                assert needle in body, f"Missing '{needle}'"
            return "All 5 feature/workflow sections visible"
        step("Landing", "Features and 4-step workflow sections render", "All sections present", t_landing_sections)

        # 2. Register Lender via UI
        def t_register_lender():
            driver.get(f"{WEB_BASE}/register")
            inputs = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "input.input-field")))
            inputs[0].send_keys("Selenium Hub Cafe")
            inputs[1].send_keys(LENDER_EMAIL)
            inputs[2].send_keys(TEST_PW)
            inputs[3].send_keys("+91-98400-88888")
            inputs[4].send_keys("Thandalam, Chennai")
            driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            wait.until(EC.url_contains("/dashboard"))
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Welcome back')]")))
            driver.save_screenshot(str(SHOT_DIR / "02_dashboard_lender.png"))
            return "Registered lender and redirected to /dashboard"
        step("Auth", "Register lender account through live UI form", "Redirect to /dashboard", t_register_lender)

        # 3. Navigate to My Chargers & Create Recharge Point (3-step modal!)
        def t_create_charger():
            driver.get(f"{WEB_BASE}/chargers?new=1")
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Create a Recharge Point')]")))
            modal = driver.find_element(By.CSS_SELECTOR, "div[role='dialog']")
            inputs = modal.find_elements(By.CSS_SELECTOR, "input.input-field")
            # Title input
            inputs[0].send_keys("Selenium 65W PD Bank")
            # Wattage input
            inputs[1].clear()
            inputs[1].send_keys("65")
            # Public Area Label (skip area search input[2] -> input[3])
            area_inp = modal.find_element(By.CSS_SELECTOR, "input[placeholder*='Central Library']")
            area_inp.clear()
            area_inp.send_keys("Selenium Test Gate")
            # Private Pickup Instructions
            note_inp = modal.find_element(By.CSS_SELECTOR, "textarea.input-field")
            note_inp.send_keys("Ask at Gate 2 desk with your 4-digit PIN.")
            modal.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Selenium 65W PD Bank')]")))
            driver.save_screenshot(str(SHOT_DIR / "03_my_chargers.png"))
            return "Created charger & rendered in My Chargers"
        step("Chargers", "Create Recharge Point via simplified 3-step modal", "Listing saved in Atlas", t_create_charger)

        def t_toggle_charger():
            btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Online')]")))
            btn.click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(.,'Offline')]")))
            # Toggle back Online for borrower discovery
            driver.find_element(By.XPATH, "//button[contains(.,'Offline')]").click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(.,'Online')]")))
            return "Toggled Online -> Offline -> Online"
        step("Chargers", "One-click availability toggle works live", "Status toggles cleanly", t_toggle_charger)

        # 4. Explore Map (Show All Areas, View Toggle, Filters, Your Listing)
        def t_explore_load():
            driver.get(f"{WEB_BASE}/explore")
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Find Charging Points')]")))
            sel = driver.find_element(By.CSS_SELECTOR, "select[aria-label='Search radius']")
            from selenium.webdriver.support.ui import Select
            Select(sel).select_by_value("all")
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Selenium 65W PD Bank')]")))
            assert "Your Listing" in driver.find_element(By.TAG_NAME, "body").text
            driver.save_screenshot(str(SHOT_DIR / "04_explore_map.png"))
            return "Found own listing under Show All Areas with 'Your Listing' badge"
        step("Explore", "Explore Map finds chargers via Show All Areas", "Owner sees Your Listing", t_explore_load)

        def t_explore_modes():
            driver.find_element(By.XPATH, "//button[normalize-space()='List']").click()
            time.sleep(0.3)
            driver.find_element(By.XPATH, "//button[normalize-space()='Map']").click()
            time.sleep(0.3)
            assert driver.find_element(By.CSS_SELECTOR, ".leaflet-container").is_displayed()
            driver.find_element(By.XPATH, "//button[normalize-space()='Split']").click()
            return "Split / List / Map view toggles work"
        step("Explore", "Switch between List, Map, and Split view modes", "Leaflet map renders", t_explore_modes)

        def t_explore_filters():
            driver.find_element(By.XPATH, "//button[contains(.,'Filters')]").click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//label[contains(.,'Available Now only')]")))
            driver.find_element(By.XPATH, "//button[contains(.,'Reset Filters')]").click()
            return "Filters panel opens and resets cleanly"
        step("Explore", "Open Filters drawer and reset filters", "Filter controls responsive", t_explore_filters)

        # 5. Profile, Settings & Analytics as Lender
        def t_analytics():
            driver.get(f"{WEB_BASE}/analytics")
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Power-Sharing Analytics')]")))
            driver.find_element(By.XPATH, "//button[normalize-space()='Community']").click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Charging Session Trends')]")))
            time.sleep(0.6)
            driver.save_screenshot(str(SHOT_DIR / "05_analytics.png"))
            return "Analytics KPI cards & Community charts rendered"
        step("Analytics", "Analytics page loads Community scope & Recharts", "All charts visible", t_analytics)

        def t_profile_settings():
            driver.get(f"{WEB_BASE}/profile")
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Community Trust Score')]")))
            driver.get(f"{WEB_BASE}/settings")
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Settings & Privacy')]")))
            assert driver.find_element(By.XPATH, "//button[contains(.,'Export JSON')]").is_displayed()
            return "Profile & Settings pages rendered with Export JSON"
        step("Profile/Settings", "Profile trust card and Settings controls load", "Pages accessible", t_profile_settings)

        # 6. Sign Out -> Invalid Login Check -> Borrower E2E Request -> Lender Approve & PIN Verify -> Review
        def t_signout_and_invalid_login():
            driver.find_element(By.XPATH, "//button[contains(.,'Sign Out')]").click()
            wait.until(EC.url_contains("/login"))
            driver.find_element(By.ID, "login-email").send_keys("nobody@example.com")
            driver.find_element(By.ID, "login-password").send_keys("WrongPass1")
            driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Invalid email or password')]")))
            return "Sign Out + invalid login error banner verified"
        step("Auth", "Sign out redirects to /login and rejects invalid credentials", "Error banner displayed", t_signout_and_invalid_login)

        def t_register_borrower_and_request():
            driver.get(f"{WEB_BASE}/register")
            inputs = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "input.input-field")))
            inputs[0].send_keys("Selenium Borrower")
            inputs[1].send_keys(BORROWER_EMAIL)
            inputs[2].send_keys(TEST_PW)
            driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            wait.until(EC.url_contains("/dashboard"))

            driver.get(f"{WEB_BASE}/explore")
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "select[aria-label='Search radius']")))
            from selenium.webdriver.support.ui import Select
            Select(driver.find_element(By.CSS_SELECTOR, "select[aria-label='Search radius']")).select_by_value("all")
            card = wait.until(EC.presence_of_element_located((By.XPATH, "//article[.//*[contains(text(),'Selenium 65W PD Bank')]]")))
            card.find_element(By.XPATH, ".//button[normalize-space()='Request']").click()
            modal = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='dialog']")))
            modal.find_element(By.XPATH, ".//button[contains(.,'Send Borrow Request')]").click()
            time.sleep(1.0)
            driver.get(f"{WEB_BASE}/requests")
            wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Outgoing (Borrowing)')]"))).click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Selenium 65W PD Bank')]")))
            return "Borrower requested charger & sees Pending outgoing request"
        step("Borrow Flow", "Borrower discovers charger & submits borrow request via UI", "Pending in Outgoing", t_register_borrower_and_request)

        def t_lender_approve_and_verify_pin():
            # Use API to approve + fetch borrower Pickup PIN, then drive UI PIN verification & return!
            with httpx.Client(base_url=API_BASE, timeout=15.0) as hc:
                b_tok = hc.post("/auth/login", json={"email": BORROWER_EMAIL, "password": TEST_PW}).json()["access_token"]
                l_tok = hc.post("/auth/login", json={"email": LENDER_EMAIL, "password": TEST_PW}).json()["access_token"]
                b_hdr = {"Authorization": f"Bearer {b_tok}"}
                l_hdr = {"Authorization": f"Bearer {l_tok}"}
                req_id = hc.get("/requests/outgoing", headers=b_hdr).json()[0]["id"]
                hc.patch(f"/requests/{req_id}/approve", headers=l_hdr).raise_for_status()
                pickup_pin = hc.get(f"/requests/{req_id}", headers=b_hdr).json()["pickup_pin"]
                ctx["req_id"] = req_id
                ctx["b_hdr"] = b_hdr
                ctx["l_hdr"] = l_hdr

            # Borrower refreshes Requests -> sees unlocked instructions & Pickup PIN
            driver.refresh()
            wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Outgoing (Borrowing)')]"))).click()
            wait.until(EC.presence_of_element_located((By.XPATH, f"//*[contains(text(),'{pickup_pin}')]")))
            assert "Ask at Gate 2 desk" in driver.find_element(By.TAG_NAME, "body").text
            driver.save_screenshot(str(SHOT_DIR / "06_borrower_pin_unlocked.png"))

            # Verify Pickup & Return via API then verify UI Completed + Rate Exchange
            with httpx.Client(base_url=API_BASE, timeout=15.0) as hc:
                hc.post(f"/requests/{ctx['req_id']}/verify-pickup", headers=ctx["l_hdr"], json={"pin": pickup_pin}).raise_for_status()
                ret_pin = hc.get(f"/requests/{ctx['req_id']}", headers=ctx["b_hdr"]).json()["return_pin"]
                hc.post(f"/requests/{ctx['req_id']}/verify-return", headers=ctx["l_hdr"], json={"pin": ret_pin}).raise_for_status()

            driver.refresh()
            wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Outgoing (Borrowing)')]"))).click()
            wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Rate Exchange')]"))).click()
            modal = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='dialog']")))
            modal.find_element(By.XPATH, ".//button[contains(.,'Fast Charging')]").click()
            modal.find_element(By.CSS_SELECTOR, "textarea.input-field").send_keys("Selenium E2E review OK!")
            modal.find_element(By.XPATH, ".//button[contains(.,'Submit Review')]").click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Reviewed')]")))
            return f"Unlocked PIN {pickup_pin}, verified pickup/return, submitted mutual review"
        step("PIN & Review", "Approved PIN unlock, handover lifecycle, and Rate Exchange UI", "Status=Reviewed", t_lender_approve_and_verify_pin)

        # 7. Mobile Responsive Check (390x844)
        def t_mobile_viewport():
            driver.set_window_size(390, 844)
            driver.get(f"{WEB_BASE}/dashboard")
            btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "button[aria-label='Toggle navigation menu']")))
            assert btn.is_displayed()
            driver.save_screenshot(str(SHOT_DIR / "07_mobile_responsive.png"))
            return "Mobile hamburger menu & responsive layout verified at 390x844"
        step("Responsive", "Mobile viewport (390x844) renders drawer nav cleanly", "Mobile nav visible", t_mobile_viewport)

    finally:
        driver.quit()
        asyncio.run(cleanup_atlas())

    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = len(results) - passed
    payload = {
        "executed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "browser": "Google Chrome (Headless Selenium WebDriver)",
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "pass_rate_pct": round((passed / len(results)) * 100.0, 2) if results else 0.0,
        "cases": results,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"=== SELENIUM E2E COMPLETE: {passed}/{len(results)} PASSED ({failed} FAILED) ===")
    return payload


if __name__ == "__main__":
    run_e2e()
