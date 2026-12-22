from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.utils.constants import REVIEW_TAGS


class ReviewCreateRequest(BaseModel):
    request_id: str = Field(..., min_length=12, max_length=64)
    rating: int = Field(..., ge=1, le=5)
    tags: List[str] = Field(default_factory=list, max_length=5)
    comment: Optional[str] = Field(default=None, max_length=500)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: List[str]) -> List[str]:
        allowed = set(REVIEW_TAGS)
        invalid = [t for t in v if t not in allowed]
        if invalid:
            raise ValueError(f"Unsupported review tags: {', '.join(invalid)}")
        return list(dict.fromkeys(v))


class ReviewerSummary(BaseModel):
    id: str
    name: str
    profile_image: Optional[str] = None
    venue_type: str = "individual"


class ReviewResponse(BaseModel):
    id: str
    request_id: str
    reviewer_id: str
    reviewee_id: str
    reviewer: Optional[ReviewerSummary] = None
    rating: int
    tags: List[str]
    comment: Optional[str] = None
    created_at: Optional[datetime] = None
