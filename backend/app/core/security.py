from datetime import timedelta
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.base import now
from app.models import LoginSession

from .config import settings

hasher = PasswordHasher(type=Type.ID)
DUMMY = hasher.hash(uuid4().hex)


def verify(encoded: str, password: str):
    try:
        return hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False


def issue(
    db: Session,
    response: Response,
    user_id: UUID,
    session: LoginSession | None = None,
    *,
    lifetime: timedelta | None = None,
):
    cfg = settings()
    start = now()
    if not session:
        session = LoginSession(
            user_id=user_id,
            expires_at=start + (lifetime or timedelta(days=cfg.refresh_token_expire_days)),
        )
        db.add(session)
    session.refresh_id = uuid4()
    db.flush()
    for kind, expiry in (
        (
            "access",
            min(start + timedelta(minutes=cfg.access_token_expire_minutes), session.expires_at),
        ),
        ("refresh", session.expires_at),
    ):
        token = jwt.encode(
            {
                "sub": str(user_id),
                "sid": str(session.id),
                "jti": str(session.refresh_id if kind == "refresh" else uuid4()),
                "type": kind,
                "iat": start,
                "exp": expiry,
                "iss": "briefready",
            },
            cfg.secret_key.get_secret_value(),
            algorithm="HS256",
        )
        response.set_cookie(
            "br_" + kind,
            token,
            max_age=int((expiry - start).total_seconds()),
            httponly=True,
            secure=cfg.environment == "production",
            samesite="lax",
            path="/api/v1",
        )
    db.commit()


def authenticate(request: Request, db: Session, kind="access", lock=False):
    denied = HTTPException(401, "Please sign in again.")
    try:
        claims = jwt.decode(
            request.cookies.get("br_" + kind, ""),
            settings().secret_key.get_secret_value(),
            algorithms=["HS256"],
            issuer="briefready",
            options={"require": ["exp", "iat", "sub", "sid", "jti"]},
        )
        sid, user_id, jti = (UUID(claims[k]) for k in ("sid", "sub", "jti"))
    except (jwt.InvalidTokenError, ValueError, TypeError, AttributeError):
        raise denied from None
    if claims.get("type") != kind:
        raise denied
    stmt = select(LoginSession).where(
        LoginSession.id == sid,
        LoginSession.user_id == user_id,
        LoginSession.revoked.is_(False),
        LoginSession.expires_at > now(),
    )
    session = db.scalar(stmt.with_for_update() if lock else stmt)
    if not session or (kind == "refresh" and session.refresh_id != jti):
        raise denied
    return session
