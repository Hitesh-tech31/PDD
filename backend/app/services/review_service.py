from __future__ import annotations

from typing import Any, Dict, List

from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.models.review import build_review_doc, serialize_review
from app.schemas.review import ReviewCreateRequest
from app.utils.mongo import parse_object_id, str_id, utc_now


async def _recalculate_trust_score(db: Any, reviewee_id: ObjectId) -> None:
    pipeline = [
        {"$match": {"reviewee_id": reviewee_id}},
        {
            "$group": {
                "_id": "$reviewee_id",
                "avg_rating": {"$avg": "$rating"},
                "count": {"$sum": 1},
            }
        },
    ]
    cursor = await db.reviews.aggregate(pipeline)
    rows = await cursor.to_list(length=1)
    if rows:
        avg_score = round(float(rows[0]["avg_rating"]), 2)
        total = int(rows[0]["count"])
    else:
        avg_score = 0.0
        total = 0

    await db.users.update_one(
        {"_id": reviewee_id},
        {"$set": {"trust_score": avg_score, "total_reviews": total, "updated_at": utc_now()}},
    )


async def create_review(db: Any, reviewer: Dict[str, Any], payload: ReviewCreateRequest) -> Dict[str, Any]:
    rid = parse_object_id(payload.request_id, "request_id")
    req_doc = await db.borrow_requests.find_one({"_id": rid})
    if not req_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if req_doc.get("status") != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reviews can only be submitted after a session is completed.",
        )

    if reviewer["_id"] == req_doc["borrower_id"]:
        reviewee_id = req_doc["lender_id"]
    elif reviewer["_id"] == req_doc["lender_id"]:
        reviewee_id = req_doc["borrower_id"]
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only session participants can submit a review.",
        )

    existing = await db.reviews.find_one({"request_id": rid, "reviewer_id": reviewer["_id"]})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already reviewed this session.",
        )

    review_doc = build_review_doc(
        request_id=rid,
        reviewer_id=reviewer["_id"],
        reviewee_id=reviewee_id,
        rating=payload.rating,
        tags=payload.tags,
        comment=payload.comment,
    )
    try:
        res = await db.reviews.insert_one(review_doc)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already reviewed this session.",
        )
    review_doc["_id"] = res.inserted_id
    await _recalculate_trust_score(db, reviewee_id)
    return serialize_review(review_doc, reviewer=reviewer)


async def _hydrate_reviews(db: Any, docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not docs:
        return []
    reviewer_ids = list({d["reviewer_id"] for d in docs})
    reviewers = await db.users.find({"_id": {"$in": reviewer_ids}}).to_list(length=len(reviewer_ids))
    rmap = {str_id(u["_id"]): u for u in reviewers}
    return [serialize_review(d, reviewer=rmap.get(str_id(d["reviewer_id"]))) for d in docs]


async def get_reviews_for_user(db: Any, user_id: str) -> Dict[str, Any]:
    uid = parse_object_id(user_id, "user_id")
    user = await db.users.find_one({"_id": uid})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    docs = await db.reviews.find({"reviewee_id": uid}).sort("created_at", -1).to_list(length=200)
    items = await _hydrate_reviews(db, docs)

    distribution = {str(star): 0 for star in range(1, 6)}
    tag_counts: Dict[str, int] = {}
    for d in docs:
        distribution[str(int(d["rating"]))] += 1
        for tag in d.get("tags", []):
            tag_counts[tag] = tag_counts.get(tag, 0) + 1

    return {
        "user_id": user_id,
        "trust_score": round(float(user.get("trust_score", 0.0)), 2),
        "total_reviews": int(user.get("total_reviews", len(docs))),
        "rating_distribution": distribution,
        "top_tags": sorted(
            [{"tag": k, "count": v} for k, v in tag_counts.items()],
            key=lambda x: x["count"],
            reverse=True,
        ),
        "reviews": items,
    }


async def get_reviews_for_request(
    db: Any,
    request_id: str,
    viewer: Dict[str, Any],
) -> List[Dict[str, Any]]:
    rid = parse_object_id(request_id, "request_id")
    req_doc = await db.borrow_requests.find_one({"_id": rid})
    if not req_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow request not found.")
    if viewer["_id"] not in (req_doc["borrower_id"], req_doc["lender_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only session participants can view reviews for this request.",
        )

    docs = await db.reviews.find({"request_id": rid}).sort("created_at", -1).to_list(length=10)
    return await _hydrate_reviews(db, docs)
