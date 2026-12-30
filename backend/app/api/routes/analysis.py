from fastapi import APIRouter

from app.core.dependencies import DB, Owner
from app.schemas.analysis import AnalysisInput
from app.services.extraction_service import analyze, usage

router = APIRouter(tags=["Analysis"])


@router.post("/analyze")
def preview(data: AnalysisInput, db: DB, user: Owner):
    return analyze(db, user.id, data.original_request)


@router.get("/usage")
def daily_usage(db: DB, user: Owner):
    return usage(db, user.id)
