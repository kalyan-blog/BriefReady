"""Configure the test database before any tests import application modules."""

import os
import secrets

from sqlalchemy.engine import make_url

url = os.getenv("TEST_DATABASE_URL", "")
if not url or not (make_url(url).database or "").endswith("_test"):
    raise RuntimeError("Set TEST_DATABASE_URL to a dedicated PostgreSQL database ending in _test.")
os.environ.update(
    DATABASE_URL=url,
    SECRET_KEY=secrets.token_hex(32),
    ENVIRONMENT="test",
    FRONTEND_URL="http://localhost:5173",
    COOLDOWN_SECONDS="0",
    GEMINI_API_KEY="",
    GEMINI_MODEL="fixture-model",
)
