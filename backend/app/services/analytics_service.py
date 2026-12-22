from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from bson import ObjectId

from app.services.request_service import _hydrate_requests
from app.utils.constants import ENERGY_UTILIZATION_FACTOR
from app.utils.mongo import ensure_utc, str_id, utc_now


def _date_match(
    user_id: ObjectId,
    start_date: Optional[datetime],
    end_date: Optional[datetime],
    scope: str = "personal",
) -> Dict[str, Any]:
    match: Dict[str, Any] = {}
    if scope != "community":
        match["$or"] = [{"borrower_id": user_id}, {"lender_id": user_id}]
    if start_date or end_date:
        created_filter: Dict[str, Any] = {}
        if start_date:
            created_filter["$gte"] = ensure_utc(start_date)
        if end_date:
            created_filter["$lte"] = ensure_utc(end_date)
        match["created_at"] = created_filter
    return match


def _session_duration_minutes(req: Dict[str, Any]) -> float:
    started = ensure_utc(req.get("started_at"))
    completed = ensure_utc(req.get("completed_at"))
    if started and completed and completed > started:
        return (completed - started).total_seconds() / 60.0
    return float(req.get("requested_duration_minutes", 60))


def _session_kwh(req: Dict[str, Any], chargers_map: Dict[str, Dict[str, Any]]) -> float:
    charger = chargers_map.get(str_id(req.get("charger_id")))
    wattage = float(charger.get("wattage", 18)) if charger else 18.0
    hours = max(0.1, _session_duration_minutes(req) / 60.0)
    return (wattage * hours * ENERGY_UTILIZATION_FACTOR) / 1000.0


async def _load_chargers_map(db: Any, reqs: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    cids = list({r["charger_id"] for r in reqs if r.get("charger_id")})
    if not cids:
        return {}
    docs = await db.chargers.find({"_id": {"$in": cids}}).to_list(length=len(cids))
    return {str_id(c["_id"]): c for c in docs}


async def get_analytics_overview(
    db: Any,
    user: Dict[str, Any],
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    scope: str = "personal",
) -> Dict[str, Any]:
    uid = user["_id"]
    match = _date_match(uid, start_date, end_date, scope)
    reqs = await db.borrow_requests.find(match).to_list(length=5000)

    total_requests = len(reqs)
    completed = [r for r in reqs if r.get("status") == "completed"]
    active = [r for r in reqs if r.get("status") == "active"]
    borrowed_count = sum(1 for r in reqs if r.get("borrower_id") == uid)
    lent_count = sum(1 for r in reqs if r.get("lender_id") == uid)

    avg_duration = (
        round(sum(_session_duration_minutes(r) for r in completed) / len(completed), 1)
        if completed
        else 0.0
    )

    response_mins: List[float] = []
    for r in reqs:
        created = ensure_utc(r.get("created_at"))
        approved = ensure_utc(r.get("approved_at"))
        if created and approved and approved >= created:
            response_mins.append((approved - created).total_seconds() / 60.0)
    avg_response = round(sum(response_mins) / len(response_mins), 1) if response_mins else 0.0

    chargers_map = await _load_chargers_map(db, completed)
    est_kwh = round(sum(_session_kwh(r, chargers_map) for r in completed), 3)

    return {
        "scope": scope,
        "total_requests": total_requests,
        "completed_sessions": len(completed),
        "active_sessions": len(active),
        "borrowed_count": borrowed_count,
        "lent_count": lent_count,
        "avg_session_duration_minutes": avg_duration,
        "avg_lender_response_minutes": avg_response,
        "estimated_kwh_shared": est_kwh,
        "completion_rate_pct": round((len(completed) / total_requests) * 100.0, 1) if total_requests else 0.0,
    }


async def get_sessions_trend(
    db: Any,
    user: Dict[str, Any],
    granularity: str = "weekly",
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    scope: str = "personal",
) -> Dict[str, Any]:
    uid = user["_id"]
    if not start_date:
        days = {"daily": 14, "weekly": 84, "monthly": 180}.get(granularity, 84)
        start_date = utc_now() - timedelta(days=days)
    match = _date_match(uid, start_date, end_date, scope)
    reqs = await db.borrow_requests.find(match).to_list(length=5000)

    buckets: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {"label": "", "total": 0, "borrowed": 0, "lent": 0, "completed": 0}
    )

    for r in reqs:
        dt = ensure_utc(r.get("created_at"))
        if not dt:
            continue
        if granularity == "daily":
            key = dt.strftime("%Y-%m-%d")
        elif granularity == "monthly":
            key = dt.strftime("%Y-%m")
        else:
            iso = dt.isocalendar()
            key = f"{iso.year}-W{iso.week:02d}"

        entry = buckets[key]
        entry["label"] = key
        entry["total"] += 1
        if r.get("borrower_id") == uid:
            entry["borrowed"] += 1
        if r.get("lender_id") == uid:
            entry["lent"] += 1
        if r.get("status") == "completed":
            entry["completed"] += 1

    series = [buckets[k] for k in sorted(buckets.keys())]
    return {"granularity": granularity, "scope": scope, "series": series}


async def get_connector_distribution(
    db: Any,
    user: Dict[str, Any],
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    scope: str = "personal",
) -> Dict[str, Any]:
    uid = user["_id"]
    match = _date_match(uid, start_date, end_date, scope)
    reqs = await db.borrow_requests.find(match).to_list(length=5000)

    counts = Counter(r.get("needed_connector", "usb_c") for r in reqs)
    total = sum(counts.values())
    items = [
        {
            "connector": conn,
            "count": cnt,
            "percentage": round((cnt / total) * 100.0, 1) if total else 0.0,
        }
        for conn, cnt in counts.most_common()
    ]
    return {"scope": scope, "total": total, "distribution": items}


async def get_peak_hours(
    db: Any,
    user: Dict[str, Any],
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    scope: str = "personal",
) -> Dict[str, Any]:
    uid = user["_id"]
    match = _date_match(uid, start_date, end_date, scope)
    reqs = await db.borrow_requests.find(match).to_list(length=5000)

    hours = [0] * 24
    days_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    by_day = [0] * 7

    for r in reqs:
        dt = ensure_utc(r.get("created_at"))
        if not dt:
            continue
        hours[dt.hour] += 1
        by_day[dt.weekday()] += 1

    return {
        "scope": scope,
        "by_hour": [{"hour": f"{h:02d}:00", "hour_num": h, "sessions": hours[h]} for h in range(24)],
        "by_day": [{"day": days_order[i], "sessions": by_day[i]} for i in range(7)],
    }


async def get_impact_metrics(
    db: Any,
    user: Dict[str, Any],
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    scope: str = "personal",
) -> Dict[str, Any]:
    uid = user["_id"]
    match = _date_match(uid, start_date, end_date, scope)
    match["status"] = "completed"
    completed = await db.borrow_requests.find(match).to_list(length=5000)
    chargers_map = await _load_chargers_map(db, completed)

    total_kwh = round(sum(_session_kwh(r, chargers_map) for r in completed), 3)
    # Rough estimate: 0.4 kg CO2 saved vs buying disposable/extra single-use adapters per 25 rescues,
    # expressed simply as avoided duplicate chargers / e-waste grams.
    estimated_co2_kg_saved = round(len(completed) * 0.08 + total_kwh * 0.12, 2)

    review_match: Dict[str, Any] = {} if scope == "community" else {"reviewee_id": uid}
    if start_date or end_date:
        cf: Dict[str, Any] = {}
        if start_date:
            cf["$gte"] = ensure_utc(start_date)
        if end_date:
            cf["$lte"] = ensure_utc(end_date)
        review_match["created_at"] = cf

    reviews = await db.reviews.find(review_match).sort("created_at", 1).to_list(length=2000)
    trend_buckets: Dict[str, List[int]] = defaultdict(list)
    for rv in reviews:
        dt = ensure_utc(rv.get("created_at"))
        if dt:
            trend_buckets[dt.strftime("%Y-%m")].append(int(rv["rating"]))

    trust_trend = [
        {
            "period": k,
            "avg_rating": round(sum(v) / len(v), 2),
            "reviews_count": len(v),
        }
        for k, v in sorted(trend_buckets.items())
    ]

    return {
        "scope": scope,
        "total_battery_rescues": len(completed),
        "estimated_kwh_shared": total_kwh,
        "estimated_co2_kg_saved": estimated_co2_kg_saved,
        "trust_score": round(float(user.get("trust_score", 0.0)), 2),
        "total_reviews": int(user.get("total_reviews", 0)),
        "trust_rating_trend": trust_trend,
    }


# ---- Dashboard APIs ----

async def get_dashboard_summary(db: Any, user: Dict[str, Any]) -> Dict[str, Any]:
    uid = user["_id"]
    my_chargers = await db.chargers.find({"owner_id": uid}).to_list(length=200)
    available_chargers = sum(1 for c in my_chargers if c.get("status") == "available")

    completed_lent = await db.borrow_requests.count_documents({"lender_id": uid, "status": "completed"})
    completed_borrowed = await db.borrow_requests.count_documents({"borrower_id": uid, "status": "completed"})
    pending_incoming = await db.borrow_requests.count_documents({"lender_id": uid, "status": "pending"})
    pending_outgoing = await db.borrow_requests.count_documents({"borrower_id": uid, "status": "pending"})

    # Weekly activity (last 7 days)
    now = utc_now()
    seven_days_ago = now - timedelta(days=6)
    start_day = datetime(seven_days_ago.year, seven_days_ago.month, seven_days_ago.day, tzinfo=timezone.utc)
    recent_reqs = await db.borrow_requests.find(
        {
            "$or": [{"borrower_id": uid}, {"lender_id": uid}],
            "created_at": {"$gte": start_day},
        }
    ).to_list(length=500)

    daily_map: Dict[str, Dict[str, Any]] = {}
    for offset in range(7):
        d = start_day + timedelta(days=offset)
        key = d.strftime("%Y-%m-%d")
        daily_map[key] = {"day": d.strftime("%a"), "date": key, "borrowed": 0, "lent": 0, "total": 0}

    for r in recent_reqs:
        dt = ensure_utc(r.get("created_at"))
        if not dt:
            continue
        key = dt.strftime("%Y-%m-%d")
        if key in daily_map:
            daily_map[key]["total"] += 1
            if r.get("borrower_id") == uid:
                daily_map[key]["borrowed"] += 1
            if r.get("lender_id") == uid:
                daily_map[key]["lent"] += 1

    # Personal connector usage
    all_user_reqs = await db.borrow_requests.find(
        {"$or": [{"borrower_id": uid}, {"lender_id": uid}]}
    ).to_list(length=1000)
    conn_counter = Counter(r.get("needed_connector", "usb_c") for r in all_user_reqs)

    return {
        "active_role": "Lender & Borrower" if my_chargers else "Borrower",
        "total_listings": len(my_chargers),
        "available_listings": available_chargers,
        "battery_rescues": completed_lent,
        "times_borrowed": completed_borrowed,
        "pending_incoming": pending_incoming,
        "pending_outgoing": pending_outgoing,
        "trust_score": round(float(user.get("trust_score", 0.0)), 2),
        "total_reviews": int(user.get("total_reviews", 0)),
        "weekly_activity": list(daily_map.values()),
        "connector_breakdown": [
            {"connector": k, "count": v} for k, v in conn_counter.most_common(6)
        ],
        "primary_charger_id": str_id(my_chargers[0]["_id"]) if my_chargers else None,
        "primary_charger_status": my_chargers[0].get("status") if my_chargers else None,
        "primary_charger_title": my_chargers[0].get("title") if my_chargers else None,
    }


async def get_active_session(db: Any, user: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    uid = user["_id"]
    doc = await db.borrow_requests.find_one(
        {
            "$or": [{"borrower_id": uid}, {"lender_id": uid}],
            "status": {"$in": ["active", "approved"]},
        },
        sort=[("updated_at", -1)],
    )
    if not doc:
        return None
    items = await _hydrate_requests(db, [doc], str_id(uid))
    return items[0] if items else None


async def get_recent_activity(db: Any, user: Dict[str, Any], limit: int = 8) -> List[Dict[str, Any]]:
    uid = user["_id"]
    docs = (
        await db.borrow_requests.find({"$or": [{"borrower_id": uid}, {"lender_id": uid}]})
        .sort("updated_at", -1)
        .limit(limit)
        .to_list(length=limit)
    )
    return await _hydrate_requests(db, docs, str_id(uid))


async def get_personalized_insights(db: Any, user: Dict[str, Any]) -> List[Dict[str, str]]:
    uid = user["_id"]
    reqs = await db.borrow_requests.find(
        {"$or": [{"borrower_id": uid}, {"lender_id": uid}]}
    ).to_list(length=1000)

    if not reqs:
        return [
            {
                "type": "getting_started",
                "title": "Ready to power up",
                "message": "Discover nearby chargers on the Explore map or list a spare power bank to unlock personal sharing insights.",
            }
        ]

    insights: List[Dict[str, str]] = []
    conn_counts = Counter(r.get("needed_connector", "usb_c") for r in reqs)
    top_conn, top_cnt = conn_counts.most_common(1)[0]
    label = top_conn.upper().replace("_", "-")
    insights.append(
        {
            "type": "connector",
            "title": "Most Shared Connector",
            "message": f"{label} accounts for {top_cnt} of your {len(reqs)} recorded power-sharing requests.",
        }
    )

    hour_counts = Counter()
    for r in reqs:
        dt = ensure_utc(r.get("created_at"))
        if dt:
            hour_counts[dt.hour] += 1
    if hour_counts:
        peak_h, _ = hour_counts.most_common(1)[0]
        next_h = (peak_h + 1) % 24
        insights.append(
            {
                "type": "peak_hour",
                "title": "Peak Active Window",
                "message": f"Most of your activity happens around {peak_h:02d}:00–{next_h:02d}:00 UTC.",
            }
        )

    completed_lent = sum(1 for r in reqs if r.get("lender_id") == uid and r.get("status") == "completed")
    if completed_lent > 0:
        insights.append(
            {
                "type": "impact",
                "title": "Battery Rescue Streak",
                "message": f"You've rescued {completed_lent} {'device' if completed_lent == 1 else 'devices'} through peer-to-peer power sharing!",
            }
        )

    return insights
