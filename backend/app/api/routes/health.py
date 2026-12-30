from fastapi import APIRouter
from sqlalchemy import text

from app.core.config import settings
from app.core.dependencies import DB

router = APIRouter()


@router.get("/health")
def health(db: DB):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "max_request_length": settings().max_request_length}
