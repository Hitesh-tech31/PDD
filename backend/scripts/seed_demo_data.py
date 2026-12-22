"""OPTIONAL LOCAL DEVELOPMENT SEED SCRIPT.

Do NOT run in production! Populates sample lenders, chargers, completed
sessions, and reviews in the configured MongoDB database so local UI
charts, maps, and request flows can be previewed immediately.

Usage:
    cd backend
    python scripts/seed_demo_data.py
"""
from __future__ import annotations

import asyncio
import sys
from datetime import timedelta
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import settings
from app.core.database import db_manager
from app.core.security import hash_password
from app.models.borrow_request import build_borrow_request_doc
from app.models.charger import build_charger_doc
from app.models.review import build_review_doc
from app.models.user import build_user_doc
from app.utils.mongo import utc_now


async def seed() -> None:
    if settings.is_production:
        raise RuntimeError("Refusing to seed demo data when ENVIRONMENT=production.")

    connected = await db_manager.connect()
    if not connected:
        raise RuntimeError(db_manager.last_error or "Could not connect to MongoDB.")

    db = db_manager.active_db
    demo_email = "demo.cafe@rechargeme.local"
    if await db.users.find_one({"email": demo_email}):
        print("Demo seed data already exists. Skipping.")
        await db_manager.close()
        return

    pw = hash_password("DemoPass123")
    cafe = build_user_doc(
        name="Volt Bean Cafe",
        email=demo_email,
        hashed_password=pw,
        phone="+1-555-0101",
        bio="Community-friendly cafe offering 65W PD charging docks near every window booth.",
        default_area="Central District",
        venue_type="cafe",
    )
    student = build_user_doc(
        name="Aarav Mehta",
        email="demo.student@rechargeme.local",
        hashed_password=pw,
        phone="+1-555-0102",
        bio="CS grad student usually around the Engineering Library with a spare Anker power bank.",
        default_area="Campus North",
        venue_type="campus",
    )
    shop = build_user_doc(
        name="QuickFix Electronics",
        email="demo.shop@rechargeme.local",
        hashed_password=pw,
        phone="+1-555-0103",
        bio="Trusted electronics counter offering loaner chargers for quick rescues.",
        default_area="Market Street",
        venue_type="shop",
    )

    cafe_id = (await db.users.insert_one(cafe)).inserted_id
    student_id = (await db.users.insert_one(student)).inserted_id
    shop_id = (await db.users.insert_one(shop)).inserted_id

    chargers = [
        build_charger_doc(
            owner_id=cafe_id,
            title="Cafe 65W USB-C Multi-Port Station",
            device_type="venue_station",
            connector_types=["usb_c", "lightning", "usb_a"],
            capacity_mah=None,
            wattage=65,
            cable_included=True,
            sharing_type="free",
            price_amount=0,
            available_hours="07:30 - 22:00",
            latitude=12.9719,
            longitude=77.5942,
            area_label="Church Street / Central",
            meeting_instructions="Show your pickup PIN at the espresso bar counter.",
            image_url=None,
            notes="Free for guests and community members up to 2 hours.",
        ),
        build_charger_doc(
            owner_id=student_id,
            title="Anker 20,000mAh 65W Power Bank",
            device_type="power_bank",
            connector_types=["usb_c", "laptop_usb_c_pd", "usb_a"],
            capacity_mah=20000,
            wattage=65,
            cable_included=True,
            sharing_type="deposit",
            price_amount=10.0,
            available_hours="10:00 - 19:00",
            latitude=12.9748,
            longitude=77.5988,
            area_label="Cubbon Park Library Gate",
            meeting_instructions="Meet on the benches beside the south library reading room.",
            image_url=None,
            notes="Includes braided 100W USB-C cable. Deposit returned immediately upon return.",
        ),
        build_charger_doc(
            owner_id=shop_id,
            title="MagSafe Wireless Pad + 20W Adapter",
            device_type="wireless_magsafe",
            connector_types=["wireless_qi", "lightning", "usb_c"],
            capacity_mah=None,
            wattage=20,
            cable_included=True,
            sharing_type="paid",
            price_amount=1.5,
            available_hours="09:30 - 21:00",
            latitude=12.9688,
            longitude=77.5915,
            area_label="Residency Road Arcade",
            meeting_instructions="Counter B inside QuickFix Electronics.",
            image_url=None,
            notes="Great for iPhones and Qi earbuds.",
        ),
    ]
    c_ids = [(await db.chargers.insert_one(c)).inserted_id for c in chargers]

    now = utc_now()
    for days_ago, cid, b_id, l_id, conn, rating in [
        (6, c_ids[0], student_id, cafe_id, "usb_c", 5),
        (3, c_ids[1], cafe_id, student_id, "laptop_usb_c_pd", 5),
        (1, c_ids[2], student_id, shop_id, "wireless_qi", 4),
    ]:
        req = build_borrow_request_doc(
            charger_id=cid,
            borrower_id=b_id,
            lender_id=l_id,
            requested_duration_minutes=60,
            needed_connector=conn,
            message="Quick battery rescue session",
        )
        created = now - timedelta(days=days_ago, hours=2)
        req["status"] = "completed"
        req["created_at"] = created
        req["approved_at"] = created + timedelta(minutes=4)
        req["started_at"] = created + timedelta(minutes=12)
        req["completed_at"] = created + timedelta(minutes=68)
        req["updated_at"] = req["completed_at"]
        rid = (await db.borrow_requests.insert_one(req)).inserted_id

        rev = build_review_doc(
            request_id=rid,
            reviewer_id=b_id,
            reviewee_id=l_id,
            rating=rating,
            tags=["Fast Charging", "Friendly", "Safe Location"],
            comment="Smooth handover and quick charge!",
        )
        rev["created_at"] = req["completed_at"] + timedelta(minutes=5)
        await db.reviews.insert_one(rev)

    # Recalculate trust scores from seeded reviews
    for uid in (cafe_id, student_id, shop_id):
        rows = await db.reviews.find({"reviewee_id": uid}).to_list(length=50)
        if rows:
            avg = round(sum(r["rating"] for r in rows) / len(rows), 2)
            await db.users.update_one(
                {"_id": uid},
                {"$set": {"trust_score": avg, "total_reviews": len(rows)}},
            )

    print("Seeded 3 demo users, 3 chargers, 3 completed sessions, and 3 reviews.")
    print("Demo password for all demo accounts: DemoPass123")
    await db_manager.close()


if __name__ == "__main__":
    asyncio.run(seed())
