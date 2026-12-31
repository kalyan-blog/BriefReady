"""Live free-tier Gemini verification for BriefReady AI.

Tests three requirement documents (complete, incomplete, ambiguous/conflicting)
against the active direct Gemini API provider, verifies evidence spans, scoring,
clarification questions, brief generation, DB persistence, and cache reuse.
Never uses mocks or paid gateways. Always cleans up temporary test accounts.
"""

import argparse
import json
import re
import secrets
import shutil
import subprocess
import time
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import delete, select, text

from app.core.config import ROOT, settings
from app.database.session import SessionLocal
from app.main import app
from app.models import AnalysisRun, Project, User
from app.services import gemini_service

DOCUMENTS = {
    "complete": (
        "Build a marketing website for Alder Studio with a portfolio gallery, "
        "team bio page, and contact form. Include mobile-responsive layouts and "
        "WCAG AA contrast. Deliver by October 15, 2027. Approved budget is $4,000 USD. "
        "Alder Studio supplies final copy and photography by September 20, 2027. "
        "Acceptance requires the contact form to email studio@alder.example and all "
        "six pages to pass Lighthouse accessibility >= 90."
    ),
    "incomplete": (
        "Build a simple inventory dashboard for our two retail shops so staff can "
        "track stock levels and get low-stock alerts."
    ),
    "ambiguous": (
        "Build a bakery website with an online menu and maybe online payments later. "
        "I do not need a mobile app. Make it modern and fast, ready soon. "
        "Budget is $1,500 USD, or actually finance capped it at $1,100 USD. "
        "Finish in 3 weeks, or by next Friday."
    ),
}


def cleanup_temp_account(uid: UUID, email: str, neon: str | None) -> bool:
    """Verify both generated email and ID before deleting a temporary QA account."""
    if not re.fullmatch(r"live-ai-[0-9a-f]{16}@example\.com", email):
        raise RuntimeError(f"Refusing to delete unexpected email: {email}")
    if neon:
        lookup = text("SELECT id FROM neon_auth.user WHERE email=:email AND id=:uid")
        with SessionLocal() as db:
            if db.scalar(lookup, {"email": email, "uid": uid}) != uid:
                raise RuntimeError(f"Neon Auth temp identity mismatch for {uid}; aborting delete.")
        result = subprocess.run(
            [neon, "neon-auth", "user", "delete", str(uid), "--branch", settings().neon_branch_id],
            cwd=ROOT,
            check=False,
            timeout=45,
            capture_output=True,
            text=True,
        )
        with SessionLocal() as db:
            still_in_neon = db.scalar(lookup, {"email": email, "uid": uid})
        if result.returncode or still_in_neon:
            raise RuntimeError(
                f"Neon Auth cleanup failed for temp identity {uid}: rc={result.returncode}"
            )
    with SessionLocal.begin() as db:
        db.execute(delete(User).where(User.id == uid, User.email == email))
        remaining = db.scalar(select(User.id).where(User.id == uid))
        if remaining is not None:
            raise RuntimeError(f"App DB cleanup failed for temp identity {uid}.")
    return True


def verify_preview(label: str, source: str, data: dict) -> dict:
    preview = data["preview"]
    items = preview["requirements"]
    assert preview["model_name"] != "Curated sample (no AI)"
    for item in items:
        if item["status"] == "MISSING":
            assert item["source_quote"] is None
            assert item["evidence_start"] is None
        else:
            quote = item["source_quote"]
            start = item["evidence_start"]
            assert quote and start is not None
            assert source[start:].startswith(quote)
    counts = {
        s: sum(1 for r in items if r["status"] == s) for s in ("CONFIRMED", "UNCLEAR", "MISSING")
    }
    return {
        "document": label,
        "model": preview["model_name"],
        "reused": data.get("reused", False),
        "readiness_score": preview["readiness_score"],
        "counts": counts,
        "critical_missing": preview["critical"],
        "questions_count": sum(1 for r in items if r["clarification_question"]),
        "brief_objective": preview["brief"]["objective"],
        "brief_budget": preview["brief"]["budget"],
        "brief_timeline": preview["brief"]["timeline"],
        "token_usage": gemini_service.last_token_usage(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-db",
        action="store_true",
        help="Verify Gemini extraction/verification directly without writing DB records",
    )
    args = parser.parse_args()
    cfg = settings()
    if cfg.ai_provider != "gemini":
        raise SystemExit(f"BLOCKED: Expected AI_PROVIDER=gemini, got {cfg.ai_provider}.")
    if not gemini_service.is_configured(cfg):
        raise SystemExit(
            "BLOCKED: GEMINI_API_KEY is not configured. Set a free-tier Google AI Studio key in backend/.env."
        )

    neon = None
    if not args.skip_db and cfg.neon_auth_base_url:
        neon = shutil.which("neon") or shutil.which("neon.cmd")
        if (
            not neon
            or not (ROOT / ".neon").is_file()
            or not re.fullmatch(r"br-[a-z0-9-]+", cfg.neon_branch_id)
        ):
            raise SystemExit(
                "Neon Auth live verification needs a linked Neon CLI and NEON_BRANCH_ID for cleanup."
            )

    results = []
    if args.skip_db:
        from app.services.extraction_service import model_preview

        for label, source in DOCUMENTS.items():
            started = time.perf_counter()
            preview = model_preview(source)
            elapsed = round(time.perf_counter() - started, 2)
            row = verify_preview(label, source, {"preview": preview.model_dump(mode="json")})
            row["elapsed_seconds"] = elapsed
            results.append(row)
        print(json.dumps(results, indent=2))
        return

    email = f"live-ai-{secrets.token_hex(8)}@example.com"
    uid = None
    cleaned = False
    with TestClient(
        app,
        base_url="https://testserver/api/v1/",
        headers={"X-BriefReady": "1", "Origin": cfg.frontend_url},
    ) as client:
        assert client.get("health").status_code == 200
        try:
            reg = client.post(
                "auth/register",
                json={
                    "email": email,
                    "name": "Gemini Live QA",
                    "password": secrets.token_urlsafe(24),
                },
            )
            reg.raise_for_status()
            with SessionLocal() as db:
                uid = db.scalar(select(User.id).where(User.email == email))
                assert uid is not None
            for idx, (label, source) in enumerate(DOCUMENTS.items()):
                started = time.perf_counter()
                res = client.post("analyze", json={"original_request": source})
                elapsed = round(time.perf_counter() - started, 2)
                if not res.is_success:
                    raise SystemExit(f"FAILED ({label}): HTTP {res.status_code} - {res.text}")
                payload = res.json()
                row = verify_preview(label, source, payload)
                row["elapsed_seconds"] = elapsed
                saved = client.post("projects", json={**payload, "title": f"Live QA {label}"})
                saved.raise_for_status()
                pid = saved.json()["id"]
                with SessionLocal() as db:
                    assert db.get(Project, pid).original_request == source
                    runs = db.scalars(
                        select(AnalysisRun).where(AnalysisRun.project_id == pid)
                    ).all()
                    assert len(runs) == 1
                row["db_saved"] = True
                assert client.get(f"projects/{pid}/runs/1").is_success
                if label == "ambiguous":
                    cached = client.post("analyze", json={"original_request": source})
                    cached.raise_for_status()
                    assert cached.json()["reused"] is True
                    row["cache_reused"] = True
                assert client.delete(f"projects/{pid}").status_code == 204
                results.append(row)
                # Respect free-tier cooldown between analyses.
                if cfg.cooldown_seconds > 0 and idx < len(DOCUMENTS) - 1:
                    time.sleep(cfg.cooldown_seconds + 1)
        finally:
            if uid is not None:
                cleaned = cleanup_temp_account(uid, email, neon)
    print(json.dumps({"cleanup_verified": cleaned, "results": results}, indent=2))


if __name__ == "__main__":
    main()
