from datetime import timedelta
from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select

from app.core.dependencies import DB, Owner, owned
from app.database.base import now
from app.models import AnalysisRun, Clarification, Project, ProjectBrief, Usage
from app.schemas.project import Answer, Approval, ProjectUpdate, Version
from app.services import project_service as service
from app.services.extraction_service import analyze, digest

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("")
def projects(db: DB, user: Owner):
    count = (
        select(func.count(AnalysisRun.id))
        .where(AnalysisRun.project_id == Project.id)
        .scalar_subquery()
    )
    return (
        db.execute(
            select(
                Project.id,
                Project.title,
                Project.status,
                Project.updated_at,
                Project.created_at,
                ProjectBrief.readiness_score,
                count.label("runs"),
            )
            .join(ProjectBrief)
            .where(Project.user_id == user.id)
            .order_by(Project.updated_at.desc())
        )
        .mappings()
        .all()
    )


@router.post("", status_code=201)
def approve(data: Approval, db: DB, user: Owner):
    entry = db.scalar(
        select(Usage)
        .where(Usage.user_id == user.id, Usage.id == data.analysis_id)
        .with_for_update()
    )
    if (
        not entry
        or entry.outcome not in ("preview", "cached-preview")
        or entry.created_at < now() - timedelta(hours=1)
        or entry.preview_digest != digest(data.preview)
    ):
        raise HTTPException(
            409, "Preview has changed, expired or already been saved. Analyze again."
        )
    project = Project(
        user_id=user.id, title=data.title, original_request=data.preview.original_request
    )
    db.add(project)
    db.flush()
    service.apply_run(db, project, data.preview)
    entry.outcome = "saved"
    entry.preview_digest = None
    db.commit()
    return service.view(db, project)


@router.get("/{project_id}")
def read(project_id: UUID, db: DB, user: Owner):
    return service.view(db, owned(db, user.id, project_id))


@router.put("/{project_id}")
def update(project_id: UUID, data: ProjectUpdate, db: DB, user: Owner):
    project = owned(db, user.id, project_id, True, data.revision)
    project.title = data.title
    service.touch(project)
    db.commit()
    return service.view(db, project)


@router.delete("/{project_id}", status_code=204)
def remove(project_id: UUID, db: DB, user: Owner):
    db.delete(owned(db, user.id, project_id, True))
    db.commit()


@router.post("/{project_id}/reanalyze")
def reanalyze(project_id: UUID, data: Version, db: DB, user: Owner):
    project = owned(db, user.id, project_id, revision=data.revision)
    preview = analyze(db, user, project.original_request, False)["preview"]
    project = owned(db, user.id, project_id, True, data.revision)
    service.apply_run(db, project, preview)
    db.commit()
    return service.view(db, project)


@router.get("/{project_id}/runs/{number}")
def history(project_id: UUID, number: int, db: DB, user: Owner):
    project = owned(db, user.id, project_id)
    run = db.scalar(
        select(AnalysisRun).where(
            AnalysisRun.project_id == project.id, AnalysisRun.run_number == number
        )
    )
    if not run:
        raise HTTPException(404, "Analysis not found.")
    return run


@router.put("/{project_id}/questions/{question_id}")
def answer(project_id: UUID, question_id: UUID, data: Answer, db: DB, user: Owner):
    project = owned(db, user.id, project_id, True, data.revision)
    question = db.scalar(
        select(Clarification).where(
            Clarification.project_id == project.id, Clarification.id == question_id
        )
    )
    if not question:
        raise HTTPException(404, "Question not found.")
    question.is_answered = data.is_answered
    service.touch(project)
    db.commit()
    return service.view(db, project)
