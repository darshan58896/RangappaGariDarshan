"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Immutable application settings."""

    app_name: str = "Event Ticket Booking System API"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./event_booking.db")
    secret_key: str = os.getenv("JWT_SECRET_KEY", "dev-secret-key-change-in-production-32chars!")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    admin_email: str = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@eventhub.local")
    admin_password: str = os.getenv("DEFAULT_ADMIN_PASSWORD", "Admin@123")
    admin_name: str = os.getenv("DEFAULT_ADMIN_NAME", "EventHub Admin")


settings = Settings()
