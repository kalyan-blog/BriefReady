from fastapi import APIRouter

from app.core.dependencies import DB, Owner
from app.schemas.analysis import AnalysisInput
from app.services.extraction_service import analyze, usage
from app.services.samples import SAMPLES

router = APIRouter(tags=["Analysis"])


@router.post("/analyze")
def preview(data: AnalysisInput, db: DB, user: Owner):
    return analyze(db, user, data.original_request)


@router.get("/samples")
def samples(user: Owner):
    return (
        [{"title": title, "source": sample.source} for title, sample in SAMPLES.items()]
        if user.is_demo
        else []
    )


@router.get("/usage")
def daily_usage(db: DB, user: Owner):
    return usage(db, user.id, is_demo=user.is_demo)
