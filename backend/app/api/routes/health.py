import os
import re

from fastapi import APIRouter
from sqlalchemy import text

from app.core.config import settings
from app.core.dependencies import DB
from app.services import gemini_service

router = APIRouter()


@router.get("/health")
def health(db: DB):
    db.execute(text("SELECT 1"))
    cfg = settings()
    result = {
        "status": "ok",
        "max_request_length": cfg.max_request_length,
        "ai_provider": cfg.ai_provider,
        "ai_configured": gemini_service.is_configured(cfg),
        "ai_model": cfg.gemini_model,
    }
    # Distinguish an older, healthy backend from the version just pushed to main.
    revision = os.getenv("RENDER_GIT_COMMIT", "")
    if re.fullmatch("[a-fA-F0-9]{40}", revision):
        result["revision"] = revision[:12]
    return result
