"""Playwright-only entry point. Requires an isolated test DB. Never import in production."""

from fastapi import HTTPException
from sqlalchemy.engine import make_url

from app.core.config import settings
from app.database.session import engine
from app.services import gemini_service

from . import url
from .conftest import Config, app, command
from .test_evidence import BAKERY, fixture

if settings().environment != "test" or engine.url != make_url(url):
    raise RuntimeError("The browser test database has not been isolated.")
command.upgrade(Config("alembic.ini"), "head")


def bakery_only(source):
    if source != BAKERY:
        raise HTTPException(422, "This test server accepts only the bakery fixture.")
    return fixture()


gemini_service.generate = bakery_only
__all__ = ["app"]
