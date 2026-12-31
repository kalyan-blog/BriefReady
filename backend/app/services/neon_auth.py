"""Exchange a short-lived Managed Better Auth session for the app's rotating cookies."""

from contextlib import contextmanager
from uuid import UUID

import httpx
from fastapi import HTTPException

from app.core.config import settings


def _client() -> httpx.Client:
    cfg = settings()
    if not cfg.neon_auth_base_url:
        raise HTTPException(503, "Neon Auth is unavailable.")
    return httpx.Client(
        base_url=cfg.neon_auth_base_url.rstrip("/") + "/",
        timeout=15,
        headers={"Origin": cfg.frontend_url},
    )


@contextmanager
def identity(email: str, password: str, name: str | None = None):
    with _client() as client:
        try:
            payload = {"email": email, "password": password}
            if name:
                payload["name"] = name
            response = client.post("sign-up/email" if name else "sign-in/email", json=payload)
            if response.status_code == 429:
                raise HTTPException(429, "Too many attempts. Try again later.")
            if response.status_code in (400, 401, 403, 409, 422):
                if name:
                    raise HTTPException(
                        409, "Registration was declined. Check your email and password or sign in."
                    )
                raise HTTPException(401, "Email or password is incorrect.")
            response.raise_for_status()
            session = client.get("get-session")
            session.raise_for_status()
            if not session.json():
                raise HTTPException(403, "Verify your email before signing in.")
            account = session.json()["user"]
            if account["email"].lower() != email.lower():
                raise HTTPException(401, "The signed-in identity does not match.")
            yield UUID(account["id"]), account["name"], client
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            raise HTTPException(503, "Neon Auth could not verify the account.") from None
        finally:
            if client.cookies:
                try:
                    client.post("sign-out", json={})
                except httpx.HTTPError:
                    pass


def request_password_reset_otp(email: str) -> None:
    """Ask Managed Better Auth to email a single-use password reset OTP via configured SMTP."""
    with _client() as client:
        try:
            response = client.post("email-otp/request-password-reset", json={"email": email})
            if response.status_code == 429:
                raise HTTPException(429, "Too many reset requests. Try again later.")
            if response.status_code in (400, 404, 422):
                # Avoid account enumeration when a provider returns a user-not-found style response.
                return
            response.raise_for_status()
        except httpx.HTTPError:
            raise HTTPException(
                503, "Password reset email service is temporarily unavailable."
            ) from None


def reset_password_with_otp(email: str, otp: str, new_password: str) -> None:
    """Verify a single-use OTP and update the user's password in Managed Better Auth."""
    with _client() as client:
        try:
            response = client.post(
                "email-otp/reset-password",
                json={"email": email, "otp": otp, "password": new_password},
            )
            if response.status_code == 429:
                raise HTTPException(429, "Too many attempts. Try again later.")
            if response.status_code in (400, 401, 403, 404, 422):
                raise HTTPException(
                    400, "The verification code is invalid, expired, or already used."
                )
            response.raise_for_status()
        except httpx.HTTPError:
            raise HTTPException(
                503, "Password reset service is temporarily unavailable."
            ) from None
