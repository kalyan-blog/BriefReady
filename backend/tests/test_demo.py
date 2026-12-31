import secrets
from datetime import timedelta

import pytest
from pydantic import SecretStr
from sqlalchemy import select

from app.core.config import settings
from app.database.base import now
from app.database.session import SessionLocal
from app.models import LoginSession, Project, User
from app.services import demo, gemini_service

from .conftest import signup


def configure(monkeypatch, email):
    monkeypatch.setattr(settings(), "demo_email", email)
    monkeypatch.setattr(settings(), "demo_public_password", SecretStr(secrets.token_urlsafe(16)))


@pytest.fixture
def credentials(client, monkeypatch):
    configure(monkeypatch, secrets.token_hex(8) + "@example.com")
    assert client.get("auth/demo").json() is None
    with SessionLocal() as db:
        demo.setup(db)
        demo.setup(db)
    response = client.get("auth/demo")
    assert set(response.json()) == {"email", "password"}
    assert response.headers["cache-control"] == "no-store"
    return response.json()


def test_never_convert_an_existing_account(client, monkeypatch):
    original = signup(client)
    configure(monkeypatch, original["email"])
    with SessionLocal() as db, pytest.raises(RuntimeError, match="another account"):
        demo.setup(db)
    assert client.get("auth/demo").json() is None
    assert client.get("auth/me").json()["is_demo"] is False


def test_demo_restrictions_and_cleanup(client, credentials):
    assert client.post("auth/register", json=dict(credentials, name="Other")).status_code == 409
    assert client.post("auth/login", json=dict(credentials, password="wrong")).status_code == 401
    assert client.get("projects").status_code == 401
    assert client.post("auth/login", json=credentials).json()["is_demo"]
    me = client.get("auth/me").json()
    assert me["email"] == credentials["email"] and "password_hash" not in me
    assert client.put("auth/me", json=dict(me, name="Other")).status_code == 403
    assert (
        client.post(
            "auth/password",
            json={
                "current_password": credentials["password"],
                "new_password": secrets.token_urlsafe(15),
            },
        ).status_code
        == 403
    )
    assert (
        client.post(
            "analyze", json={"original_request": "Build a video shop with a cart."}
        ).status_code
        == 403
    )
    assert client.get("usage").json()["attempts"] == 0
    project = client.get("projects").json()[0]
    assert client.post("auth/refresh").status_code == 204
    cookies = dict(client.cookies)
    assert client.post("auth/logout").status_code == 204
    client.cookies.update(cookies)
    assert client.get("auth/me").status_code == client.post("auth/refresh").status_code == 401
    with SessionLocal() as db:
        assert not db.get(Project, project["id"])
        assert demo.principal(db)


def test_sample_workflow_is_per_visit(client, credentials, monkeypatch):
    monkeypatch.setattr(gemini_service, "generate", lambda _: pytest.fail("demo used live AI"))
    assert client.post("auth/login", json=credentials).is_success
    sample = client.get("samples").json()[1]
    approval = client.post("analyze", json={"original_request": sample["source"]}).json()
    assert approval["preview"]["brief"]["budget"] == "To be confirmed"
    assert {r["status"] for r in approval["preview"]["requirements"]} == {
        "MISSING",
        "UNCLEAR",
        "CONFIRMED",
    }
    body = dict(approval, title="Event")
    result = client.post("projects", json=body)
    assert result.status_code == 201
    assert client.post("projects", json=body).status_code == 409
    saved = result.json()
    path = "projects/" + saved["id"]
    assert client.put(path, json={"revision": 1, "title": "Second edition"}).status_code == 200
    assert client.post(path + "/reanalyze", json={"revision": 2}).status_code == 200
    assert client.get(path).json()["title"] == "Second edition"
    cookies = dict(client.cookies)
    client.cookies.clear()
    assert client.post("auth/login", json=credentials).is_success
    assert len(client.get("projects").json()) == 1
    assert client.get(path).status_code == 404
    assert client.delete(path).status_code == 404
    assert client.post("auth/logout").is_success
    signup(client)
    assert client.get(path).status_code == 404
    client.cookies.clear()
    client.cookies.update(cookies)
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404
    assert client.post("auth/logout").is_success


def test_prune_only_expired_visitors(client, credentials):
    assert client.post("auth/login", json=credentials).is_success
    project = client.get("projects").json()[0]["id"]
    with SessionLocal() as db:
        user = db.get(User, db.get(Project, project).user_id)
        session = db.scalar(select(LoginSession).where(LoginSession.user_id == user.id))
        assert timedelta(minutes=119) < session.expires_at - now() <= demo.LIFETIME
        user.created_at = now() - demo.LIFETIME - timedelta(seconds=1)
        demo.prune(db)
        db.commit()
        db.expire_all()
        assert not db.get(Project, project)
        assert demo.principal(db)


def test_unauthorized_and_invalid_inputs(client):
    for path in ["projects", "auth/me", "project-feed", "samples", "usage"]:
        assert client.get(path).status_code == 401
    assert client.post("auth/refresh").status_code == 401
    assert client.post("auth/logout", headers={"X-BriefReady": "0"}).status_code == 403
    original = signup(client)
    assert client.post("auth/register", json=original).status_code == 409
    assert client.get("projects/not-a-uuid").status_code == 422
    assert client.post("analyze", json={"original_request": "x" * 15001}).status_code == 422
    assert (
        client.post("auth/login", json={"email": "invalid", "password": "secret"}).status_code
        == 422
    )
    assert client.get("samples").json() == []
    assert client.get("project-feed").json() == {"enabled": False}
