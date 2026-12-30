from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import select

from app.core.dependencies import DB, Owner, owned
from app.models import Requirement
from app.schemas.requirement import Edit
from app.services import project_service as service

router = APIRouter(prefix="/requirements", tags=["Requirements"])


def lookup(db, uid, rid, revision):
    pid = db.scalar(select(Requirement.project_id).where(Requirement.id == rid))
    project = owned(db, uid, pid, True, revision)
    return project, service.get_requirement(db, project, rid)


@router.put("/{requirement_id}")
def change(requirement_id: UUID, data: Edit, db: DB, user: Owner):
    project, row = lookup(db, user.id, requirement_id, data.revision)
    row.requirement_text = data.requirement_text
    row.user_status_override = data.user_status_override
    row.user_modified = row.requirement_text != row.ai_text or row.user_status_override is not None
    row.checked = data.checked
    service.touch(project)
    service.sync(db, project)
    db.commit()
    return service.view(db, project)


@router.delete("/{requirement_id}")
def remove(requirement_id: UUID, revision: int, db: DB, user: Owner):
    project, row = lookup(db, user.id, requirement_id, revision)
    project.excluded = [*project.excluded, service.key(row.category, row.ai_text)]
    db.delete(row)
    service.touch(project)
    service.sync(db, project)
    db.commit()
    return service.view(db, project)
