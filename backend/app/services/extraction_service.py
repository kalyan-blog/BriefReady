import hashlib
import json
import time
from collections import OrderedDict
from datetime import timedelta
from threading import Lock
from uuid import UUID

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.base import now
from app.models import AnalysisRun, Project, Usage, User
from app.schemas.analysis import Preview

from . import gemini_service
from .brief_service import build
from .readiness_service import critical, readiness
from .samples import sample_for, sample_preview
from .validation_service import assess

CACHE_TTL_SECONDS = 3600
CACHE_MAX_ENTRIES = 256
_cache: OrderedDict[tuple[UUID, str, str, str], tuple[float, dict]] = OrderedDict()
_cache_lock = Lock()


def clear_cache() -> None:
    with _cache_lock:
        _cache.clear()


def _source_hash(source: str) -> str:
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def _cache_key(uid: UUID, source: str) -> tuple[UUID, str, str, str]:
    return (
        uid,
        _source_hash(source),
        gemini_service.model_label(),
        gemini_service.PROMPT_VERSION,
    )


def _store_cache(uid: UUID, source: str, preview: Preview) -> None:
    # Only cache genuine AI analyses scoped strictly to the owning user.
    if preview.model_name.startswith("Curated sample"):
        return
    key = _cache_key(uid, source)
    expires = time.monotonic() + CACHE_TTL_SECONDS
    payload = preview.model_dump(mode="json")
    with _cache_lock:
        _cache.pop(key, None)
        _cache[key] = (expires, payload)
        while len(_cache) > CACHE_MAX_ENTRIES:
            _cache.popitem(last=False)


def _find_cached(db: Session, uid: UUID, source: str) -> Preview | None:
    key = _cache_key(uid, source)
    now_mono = time.monotonic()
    with _cache_lock:
        hit = _cache.get(key)
        if hit:
            expires, payload = hit
            if expires > now_mono:
                _cache.move_to_end(key)
                return Preview.model_validate(payload)
            _cache.pop(key, None)

    label = gemini_service.model_label()
    saved = db.scalar(
        select(AnalysisRun.analysis_result)
        .join(Project, Project.id == AnalysisRun.project_id)
        .where(
            Project.user_id == uid,
            AnalysisRun.original_request_snapshot == source,
            AnalysisRun.model_name == label,
        )
        .order_by(AnalysisRun.created_at.desc())
        .limit(1)
    )
    if saved and saved.get("analysis_version") == gemini_service.PROMPT_VERSION:
        try:
            preview = Preview.model_validate(saved)
        except ValidationError:
            return None
        _store_cache(uid, source, preview)
        return preview
    return None


def digest(preview: Preview):
    return hashlib.sha256(
        json.dumps(preview.model_dump(mode="json"), sort_keys=True).encode()
    ).hexdigest()


def usage(db, uid, *, is_demo: bool = False):
    midnight = now().replace(hour=0, minute=0, second=0, microsecond=0)
    total, failures, cached = db.execute(
        select(
            func.count().filter(Usage.outcome != "cached-preview"),
            func.count().filter(Usage.outcome.like("failed%")),
            func.count().filter(Usage.outcome == "cached-preview"),
        ).where(Usage.user_id == uid, Usage.created_at >= midnight)
    ).one()
    cfg = settings()
    return {
        "attempts": total,
        "failures": failures,
        "cached": cached,
        "limit": cfg.demo_daily_quota if is_demo else cfg.daily_quota,
    }


def reserve(db: Session, uid: UUID, *, sample=False):
    # Serialize admissions per user across workers. Release the lock before network I/O.
    db.scalar(select(User.id).where(User.id == uid).with_for_update())
    cfg = settings()
    limit = cfg.demo_daily_quota if sample else cfg.daily_quota
    cooldown = cfg.demo_cooldown_seconds if sample else cfg.cooldown_seconds
    if usage(db, uid, is_demo=sample)["attempts"] >= limit:
        raise HTTPException(429, "Daily analysis quota reached. It resets at midnight UTC.")
    if cooldown > 0 and db.scalar(
        select(Usage.id)
        .where(
            Usage.user_id == uid,
            Usage.outcome != "cached-preview",
            Usage.created_at > now() - timedelta(seconds=cooldown),
        )
        .limit(1)
    ):
        raise HTTPException(429, f"Wait {cooldown} seconds between analyses.")
    entry = Usage(user_id=uid)
    db.add(entry)
    db.commit()
    return entry


def analyze(db: Session, user: User, source: str, preview_only=True):
    sample = sample_for(source) if user.is_demo else None
    if not sample and preview_only:
        reused = _find_cached(db, user.id, source)
        if reused is not None:
            stats = usage(db, user.id)
            if stats["cached"] >= max(stats["limit"] * 3, 20):
                raise HTTPException(
                    429, "Daily cached preview limit reached. Resets at midnight UTC."
                )
            entry = Usage(user_id=user.id, outcome="cached-preview", preview_digest=digest(reused))
            db.add(entry)
            db.commit()
            return {"analysis_id": entry.id, "preview": reused, "reused": True}

    entry = reserve(db, user.id, sample=user.is_demo)
    try:
        preview = sample_preview(sample) if sample else model_preview(source)
    except Exception as exc:
        entry.outcome = f"failed-{getattr(exc, 'status_code', 502)}"
        db.commit()
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(502, "Analysis failed. Please retry shortly.") from None
    entry.outcome = "preview" if preview_only else "reanalyzed"
    entry.preview_digest = digest(preview) if preview_only else None
    db.commit()
    if not sample:
        _store_cache(user.id, source, preview)
    return {"analysis_id": entry.id, "preview": preview, "reused": False}


def model_preview(source: str):
    extraction, verdicts = gemini_service.generate(source)
    items = assess(source, extraction, verdicts)
    if not any(i.source_quote for i in items):
        raise HTTPException(
            422, "No source evidence could be verified. Add specific project details."
        )
    title = next(
        (i.requirement_text for i in items if i.category == "Scope" and i.status == "CONFIRMED"),
        "Project brief",
    )
    return Preview(
        original_request=source,
        title=title[:150],
        model_name=gemini_service.model_label(),
        requirements=items,
        readiness_score=readiness(items),
        critical=critical(items),
        brief=build(items),
    )
