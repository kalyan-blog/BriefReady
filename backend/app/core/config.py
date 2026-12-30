from functools import lru_cache
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    database_url: SecretStr
    secret_key: SecretStr = Field(min_length=32)
    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: str = ""
    environment: Literal["development", "test", "production"] = "development"
    access_token_expire_minutes: int = Field(30, ge=1, le=60)
    refresh_token_expire_days: int = Field(7, ge=1, le=30)
    frontend_url: str = "http://localhost:5173"
    max_request_length: int = Field(15000, ge=20, le=50000)
    daily_quota: int = Field(30, ge=1)
    cooldown_seconds: int = Field(10, ge=0)
    gemini_timeout_seconds: int = Field(30, ge=1, le=90)

    @model_validator(mode="after")
    def validate_config(self):
        db = make_url(self.database_url.get_secret_value())
        if db.drivername != "postgresql+psycopg" or not db.database:
            raise ValueError("Use a postgresql+psycopg URL with a database name")
        self.frontend_url = self.frontend_url.rstrip("/")
        url = urlsplit(self.frontend_url)
        if (
            not url.hostname
            or url.scheme not in ("http", "https")
            or url.path
            or url.query
            or url.fragment
        ):
            raise ValueError("FRONTEND_URL must be a single origin")
        if self.environment == "production":
            if (
                db.query.get("sslmode") not in ("require", "verify-ca", "verify-full")
                or url.scheme != "https"
            ):
                raise ValueError("Production requires PostgreSQL SSL and an HTTPS frontend")
            if not self.gemini_model.strip() or not self.gemini_api_key.get_secret_value().strip():
                raise ValueError("Gemini credentials and model are required in production")
        return self


@lru_cache
def settings() -> Settings:
    return Settings()
