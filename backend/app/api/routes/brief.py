from uuid import UUID

from fastapi import APIRouter

from app.core.dependencies import DB, Owner, owned
from app.schemas.brief import BriefUpdate
from app.services import project_service as service
from app.services.brief_service import TBC, build

router = APIRouter(prefix="/projects", tags=["Brief"])


@router.get("/{project_id}/brief")
def read(project_id: UUID, db: DB, user: Owner):
    return service.brief(db, owned(db, user.id, project_id))


@router.put("/{project_id}/brief")
def save(project_id: UUID, data: BriefUpdate, db: DB, user: Owner):
    project = owned(db, user.id, project_id, True, data.revision)
    doc = service.brief(db, project)
    automatic = build([service.effective(r) for r in service.rows(db, project)])
    doc.brief_content = {k: v.strip() or TBC for k, v in data.brief_content.model_dump().items()}
    doc.edited_fields = [k for k, v in doc.brief_content.items() if v != automatic[k]]
    doc.objective = doc.brief_content["objective"]
    service.touch(project)
    db.commit()
    return service.view(db, project)
