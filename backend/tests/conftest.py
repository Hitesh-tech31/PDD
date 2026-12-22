from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import AsyncIterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import settings
from app.core.database import db_manager
from app.core.rate_limit import rate_limiter
from app.main import app
from tests.fake_mongo import FakeDatabase


@pytest_asyncio.fixture()
async def test_db():
    """Provide an isolated database per test (real MongoDB when TEST_MONGODB_URI is set)."""
    test_uri = os.environ.get("TEST_MONGODB_URI", "").strip()
    rate_limiter.reset()
    original_rate_limit = settings.RATE_LIMIT_ENABLED
    settings.RATE_LIMIT_ENABLED = False

    if test_uri:
        import certifi
        from pymongo import AsyncMongoClient

        kwargs = {"tlsCAFile": certifi.where()} if test_uri.startswith("mongodb+srv://") else {}
        client = AsyncMongoClient(test_uri, **kwargs)
        db_name = f"rechargeme_test_{os.getpid()}"
        db = client[db_name]
        await db_manager.ensure_indexes(db)
        db_manager.set_database_override(db)
        try:
            yield db
        finally:
            await client.drop_database(db_name)
            await client.close()
            db_manager.set_database_override(None)
            settings.RATE_LIMIT_ENABLED = original_rate_limit
    else:
        db = FakeDatabase()
        await db_manager.ensure_indexes(db)
        db_manager.set_database_override(db)
        try:
            yield db
        finally:
            db_manager.set_database_override(None)
            settings.RATE_LIMIT_ENABLED = original_rate_limit


@pytest_asyncio.fixture()
async def client(test_db) -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
