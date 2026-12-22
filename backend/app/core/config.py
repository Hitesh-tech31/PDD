from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded strictly from environment variables / .env."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Core
    APP_NAME: str = "RechargeMe API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"  # development | staging | production

    # MongoDB Atlas
    MONGODB_URI: str = ""
    DATABASE_NAME: str = "recharge_me_db"
    MONGODB_CONNECT_TIMEOUT_MS: int = 8000
    MONGODB_SERVER_SELECTION_TIMEOUT_MS: int = 8000

    # JWT
    JWT_SECRET_KEY: str = "dev-insecure-change-me-in-production-min-32-chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30

    # CORS
    FRONTEND_URL: str = "http://localhost:5173"
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # External APIs (backend proxy only)
    GEOAPIFY_API_KEY: str = ""
    OPENROUTESERVICE_API_KEY: str = ""

    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    RESEND_API_KEY: str = ""
    RESEND_FROM_EMAIL: str = "RechargeMe <onboarding@resend.dev>"

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    AUTH_RATE_LIMIT_PER_MINUTE: int = Field(default=20, ge=1)
    REQUEST_RATE_LIMIT_PER_MINUTE: int = Field(default=30, ge=1)

    @property
    def cors_origins(self) -> List[str]:
        raw = [o.strip().rstrip("/") for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]
        frontend = self.FRONTEND_URL.strip().rstrip("/")
        if frontend and frontend not in raw:
            raw.append(frontend)
        return raw

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

    @property
    def mongodb_configured(self) -> bool:
        uri = self.MONGODB_URI.strip()
        return bool(uri) and "REPLACE_WITH_YOUR_CLUSTER_HOST" not in uri and "<cluster-host>" not in uri

    @property
    def geoapify_configured(self) -> bool:
        return bool(self.GEOAPIFY_API_KEY.strip())

    @property
    def ors_configured(self) -> bool:
        return bool(self.OPENROUTESERVICE_API_KEY.strip())

    @property
    def cloudinary_configured(self) -> bool:
        return bool(
            self.CLOUDINARY_CLOUD_NAME.strip()
            and self.CLOUDINARY_API_KEY.strip()
            and self.CLOUDINARY_API_SECRET.strip()
        )

    @property
    def resend_configured(self) -> bool:
        return bool(self.RESEND_API_KEY.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
