"""Authenticate a dedicated principal, then issue a private, disposable workspace."""

from datetime import timedelta
from hmac import compare_digest
from uuid import uuid4

from fastapi import HTTPException, Response
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hasher, issue, verify
from app.database.base import now
from app.models import Project, User
from app.schemas.auth import Account
from app.services.neon_auth import identity
from app.services.project_service import apply_run
from app.services.samples import BAKERY, sample_preview

LIFETIME = timedelta(hours=2)
NEON = "!demo-neon"
LOCAL = "!demo-local:"


def principal(db: Session):
    cfg = settings()
    if not cfg.demo_email:
        return None
    user = db.scalar(select(User).where(User.email == cfg.demo_email))
    if user and (
        user.password_hash == NEON
        if cfg.neon_auth_base_url
        else user.password_hash.startswith(LOCAL)
    ):
        return user
    return None


def prune(db: Session):
    return db.execute(
        delete(User).where(
            User.password_hash == "!demo-visitor", User.created_at < now() - LIFETIME
        )
    ).rowcount


def setup(db: Session):
    cfg = settings()
    if not cfg.demo_email:
        raise RuntimeError("Configure DEMO_EMAIL and DEMO_PUBLIC_PASSWORD first.")
    owner = principal(db)
    if not owner and db.scalar(select(User.id).where(User.email == cfg.demo_email)):
        raise RuntimeError("This address belongs to another account. Choose an unused email.")
    if cfg.neon_auth_base_url:
        with identity(
            cfg.demo_email,
            cfg.demo_neon_password.get_secret_value(),
            None if owner else "BriefReady demo",
        ) as (subject, _, _client):
            if owner and owner.id != subject:
                raise RuntimeError("The Neon identity changed. Refusing to bind another account.")
            if not owner:
                db.add(
                    User(
                        id=subject, name="BriefReady demo", email=cfg.demo_email, password_hash=NEON
                    )
                )
    else:
        owner = owner or User(email=cfg.demo_email, name="BriefReady demo")
        owner.password_hash = LOCAL + hasher.hash(cfg.demo_public_password.get_secret_value())
        db.add(owner)
    prune(db)
    db.commit()


def account(user: User):
    if not user.is_demo:
        return user
    return Account(email=settings().demo_email, name=user.name, is_demo=True, show_evidence=True)


def require_personal(user: User):
    if user.is_demo:
        raise HTTPException(403, "Account settings are read-only in a demo workspace.")


def login(db: Session, response: Response, password: str):
    cfg = settings()
    owner = principal(db)
    if not owner or not compare_digest(
        password.encode(), cfg.demo_public_password.get_secret_value().encode()
    ):
        raise HTTPException(401, "Email or password is incorrect.")
    if cfg.neon_auth_base_url:
        # Release the pooled connection before calling the provider.
        db.commit()
        try:
            with identity(owner.email, cfg.demo_neon_password.get_secret_value()) as (
                subject,
                _,
                _client,
            ):
                if subject != owner.id:
                    raise HTTPException(403, "Demo identity mismatch.")
        except HTTPException as exc:
            if exc.status_code == 401:
                raise HTTPException(503, "The demo account is temporarily unavailable.") from None
            raise
    elif not verify(owner.password_hash.removeprefix(LOCAL), password):
        raise HTTPException(401, "Email or password is incorrect.")

    prune(db)
    visitor = User(name="Guest", email=f"{uuid4().hex}@demo.invalid", password_hash="!demo-visitor")
    db.add(visitor)
    db.flush()
    project = Project(user_id=visitor.id, title=BAKERY.title, original_request=BAKERY.source)
    db.add(project)
    db.flush()
    apply_run(db, project, sample_preview(BAKERY))
    issue(db, response, visitor.id, lifetime=LIFETIME)
    return account(visitor)
