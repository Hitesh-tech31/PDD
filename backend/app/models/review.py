from __future__ import annotations

from typing import Any, Dict, List, Optional

from bson import ObjectId

from app.utils.mongo import str_id, utc_now


def build_review_doc(
    *,
    request_id: ObjectId,
    reviewer_id: ObjectId,
    reviewee_id: ObjectId,
    rating: int,
    tags: List[str],
    comment: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "request_id": request_id,
        "reviewer_id": reviewer_id,
        "reviewee_id": reviewee_id,
        "rating": int(rating),
        "tags": list(dict.fromkeys(tags)),
        "comment": comment.strip() if comment else None,
        "created_at": utc_now(),
    }


def serialize_review(
    doc: Dict[str, Any],
    *,
    reviewer: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    return {
        "id": str_id(doc["_id"]),
        "request_id": str_id(doc["request_id"]),
        "reviewer_id": str_id(doc["reviewer_id"]),
        "reviewee_id": str_id(doc["reviewee_id"]),
        "reviewer": (
            {
                "id": str_id(reviewer["_id"]),
                "name": reviewer["name"],
                "profile_image": reviewer.get("profile_image"),
                "venue_type": reviewer.get("venue_type", "individual"),
            }
            if reviewer
            else None
        ),
        "rating": int(doc["rating"]),
        "tags": doc.get("tags", []),
        "comment": doc.get("comment"),
        "created_at": doc.get("created_at"),
    }
