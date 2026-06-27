"""
SentinelAI Backend — Core Configuration

Loads and validates all environment variables using pydantic-settings.
"""

# pyrefly: ignore [missing-import]
from pydantic_settings import BaseSettings, SettingsConfigDict
# pyrefly: ignore [missing-import]
from pydantic import Field
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "SentinelAI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./sentinelai.db",
        description="Async SQLite connection string",
    )
    DATABASE_URL_SYNC: str = Field(
        default="sqlite:///./sentinelai.db",
        description="Sync SQLite connection string",
    )

    # JWT Authentication
    JWT_SECRET: str = Field(
        default="change_this_to_a_random_secret_key_at_least_32_chars",
        description="Secret key for JWT signing",
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440  # 24 hours

    # Fireworks AI
    FIREWORKS_API_KEY: str = Field(
        default="",
        description="Fireworks AI API key",
    )
    FIREWORKS_MODEL: str = Field(
        default="accounts/fireworks/models/llama-v3p1-70b-instruct",
        description="Default Fireworks AI model",
    )

    # File Storage
    UPLOAD_DIR: str = "./uploads"
    EXPORT_DIR: str = "./exports"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


# Singleton settings instance
settings = Settings()
