import os
from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import EmailStr, Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(ROOT / "backend/.env", ROOT / ".env", ROOT / ".env.local"),
        extra="ignore",
        hide_input_in_errors=True,
    )
    database_url_unpooled: SecretStr = SecretStr("")
    neon_auth_base_url: str = ""
    demo_email: EmailStr | None = None
    demo_public_password: SecretStr | None = Field(default=None, min_length=10, max_length=128)
    demo_neon_password: SecretStr | None = Field(default=None, min_length=24, max_length=128)
    neon_ai_gateway_base_url: str = ""
    neon_ai_gateway_token: SecretStr = SecretStr("")
    neon_realtime_url: str = ""
    neon_realtime_secret: SecretStr = SecretStr("")
    neon_branch_id: str = ""
    neon_function_host_suffix: str = ""
    database_url: SecretStr
    secret_key: SecretStr = Field(min_length=32)
    ai_provider: Literal["gemini", "neon_ai_gateway"] = "gemini"
    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: str = ""
    gemini_max_output_tokens: int = Field(4096, ge=512, le=16384)
    gemini_thinking_level: Literal["", "minimal", "low", "medium", "high"] = ""
    environment: Literal["development", "test", "production"] = "development"
    access_token_expire_minutes: int = Field(30, ge=1, le=60)
    refresh_token_expire_days: int = Field(7, ge=1, le=30)
    frontend_url: str = "http://localhost:5173"
    allowed_origins: str = ""
    max_request_length: int = Field(15000, ge=20, le=50000)
    daily_quota: int = Field(20, ge=1)
    demo_daily_quota: int = Field(20, ge=1)
    cooldown_seconds: int = Field(10, ge=0)
    demo_cooldown_seconds: int = Field(0, ge=0)
    gemini_timeout_seconds: int = Field(30, ge=1, le=90)

    @property
    def origins(self) -> list[str]:
        extras = [o.strip().rstrip("/") for o in self.allowed_origins.split(",") if o.strip()]
        return list(dict.fromkeys([self.frontend_url, *extras]))

    @model_validator(mode="after")
    def validate_config(self):
        if self.demo_email:
            self.demo_email = self.demo_email.lower()
            if not self.demo_public_password:
                raise ValueError("Configure the public demo password")
            if self.demo_public_password in (
                self.secret_key,
                self.neon_realtime_secret,
                self.neon_ai_gateway_token,
                self.gemini_api_key,
                self.database_url,
                self.database_url_unpooled,
            ):
                raise ValueError("The public demo password must be independent of server secrets")
            if self.neon_auth_base_url and (
                not self.demo_neon_password or self.demo_neon_password == self.demo_public_password
            ):
                raise ValueError("Use a separate private Neon Auth password for the demo")
        for field in ("database_url", "database_url_unpooled"):
            value = getattr(self, field).get_secret_value()
            if value.startswith(("postgresql://", "postgres://")):
                setattr(self, field, SecretStr("postgresql+psycopg://" + value.split("://", 1)[1]))
        if self.ai_provider == "neon_ai_gateway":
            if not self.neon_ai_gateway_base_url.strip():
                raise ValueError("Missing NEON_AI_GATEWAY_BASE_URL for neon_ai_gateway provider")
            if not self.neon_ai_gateway_token.get_secret_value().strip():
                raise ValueError("Missing NEON_AI_GATEWAY_TOKEN for neon_ai_gateway provider")
            self.gemini_model = self.gemini_model.strip() or "gemini-3-5-flash"
        else:
            # Direct Google Gemini API is the active default; never auto-route to paid gateways.
            self.gemini_model = self.gemini_model.strip() or "gemini-3.5-flash-lite"
        db = make_url(self.database_url.get_secret_value())
        if db.drivername != "postgresql+psycopg" or not db.database:
            raise ValueError("Use a postgresql+psycopg URL with a database name")
        self.frontend_url = self.frontend_url.rstrip("/")
        for origin in self.origins:
            url = urlsplit(origin)
            if (
                not url.hostname
                or url.scheme not in ("http", "https")
                or url.path
                or url.query
                or url.fragment
            ):
                raise ValueError("FRONTEND_URL and ALLOWED_ORIGINS must be single origins")
            if self.environment == "production" and url.scheme != "https":
                raise ValueError("Production requires HTTPS origins")
        if self.environment == "production":
            if db.query.get("sslmode") not in ("require", "verify-ca", "verify-full"):
                raise ValueError("Production requires PostgreSQL SSL and an HTTPS frontend")
            if not self.gemini_model.strip():
                raise ValueError("GEMINI_MODEL is required in production")
            if self.ai_provider == "gemini" and not self.gemini_api_key.get_secret_value().strip():
                raise ValueError("GEMINI_API_KEY is required in production for direct Gemini")
            if self.ai_provider == "neon_ai_gateway" and (
                not self.neon_ai_gateway_base_url.strip()
                or not self.neon_ai_gateway_token.get_secret_value().strip()
            ):
                raise ValueError("Neon AI Gateway credentials are required when selected")
        return self


@lru_cache
def settings() -> Settings:
    if os.getenv("ENVIRONMENT") == "test":
        return Settings(_env_file=None)
    return Settings()
