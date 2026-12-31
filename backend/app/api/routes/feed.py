import hmac
import time

import httpx
from fastapi import APIRouter, HTTPException, Request

from app.core.config import settings
from app.core.dependencies import DB, Owner
from app.core.security import authenticate

router = APIRouter(tags=["Realtime"])


@router.get("/project-feed")
def feed(request: Request, db: DB, user: Owner):
    cfg = settings()
    if not cfg.neon_realtime_url:
        return {"enabled": False}
    session = authenticate(request, db)
    secret = cfg.neon_realtime_secret.get_secret_value()
    if not secret or not cfg.neon_branch_id or not cfg.neon_function_host_suffix:
        raise HTTPException(503, "Project updates are not configured.")
    body = f"{user.id}.{session.id}.{int(time.time())}"
    signature = hmac.digest(secret.encode(), f"briefready:feed:{body}".encode(), "sha256").hex()
    url = f"https://{cfg.neon_branch_id}-projectfeed{cfg.neon_function_host_suffix}"
    db.commit()
    try:
        result = httpx.post(url, headers={"X-BriefReady-Feed": f"{body}.{signature}"}, timeout=12)
        result.raise_for_status()
        query = result.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(503, "Live updates are temporarily unavailable.") from None
    return {"enabled": True, "url": cfg.neon_realtime_url, "query": query}
