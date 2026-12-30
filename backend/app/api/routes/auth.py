from fastapi import APIRouter, HTTPException, Request, Response
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.core.dependencies import DB, Owner
from app.core.security import DUMMY, authenticate, hasher, issue, verify
from app.models import LoginSession, User
from app.schemas.auth import Account, ChangePassword, Login, Profile, Registration, Reset

router = APIRouter(prefix="/auth", tags=["Accounts"])


@router.post("/register", response_model=Account, status_code=201)
def register(data: Registration, db: DB, response: Response):
    user = User(name=data.name, email=data.email.lower(), password_hash=hasher.hash(data.password))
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
    user = db.scalar(select(User).where(User.email == data.email.lower()))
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
        session.revoked = True
        db.commit()
        break
    for kind in ("access", "refresh"):
        response.delete_cookie("br_" + kind, path="/api/v1")


@router.get("/me", response_model=Account)
def me(user: Owner):
    return user


@router.put("/me", response_model=Account)
def profile(data: Profile, user: Owner, db: DB):
    user.name = data.name
    user.show_evidence = data.show_evidence
    db.commit()
    return user


@router.post("/password", status_code=204)
def change_password(data: ChangePassword, user: Owner, db: DB, response: Response):
    db.refresh(user, with_for_update=True)
    if not verify(user.password_hash, data.current_password):
        raise HTTPException(400, "The current password is incorrect.")
    user.password_hash = hasher.hash(data.new_password)
    db.execute(update(LoginSession).where(LoginSession.user_id == user.id).values(revoked=True))
    issue(db, response, user.id)


@router.post("/forgot-password")
def reset(data: Reset):
    raise HTTPException(501, "Password reset email is not configured. No message was sent.")
