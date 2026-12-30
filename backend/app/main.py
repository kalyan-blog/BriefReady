from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import analysis, auth, brief, health, projects, requirements
from app.core.config import settings

cfg = settings()
app = FastAPI(title="BriefReady AI", version="1.0.0")


@app.middleware("http")
async def protect(request: Request, call_next):
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        if (
            request.headers.get("origin", cfg.frontend_url) != cfg.frontend_url
            or request.headers.get("x-briefready") != "1"
        ):
            return JSONResponse({"detail": "Request origin could not be verified."}, 403)
        if int(request.headers.get("content-length", "0")) > 2_000_000:
            return JSONResponse({"detail": "Request too large."}, 413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=[cfg.frontend_url],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-BriefReady"],
)


@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError):
    error = exc.errors()[0]
    return JSONResponse(
        {"detail": f"Invalid {error['loc'][-1]}. Check the value and try again."}, 422
    )


@app.exception_handler(SQLAlchemyError)
async def unavailable(request: Request, exc: SQLAlchemyError):
    return JSONResponse({"detail": "Database unavailable. Please retry shortly."}, 503)


@app.exception_handler(Exception)
async def unexpected(request: Request, exc: Exception):
    return JSONResponse({"detail": "The request could not be completed. Please retry."}, 500)


for module in (health, auth, projects, analysis, brief, requirements):
    app.include_router(module.router, prefix="/api/v1")
