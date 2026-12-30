import hashlib
import json
from datetime import timedelta
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.base import now
from app.models import Usage, User
from app.schemas.analysis import Preview

from . import gemini_service
from .brief_service import build
from .readiness_service import critical, readiness
from .validation_service import assess


def digest(preview: Preview):
    return hashlib.sha256(
        json.dumps(preview.model_dump(mode="json"), sort_keys=True).encode()
    ).hexdigest()


def usage(db, uid):
    midnight = now().replace(hour=0, minute=0, second=0, microsecond=0)
    total, failures = db.execute(
        select(func.count(), func.count().filter(Usage.outcome.like("failed%"))).where(
            Usage.user_id == uid, Usage.created_at >= midnight
        )
    ).one()
    return {"attempts": total, "failures": failures, "limit": settings().daily_quota}


def reserve(db: Session, uid: UUID):
    # Serialize admissions per user across workers. Release the lock before network I/O.
    db.scalar(select(User.id).where(User.id == uid).with_for_update())
    cfg = settings()
    if usage(db, uid)["attempts"] >= cfg.daily_quota:
        raise HTTPException(429, "Daily analysis quota reached. It resets at midnight UTC.")
    if db.scalar(
        select(Usage.id)
        .where(
            Usage.user_id == uid, Usage.created_at > now() - timedelta(seconds=cfg.cooldown_seconds)
        )
        .limit(1)
    ):
        raise HTTPException(429, f"Wait {cfg.cooldown_seconds} seconds between analyses.")
    entry = Usage(user_id=uid)
    db.add(entry)
    db.commit()
    return entry


def analyze(db: Session, uid: UUID, source: str, preview_only=True):
    entry = reserve(db, uid)
    try:
        extraction, verdicts = gemini_service.generate(source)
        items = assess(source, extraction, verdicts)
        if not any(i.source_quote for i in items):
            raise HTTPException(
                422, "No source evidence could be verified. Add specific project details."
            )
        title = next(
            (
                i.requirement_text
                for i in items
                if i.category == "Scope" and i.status == "CONFIRMED"
            ),
            "Project brief",
        )
        preview = Preview(
            original_request=source,
            title=title[:150],
            model_name=settings().gemini_model,
            requirements=items,
            readiness_score=readiness(items),
            critical=critical(items),
            brief=build(items),
        )
    except Exception as exc:
        entry.outcome = f"failed-{getattr(exc, 'status_code', 502)}"
        db.commit()
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(502, "Analysis failed. Please retry shortly.") from None
    entry.outcome = "preview" if preview_only else "reanalyzed"
    entry.preview_digest = digest(preview) if preview_only else None
    db.commit()
    return {"analysis_id": entry.id, "preview": preview}
