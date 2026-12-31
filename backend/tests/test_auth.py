import secrets

from app.core.config import settings

from .conftest import signup


def test_auth(client):
    assert client.get("health").is_success
    assert client.get("auth/me").status_code == 401
    assert (
        client.post("auth/login", headers={"Origin": "https://other.example"}, json={}).status_code
        == 403
    )
    user = signup(client)
    assert client.get("auth/me").json()["email"] == user["email"]
    first = dict(client.cookies)
    response = client.post("auth/refresh")
    assert response.status_code == 204 and "HttpOnly" in response.headers["set-cookie"]
    current = dict(client.cookies)
    assert first["br_refresh"] != current["br_refresh"]
    client.cookies.clear()
    client.cookies.update(first)
    assert client.post("auth/refresh").status_code == 401
    client.cookies.clear()
    client.cookies.update(current)
    assert client.post("auth/logout").status_code == 204
    client.cookies.update(current)
    assert client.get("auth/me").status_code == 401
    assert client.post("auth/refresh").status_code == 401
    client.cookies.clear()
    assert client.post("auth/login", json=user).status_code == 200
    assert client.post("auth/forgot-password", json=user).status_code == 501
    assert client.post(
        "auth/password",
        json={"current_password": user["password"], "new_password": secrets.token_urlsafe(20)},
    ).is_success
    assert client.post("auth/login", json=user).status_code == 401


def test_production_cookies(client, monkeypatch):
    monkeypatch.setattr(settings(), "environment", "production")
    user = signup(client)
    response = client.post("auth/login", json=user)
    cookies = response.headers.get_list("set-cookie")
    assert len(cookies) == 2
    for value in cookies:
        assert "Secure" in value and "HttpOnly" in value
        assert "SameSite=lax" in value and "Path=/api/v1" in value
    assert client.get("auth/me").status_code == 401  # No secure cookies over HTTP.
    assert client.get("https://localhost:8000/api/v1/auth/me").is_success


def test_existing_local_user_after_neon_is_enabled(client, monkeypatch):
    from unittest.mock import Mock

    user = signup(client)
    assert client.post("auth/logout").status_code == 204
    provider = Mock(side_effect=AssertionError("Local credentials must stay local"))
    monkeypatch.setattr(settings(), "neon_auth_base_url", "https://auth.example.com/neondb/auth")
    monkeypatch.setattr("app.api.routes.auth.identity", provider)
    assert client.post("auth/register", json=user).status_code == 409
    assert client.post("auth/login", json={**user, "password": "wrong"}).status_code == 401
    assert client.post("auth/login", json=user).status_code == 200
    assert client.get("auth/me").json()["email"] == user["email"]
    assert provider.call_count == 0


def test_neon_otp_password_reset_revokes_sessions(client, monkeypatch):
    from unittest.mock import Mock

    from fastapi import HTTPException

    from app.database.session import SessionLocal
    from app.models import User

    user = signup(client)
    with SessionLocal.begin() as db:
        row = db.query(User).filter(User.email == user["email"]).one()
        row.password_hash = "!neon"

    monkeypatch.setattr(settings(), "neon_auth_base_url", "https://auth.example.com/neondb/auth")
    monkeypatch.setattr(settings(), "demo_email", "demo@example.com")

    send_otp = Mock()
    reset_otp = Mock()
    monkeypatch.setattr("app.api.routes.auth.request_password_reset_otp", send_otp)
    monkeypatch.setattr("app.api.routes.auth.reset_password_with_otp", reset_otp)

    # Demo account never triggers reset mail and cannot be reset.
    demo_req = client.post("auth/forgot-password", json={"email": "demo@example.com"})
    assert demo_req.status_code == 200
    assert send_otp.call_count == 0
    assert (
        client.post(
            "auth/reset-password",
            json={
                "email": "demo@example.com",
                "otp": "123456",
                "new_password": "ValidPassword123!",
            },
        ).status_code
        == 403
    )

    # Real user receives generic anti-enumeration response.
    req = client.post("auth/forgot-password", json={"email": user["email"]})
    assert req.status_code == 200
    assert req.json()["method"] == "email_otp"
    send_otp.assert_called_once_with(user["email"].lower())

    # Invalid/expired/reused OTP fails cleanly and keeps existing session intact.
    reset_otp.side_effect = HTTPException(
        400, "The verification code is invalid, expired, or already used."
    )
    bad = client.post(
        "auth/reset-password",
        json={"email": user["email"], "otp": "000000", "new_password": "NewPassword1234!"},
    )
    assert bad.status_code == 400
    assert client.get("auth/me").status_code == 200

    # Valid OTP resets password and revokes every existing session.
    reset_otp.side_effect = None
    ok = client.post(
        "auth/reset-password",
        json={"email": user["email"], "otp": "654321", "new_password": "NewPassword1234!"},
    )
    assert ok.status_code == 204
    assert client.get("auth/me").status_code == 401
    assert client.post("auth/refresh").status_code == 401
