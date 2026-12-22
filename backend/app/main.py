from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import analytics, auth, chargers, dashboard, geo, requests, reviews, users
from app.core.config import settings
from app.core.database import db_manager
from app.core.exceptions import register_exception_handlers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("rechargeme")


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
    await db_manager.connect()
    yield
    await db_manager.close()


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Platform-independent REST API powering the RechargeMe Smart Power Sharing "
            "web application and future React Native mobile app. All database access, "
            "2dsphere geospatial queries, handover PIN verification, and third-party "
            "geo/media/email integrations are centralized here."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    register_exception_handlers(application)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept"],
    )

    @application.get("/api/health", tags=["Health"])
    async def health_check() -> JSONResponse:
        db_ok = await db_manager.ping()
        payload: Dict[str, Any] = {
            "status": "ok" if db_ok else "degraded",
            "service": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
            "database": "connected" if db_ok else "disconnected",
            "integrations": {
                "geoapify": settings.geoapify_configured,
                "openrouteservice": settings.ors_configured,
                "cloudinary": settings.cloudinary_configured,
                "resend": settings.resend_configured,
            },
        }
        if not db_ok and db_manager.last_error:
            payload["database_message"] = db_manager.last_error
        return JSONResponse(status_code=200 if db_ok else 503, content=payload)

    api_prefix = "/api"
    application.include_router(auth.router, prefix=api_prefix)
    application.include_router(users.router, prefix=api_prefix)
    application.include_router(chargers.router, prefix=api_prefix)
    application.include_router(requests.router, prefix=api_prefix)
    application.include_router(reviews.router, prefix=api_prefix)
    application.include_router(geo.router, prefix=api_prefix)
    application.include_router(analytics.router, prefix=api_prefix)
    application.include_router(dashboard.router, prefix=api_prefix)

    return application


app = create_app()
