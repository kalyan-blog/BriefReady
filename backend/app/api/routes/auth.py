from fastapi import APIRouter, HTTPException, Request, Response
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.dependencies import DB, Owner
from app.core.security import DUMMY, authenticate, hasher, issue, verify
from app.models import LoginSession, User
from app.schemas.auth import (
    Account,
    ChangePassword,
    Login,
    Profile,
    Registration,
    Reset,
    ResetConfirm,
)
from app.services import demo
from app.services.neon_auth import (
    identity,
    request_password_reset_otp,
    reset_password_with_otp,
)

router = APIRouter(prefix="/auth", tags=["Accounts"])


@router.get("/demo", response_model=Login | None)
def credentials(db: DB):
    cfg = settings()
    if demo.principal(db):
        return Login(email=cfg.demo_email, password=cfg.demo_public_password.get_secret_value())
    return None


@router.post("/register", response_model=Account, status_code=201)
def register(data: Registration, db: DB, response: Response):
    if data.email.lower() == settings().demo_email:
        raise HTTPException(409, "This email is reserved for the demo.")
    if settings().neon_auth_base_url:
        # Avoid creating an orphan provider identity for a pre-existing local account.
        if db.scalar(select(User.id).where(User.email == data.email.lower())):
            raise HTTPException(409, "This email is already registered.")
        db.commit()
        with identity(data.email.lower(), data.password, data.name) as (subject, _, _client):
            user = User(id=subject, name=data.name, email=data.email.lower(), password_hash="!neon")
    else:
        user = User(
            name=data.name, email=data.email.lower(), password_hash=hasher.hash(data.password)
        )
    db.add(user)
    try:
        db.flush()
        issue(db, response, user.id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This email is already registered.") from None
    return user


@router.post("/login", response_model=Account)
def login(data: Login, db: DB, response: Response):
    if data.email.lower() == settings().demo_email:
        return demo.login(db, response, data.password)
    # Existing Argon2 accounts keep their original identity when Neon Auth is enabled.
    # Never try a second provider after credentials have been rejected.
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if settings().neon_auth_base_url and not (user and user.password_hash.startswith("$argon2")):
        db.commit()
        with identity(data.email.lower(), data.password) as (subject, name, _client):
            user = db.get(User, subject)
            if user is None:
                user = User(
                    id=subject,
                    email=data.email.lower(),
                    name=(name or data.email)[:100],
                    password_hash="!neon",
                )
                db.add(user)
            elif user.password_hash != "!neon" or user.email != data.email.lower():
                raise HTTPException(403, "Account identity mismatch.")
            try:
                db.flush()
                issue(db, response, user.id)
            except IntegrityError:
                db.rollback()
                raise HTTPException(409, "An existing account uses this email.") from None
            return user
    if not verify(user.password_hash if user else DUMMY, data.password) or not user:
        raise HTTPException(401, "Email or password is incorrect.")
    # Serialize password changes with issuing sessions after verification.
    previous = user.password_hash
    db.refresh(user, with_for_update=True)
    if previous != user.password_hash:
        raise HTTPException(401, "Please sign in with your current password.")
    issue(db, response, user.id)
    return user


@router.post("/refresh", status_code=204)
def refresh(request: Request, response: Response, db: DB):
    session = authenticate(request, db, "refresh", lock=True)
    issue(db, response, session.user_id, session)


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: DB):
    for kind in ("access", "refresh"):
        try:
            session = authenticate(request, db, kind, lock=True)
        except HTTPException:
            continue
        user = db.get(User, session.user_id)
        if user and user.is_demo:
            db.delete(user)
        else:
            session.revoked = True
        db.commit()
        break
    for kind in ("access", "refresh"):
        response.delete_cookie(
            "br_" + kind,
            path="/api/v1",
            httponly=True,
            secure=settings().environment == "production",
            samesite="lax",
        )


@router.get("/me", response_model=Account)
def me(user: Owner):
    return demo.account(user)


@router.put("/me", response_model=Account)
def profile(data: Profile, user: Owner, db: DB):
    demo.require_personal(user)
    user.name = data.name
    user.show_evidence = data.show_evidence
    db.commit()
    return user


@router.post("/password", status_code=204)
def change_password(data: ChangePassword, user: Owner, db: DB, response: Response):
    demo.require_personal(user)
    db.refresh(user, with_for_update=True)
    if user.password_hash == "!neon":
        with identity(user.email, data.current_password) as (subject, _, client):
            if subject != user.id:
                raise HTTPException(403, "Account identity mismatch.")
            changed = client.post(
                "change-password",
                json={
                    "currentPassword": data.current_password,
                    "newPassword": data.new_password,
                    "revokeOtherSessions": True,
                },
            )
            if not changed.is_success:
                raise HTTPException(400, "Neon Auth declined the password change.")
    elif not verify(user.password_hash, data.current_password):
        raise HTTPException(400, "The current password is incorrect.")
    else:
        user.password_hash = hasher.hash(data.new_password)
    db.execute(update(LoginSession).where(LoginSession.user_id == user.id).values(revoked=True))
    issue(db, response, user.id)


@router.post("/forgot-password")
def reset(data: Reset):
    cfg = settings()
    if not cfg.neon_auth_base_url:
        raise HTTPException(501, "Password reset email is not configured. No message was sent.")
    email = data.email.lower()
    if email != cfg.demo_email:
        request_password_reset_otp(email)
    return {
        "message": (
            "If an account exists for that email, a verification code has been sent via "
            "Neon Auth's shared SMTP (for development/testing). Check your inbox and spam folder."
        ),
        "method": "email_otp",
        "delivery": "shared_smtp",
    }


@router.post("/reset-password", status_code=204)
def confirm_reset(data: ResetConfirm, db: DB):
    cfg = settings()
    if not cfg.neon_auth_base_url:
        raise HTTPException(501, "Password reset email is not configured.")
    email = data.email.lower()
    if email == cfg.demo_email:
        raise HTTPException(403, "Password reset is disabled for the demo account.")
    reset_password_with_otp(email, data.otp, data.new_password)
    user = db.scalar(select(User).where(User.email == email, User.password_hash == "!neon"))
    if user:
        db.execute(update(LoginSession).where(LoginSession.user_id == user.id).values(revoked=True))
        db.commit()
