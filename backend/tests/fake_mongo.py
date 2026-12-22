"""In-memory async MongoDB test double supporting the exact PyMongo Async API surface used by RechargeMe.

When TEST_MONGODB_URI is set, pytest runs against a real isolated MongoDB test database instead.
"""
from __future__ import annotations

import copy
import re
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Tuple

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError

from app.utils.geo import haversine_km


def _normalize_dt(val: Any) -> Any:
    if isinstance(val, datetime):
        return val if val.tzinfo else val.replace(tzinfo=timezone.utc)
    return val


def _get_nested(doc: Dict[str, Any], key: str) -> Any:
    cur: Any = doc
    for part in key.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def _set_nested(doc: Dict[str, Any], key: str, value: Any) -> None:
    parts = key.split(".")
    cur = doc
    for part in parts[:-1]:
        if part not in cur or not isinstance(cur[part], dict):
            cur[part] = {}
        cur = cur[part]
    cur[parts[-1]] = value


def _match_condition(doc_val: Any, cond: Any) -> bool:
    if isinstance(cond, dict) and any(k.startswith("$") for k in cond):
        for op, target in cond.items():
            if op == "$in":
                if isinstance(doc_val, list):
                    if not any(v in target for v in doc_val):
                        return False
                elif doc_val not in target:
                    return False
            elif op == "$ne":
                if doc_val == target:
                    return False
            elif op == "$gte":
                if doc_val is None or _normalize_dt(doc_val) < _normalize_dt(target):
                    return False
            elif op == "$lte":
                if doc_val is None or _normalize_dt(doc_val) > _normalize_dt(target):
                    return False
            elif op == "$gt":
                if doc_val is None or _normalize_dt(doc_val) <= _normalize_dt(target):
                    return False
            elif op == "$lt":
                if doc_val is None or _normalize_dt(doc_val) >= _normalize_dt(target):
                    return False
            elif op == "$regex":
                flags = re.IGNORECASE if "i" in str(cond.get("$options", "")) else 0
                if not isinstance(doc_val, str) or not re.search(target, doc_val, flags):
                    return False
            elif op == "$options":
                continue
        return True

    if isinstance(doc_val, list):
        return cond in doc_val
    return _normalize_dt(doc_val) == _normalize_dt(cond)


def _matches(doc: Dict[str, Any], query: Optional[Dict[str, Any]]) -> bool:
    if not query:
        return True
    for k, v in query.items():
        if k == "$or":
            if not any(_matches(doc, sub) for sub in v):
                return False
        elif k == "$and":
            if not all(_matches(doc, sub) for sub in v):
                return False
        else:
            if not _match_condition(_get_nested(doc, k), v):
                return False
    return True


def _apply_update(doc: Dict[str, Any], update: Dict[str, Any]) -> None:
    if "$set" in update:
        for k, v in update["$set"].items():
            _set_nested(doc, k, copy.deepcopy(v))
    if "$inc" in update:
        for k, v in update["$inc"].items():
            cur = _get_nested(doc, k) or 0
            _set_nested(doc, k, cur + v)


class _InsertOneResult:
    def __init__(self, inserted_id: Any) -> None:
        self.inserted_id = inserted_id


class _UpdateResult:
    def __init__(self, matched: int, modified: int) -> None:
        self.matched_count = matched
        self.modified_count = modified


class _DeleteResult:
    def __init__(self, deleted: int) -> None:
        self.deleted_count = deleted


class FakeCursor:
    def __init__(self, docs: List[Dict[str, Any]]) -> None:
        self._docs = docs

    def sort(self, key: str, direction: int = ASCENDING) -> "FakeCursor":
        reverse = direction == DESCENDING or direction == -1
        self._docs.sort(
            key=lambda d: (_get_nested(d, key) is None, _normalize_dt(_get_nested(d, key)) or ""),
            reverse=reverse,
        )
        return self

    def limit(self, n: int) -> "FakeCursor":
        self._docs = self._docs[:n]
        return self

    async def to_list(self, length: Optional[int] = None) -> List[Dict[str, Any]]:
        res = self._docs if length is None else self._docs[:length]
        return [copy.deepcopy(d) for d in res]


class FakeCollection:
    def __init__(self, name: str) -> None:
        self.name = name
        self._docs: List[Dict[str, Any]] = []
        self._unique_indexes: List[List[str]] = []

    async def create_index(self, keys: List[Tuple[str, Any]], **kwargs: Any) -> str:
        if kwargs.get("unique"):
            self._unique_indexes.append([k for k, _ in keys])
        return kwargs.get("name", "idx")

    def _check_unique(self, doc: Dict[str, Any], exclude_id: Any = None) -> None:
        for fields in self._unique_indexes:
            vals = tuple(_get_nested(doc, f) for f in fields)
            for other in self._docs:
                if exclude_id is not None and other.get("_id") == exclude_id:
                    continue
                if tuple(_get_nested(other, f) for f in fields) == vals:
                    raise DuplicateKeyError(f"Duplicate key on {self.name}: {fields}")

    async def insert_one(self, doc: Dict[str, Any]) -> _InsertOneResult:
        new_doc = copy.deepcopy(doc)
        if "_id" not in new_doc:
            new_doc["_id"] = ObjectId()
        self._check_unique(new_doc)
        self._docs.append(new_doc)
        return _InsertOneResult(new_doc["_id"])

    async def find_one(
        self,
        query: Optional[Dict[str, Any]] = None,
        sort: Optional[List[Tuple[str, int]]] = None,
    ) -> Optional[Dict[str, Any]]:
        matches = [d for d in self._docs if _matches(d, query)]
        if not matches:
            return None
        if sort:
            for field, direction in reversed(sort):
                reverse = direction == DESCENDING or direction == -1
                matches.sort(
                    key=lambda d: (_get_nested(d, field) is None, _normalize_dt(_get_nested(d, field)) or ""),
                    reverse=reverse,
                )
        return copy.deepcopy(matches[0])

    def find(self, query: Optional[Dict[str, Any]] = None) -> FakeCursor:
        matches = [copy.deepcopy(d) for d in self._docs if _matches(d, query)]
        return FakeCursor(matches)

    async def count_documents(self, query: Optional[Dict[str, Any]] = None) -> int:
        return sum(1 for d in self._docs if _matches(d, query))

    async def update_one(self, query: Dict[str, Any], update: Dict[str, Any]) -> _UpdateResult:
        for doc in self._docs:
            if _matches(doc, query):
                candidate = copy.deepcopy(doc)
                _apply_update(candidate, update)
                self._check_unique(candidate, exclude_id=doc["_id"])
                doc.clear()
                doc.update(candidate)
                return _UpdateResult(1, 1)
        return _UpdateResult(0, 0)

    async def update_many(self, query: Dict[str, Any], update: Dict[str, Any]) -> _UpdateResult:
        matched = 0
        for doc in self._docs:
            if _matches(doc, query):
                _apply_update(doc, update)
                matched += 1
        return _UpdateResult(matched, matched)

    async def find_one_and_update(
        self,
        query: Dict[str, Any],
        update: Dict[str, Any],
        return_document: Any = False,
    ) -> Optional[Dict[str, Any]]:
        for doc in self._docs:
            if _matches(doc, query):
                before = copy.deepcopy(doc)
                candidate = copy.deepcopy(doc)
                _apply_update(candidate, update)
                self._check_unique(candidate, exclude_id=doc["_id"])
                doc.clear()
                doc.update(candidate)
                return copy.deepcopy(doc) if return_document else before
        return None

    async def delete_one(self, query: Dict[str, Any]) -> _DeleteResult:
        for idx, doc in enumerate(self._docs):
            if _matches(doc, query):
                del self._docs[idx]
                return _DeleteResult(1)
        return _DeleteResult(0)

    async def delete_many(self, query: Dict[str, Any]) -> _DeleteResult:
        before = len(self._docs)
        self._docs = [d for d in self._docs if not _matches(d, query)]
        return _DeleteResult(before - len(self._docs))

    async def aggregate(self, pipeline: List[Dict[str, Any]]) -> FakeCursor:
        docs = [copy.deepcopy(d) for d in self._docs]
        for stage in pipeline:
            if "$geoNear" in stage:
                cfg = stage["$geoNear"]
                near_lng, near_lat = cfg["near"]["coordinates"]
                max_m = float(cfg.get("maxDistance", 1e12))
                dist_field = cfg["distanceField"]
                extra_query = cfg.get("query") or {}
                enriched: List[Dict[str, Any]] = []
                for d in docs:
                    if not _matches(d, extra_query):
                        continue
                    loc = d.get("location")
                    if not loc or "coordinates" not in loc:
                        continue
                    lng, lat = loc["coordinates"]
                    dist_m = haversine_km(near_lat, near_lng, lat, lng) * 1000.0
                    if dist_m <= max_m:
                        d[dist_field] = dist_m
                        enriched.append(d)
                enriched.sort(key=lambda x: x[dist_field])
                docs = enriched
            elif "$match" in stage:
                docs = [d for d in docs if _matches(d, stage["$match"])]
            elif "$group" in stage:
                spec = stage["$group"]
                group_key_expr = spec["_id"]
                groups: Dict[Any, List[Dict[str, Any]]] = {}
                for d in docs:
                    gk = _get_nested(d, group_key_expr[1:]) if isinstance(group_key_expr, str) and group_key_expr.startswith("$") else group_key_expr
                    groups.setdefault(gk, []).append(d)
                out = []
                for gk, members in groups.items():
                    row: Dict[str, Any] = {"_id": gk}
                    for field, acc in spec.items():
                        if field == "_id":
                            continue
                        if "$avg" in acc:
                            fname = acc["$avg"][1:]
                            vals = [float(_get_nested(m, fname)) for m in members if _get_nested(m, fname) is not None]
                            row[field] = sum(vals) / len(vals) if vals else 0.0
                        elif "$sum" in acc:
                            val = acc["$sum"]
                            if val == 1:
                                row[field] = len(members)
                            elif isinstance(val, str) and val.startswith("$"):
                                fname = val[1:]
                                row[field] = sum(float(_get_nested(m, fname) or 0) for m in members)
                    out.append(row)
                docs = out
            elif "$limit" in stage:
                docs = docs[: int(stage["$limit"])]
        return FakeCursor(docs)


class FakeDatabase:
    def __init__(self) -> None:
        self._collections: Dict[str, FakeCollection] = {}

    def __getattr__(self, name: str) -> FakeCollection:
        if name.startswith("_"):
            raise AttributeError(name)
        if name not in self._collections:
            self._collections[name] = FakeCollection(name)
        return self._collections[name]
