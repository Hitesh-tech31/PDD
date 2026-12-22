from __future__ import annotations

import logging
from typing import Any, Optional

import certifi
from pymongo import ASCENDING, DESCENDING, GEOSPHERE, AsyncMongoClient
from pymongo.errors import PyMongoError

from app.core.config import settings

logger = logging.getLogger("rechargeme.database")


class DatabaseManager:
    """Centralized async MongoDB connection and index manager (PyMongo Async API)."""

    def __init__(self) -> None:
        self.client: Optional[AsyncMongoClient] = None
        self.db: Optional[Any] = None
        self._last_error: Optional[str] = None
        self._override_db: Optional[Any] = None

    def set_database_override(self, db: Optional[Any]) -> None:
        """Allow automated tests to inject an isolated database handle."""
        self._override_db = db
        if db is not None:
            self._last_error = None

    @property
    def active_db(self) -> Optional[Any]:
        return self._override_db if self._override_db is not None else self.db

    @property
    def is_connected(self) -> bool:
        return self.active_db is not None

    @property
    def last_error(self) -> Optional[str]:
        return self._last_error

    async def connect(self) -> bool:
        """Initialize the AsyncMongoClient, verify connectivity, and create indexes."""
        if self._override_db is not None:
            return True

        if not settings.mongodb_configured:
            self._last_error = (
                "MONGODB_URI is not configured yet. Update backend/.env with your "
                "MongoDB Atlas connection string."
            )
            logger.warning(self._last_error)
            return False

        uri = settings.MONGODB_URI.strip()
        kwargs: dict[str, Any] = {
            "connectTimeoutMS": settings.MONGODB_CONNECT_TIMEOUT_MS,
            "serverSelectionTimeoutMS": settings.MONGODB_SERVER_SELECTION_TIMEOUT_MS,
            "retryWrites": True,
        }
        if uri.startswith("mongodb+srv://") or "tls=true" in uri.lower() or "ssl=true" in uri.lower():
            kwargs["tlsCAFile"] = certifi.where()

        try:
            client = AsyncMongoClient(uri, **kwargs)
            await client.admin.command("ping")
            self.client = client
            self.db = client[settings.DATABASE_NAME]
            self._last_error = None
            await self.ensure_indexes(self.db)
            logger.info("Connected to MongoDB database '%s' and verified indexes.", settings.DATABASE_NAME)
            return True
        except Exception as exc:
            self.client = None
            self.db = None
            self._last_error = f"MongoDB connection failed: {type(exc).__name__}"
            logger.error("Failed to connect to MongoDB Atlas: %s", type(exc).__name__)
            return False

    async def ensure_indexes(self, db: Any) -> None:
        """Create required unique, geospatial (2dsphere), compound, and TTL indexes."""
        # users
        await db.users.create_index([("email", ASCENDING)], unique=True, name="uq_users_email")

        # chargers
        await db.chargers.create_index([("location", GEOSPHERE)], name="geo_chargers_location")
        await db.chargers.create_index(
            [("owner_id", ASCENDING), ("status", ASCENDING)], name="idx_chargers_owner_status"
        )
        await db.chargers.create_index([("status", ASCENDING)], name="idx_chargers_status")
        await db.chargers.create_index([("device_type", ASCENDING)], name="idx_chargers_device_type")
        await db.chargers.create_index([("connector_types", ASCENDING)], name="idx_chargers_connectors")
        await db.chargers.create_index([("wattage", ASCENDING)], name="idx_chargers_wattage")
        await db.chargers.create_index([("sharing_type", ASCENDING)], name="idx_chargers_sharing_type")

        # borrow_requests
        await db.borrow_requests.create_index([("borrower_id", ASCENDING)], name="idx_req_borrower")
        await db.borrow_requests.create_index([("lender_id", ASCENDING)], name="idx_req_lender")
        await db.borrow_requests.create_index([("charger_id", ASCENDING)], name="idx_req_charger")
        await db.borrow_requests.create_index([("status", ASCENDING)], name="idx_req_status")
        await db.borrow_requests.create_index(
            [("charger_id", ASCENDING), ("status", ASCENDING)], name="idx_req_charger_status"
        )
        await db.borrow_requests.create_index(
            [("borrower_id", ASCENDING), ("created_at", DESCENDING)], name="idx_req_borrower_created"
        )
        await db.borrow_requests.create_index(
            [("lender_id", ASCENDING), ("created_at", DESCENDING)], name="idx_req_lender_created"
        )

        # reviews
        await db.reviews.create_index([("reviewee_id", ASCENDING)], name="idx_reviews_reviewee")
        await db.reviews.create_index(
            [("request_id", ASCENDING), ("reviewer_id", ASCENDING)],
            unique=True,
            name="uq_reviews_request_reviewer",
        )

        # refresh_tokens (TTL index auto-removes expired docs)
        await db.refresh_tokens.create_index(
            [("token_hash", ASCENDING)], unique=True, name="uq_refresh_token_hash"
        )
        await db.refresh_tokens.create_index([("user_id", ASCENDING)], name="idx_refresh_user")
        await db.refresh_tokens.create_index(
            [("expires_at", ASCENDING)], expireAfterSeconds=0, name="ttl_refresh_expires"
        )

        # password_reset_tokens (TTL index)
        await db.password_reset_tokens.create_index(
            [("token_hash", ASCENDING)], unique=True, name="uq_reset_token_hash"
        )
        await db.password_reset_tokens.create_index(
            [("expires_at", ASCENDING)], expireAfterSeconds=0, name="ttl_reset_expires"
        )

    async def ping(self) -> bool:
        if self._override_db is not None:
            return True
        if self.client is None:
            return False
        try:
            await self.client.admin.command("ping")
            return True
        except PyMongoError:
            return False

    async def close(self) -> None:
        if self.client is not None:
            await self.client.close()
            self.client = None
            self.db = None
            logger.info("Closed MongoDB connection.")


db_manager = DatabaseManager()
