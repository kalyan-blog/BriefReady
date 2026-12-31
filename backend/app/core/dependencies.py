from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models import Project, User

from .config import settings
from .security import authenticate

DB = Annotated[Session, Depends(get_db)]


def current_user(request: Request, db: DB):
    user = db.get(User, authenticate(request, db).user_id)
    if user is None or (user.is_demo and not settings().demo_email):
        raise HTTPException(401, "Please sign in again.")
    return user


Owner = Annotated[User, Depends(current_user)]


def owned(db: Session, uid: UUID, pid: UUID, lock=False, revision: int | None = None):
    stmt = select(Project).where(Project.id == pid, Project.user_id == uid)
    project = db.scalar(
        stmt.with_for_update().execution_options(populate_existing=True) if lock else stmt
    )
    if not project:
        raise HTTPException(404, "Project not found.")
    if revision is not None and revision != project.revision:
        raise HTTPException(409, "This project changed. Reload to review the latest version.")
    return project
