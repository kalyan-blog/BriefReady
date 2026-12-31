import secrets

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient

from alembic import command
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def migrate():
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture
def client():
    with TestClient(
        app, base_url="http://localhost:8000/api/v1/", headers={"X-BriefReady": "1"}
    ) as client:
        yield client


def signup(client):
    user = {
        "name": "Alex",
        "email": f"{secrets.token_hex(8)}@example.com",
        "password": secrets.token_urlsafe(14),
    }
    assert client.post("auth/register", json=user).status_code == 201
    return user


@pytest.fixture
def account(client):
    return signup(client)
