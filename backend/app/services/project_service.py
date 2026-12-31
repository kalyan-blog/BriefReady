from fastapi import HTTPException
from sqlalchemy import select

from app.database.base import now
from app.models import AnalysisRun, Clarification, ProjectBrief, Requirement
from app.schemas.analysis import Assessed
from app.utils.text_processing import identity

from . import gemini_service
from .brief_service import build
from .readiness_service import critical, readiness
from .validation_service import ORDER


def rows(db, project):
    return db.scalars(
        select(Requirement)
        .where(Requirement.project_id == project.id)
        .order_by(Requirement.position)
    ).all()


def questions(db, project):
    return db.scalars(
        select(Clarification)
        .where(Clarification.project_id == project.id)
        .order_by(Clarification.priority, Clarification.created_at)
    ).all()


def brief(db, project):
    return db.scalar(select(ProjectBrief).where(ProjectBrief.project_id == project.id))


def effective(r):
    return Assessed(
        category=r.category,
        requirement_text=r.requirement_text,
        status=r.effective_status,
        source_quote=r.source_quote,
        evidence_start=r.evidence_start,
        reason=r.reason,
        clarification_question=r.clarification_question,
        kind=r.kind,
        priority=ORDER.index(r.category) + 1,
    )


def view(db, project):
    items = rows(db, project)
    current = brief(db, project)
    history = (
        db.execute(
            select(AnalysisRun.run_number, AnalysisRun.created_at, AnalysisRun.model_name)
            .where(AnalysisRun.project_id == project.id)
            .order_by(AnalysisRun.run_number.desc())
        )
        .mappings()
        .all()
    )
    return {
        "id": project.id,
        "title": project.title,
        "revision": project.revision,
        "original_request": project.original_request,
        "status": project.status,
        "updated_at": project.updated_at,
        "requirements": items,
        "questions": questions(db, project),
        "brief": current,
        "critical": critical([effective(r) for r in items]),
        "history": history,
    }


def touch(project):
    project.revision += 1
    project.updated_at = now()


def question_key(prompt: str) -> str:
    # A final period inside a quoted requirement may vary between model runs.
    return prompt.removesuffix("”?").removesuffix(".")


def sync(db, project):
    db.flush()
    items = rows(db, project)
    evaluated = [effective(r) for r in items]
    existing = {q.requirement_id: q for q in questions(db, project)}
    for row, item in zip(items, evaluated):
        q = existing.get(row.id)
        if item.status == "CONFIRMED":
            if q:
                db.delete(q)
            continue
        prompt = item.clarification_question if not row.user_modified else None
        prompt = prompt or f"What should be agreed about “{item.requirement_text}”?"
        if q and q.question != prompt:
            if question_key(q.question) != question_key(prompt):
                q.is_answered = False
            q.question = prompt
        elif not q:
            db.add(
                Clarification(
                    project_id=project.id,
                    requirement_id=row.id,
                    question=prompt,
                    priority=item.priority,
                )
            )
    doc = brief(db, project)
    content = build(evaluated)
    if not doc:
        doc = ProjectBrief(project_id=project.id)
        db.add(doc)
    else:
        content.update({k: doc.brief_content[k] for k in doc.edited_fields})
    doc.objective = content["objective"]
    doc.brief_content = content
    doc.confirmed_deliverables = [
        r.requirement_text for r in evaluated if r.kind == "deliverable" and r.status == "CONFIRMED"
    ]
    doc.unresolved_items = [r.requirement_text for r in evaluated if r.status != "CONFIRMED"]
    doc.readiness_score = readiness(evaluated)
    db.flush()


def key(category, text):
    return category + "|" + identity(text)


def apply_run(db, project, preview):
    previous = db.scalar(
        select(AnalysisRun)
        .where(AnalysisRun.project_id == project.id)
        .order_by(AnalysisRun.run_number.desc())
        .limit(1)
    )
    current = rows(db, project)
    if previous:
        from fastapi.encoders import jsonable_encoder

        previous.workspace_snapshot = jsonable_encoder(view(db, project))
        touch(project)
    preserved = {}
    answered = {q.requirement_id for q in questions(db, project) if q.is_answered}
    for r in current:
        if r.user_modified or r.checked or r.id in answered:
            preserved[key(r.category, r.ai_text)] = r
        else:
            db.delete(r)
    db.flush()
    for pos, item in enumerate(preview.requirements):
        tag = key(item.category, item.requirement_text)
        if tag in project.excluded:
            continue
        if tag in preserved:
            retained = preserved[tag]
            retained.position = pos
            if not retained.user_modified:
                retained.ai_status = item.status
                retained.kind = item.kind
                retained.reason = item.reason
                retained.source_quote = item.source_quote
                retained.evidence_start = item.evidence_start
                retained.clarification_question = item.clarification_question
            continue
        db.add(
            Requirement(
                project_id=project.id,
                position=pos,
                category=item.category,
                kind=item.kind,
                requirement_text=item.requirement_text,
                ai_text=item.requirement_text,
                ai_status=item.status,
                source_quote=item.source_quote,
                evidence_start=item.evidence_start,
                clarification_question=item.clarification_question,
                reason=item.reason,
            )
        )
    db.add(
        AnalysisRun(
            project_id=project.id,
            run_number=previous.run_number + 1 if previous else 1,
            original_request_snapshot=preview.original_request,
            analysis_result={
                **preview.model_dump(mode="json"),
                "analysis_version": gemini_service.PROMPT_VERSION,
            },
            model_name=preview.model_name,
        )
    )
    sync(db, project)


def get_requirement(db, project, rid):
    row = db.scalar(
        select(Requirement).where(Requirement.project_id == project.id, Requirement.id == rid)
    )
    if not row:
        raise HTTPException(404, "Requirement not found.")
    return row
