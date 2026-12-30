"""Opt-in smoke check using the configured services, never the pytest fixtures."""

import argparse
import secrets
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from app.core.config import settings
from app.database.session import SessionLocal, engine
from app.main import app
from app.models import Project, User

SOURCE = "Build a bakery website with an online menu. I do not need online payment. Make it modern and finish quickly."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Send a single sample analysis to Gemini"
    )
    args = parser.parse_args()
    cfg = settings()
    if args.live and (not cfg.gemini_api_key.get_secret_value() or not cfg.gemini_model):
        raise SystemExit("Live analysis needs GEMINI_API_KEY and GEMINI_MODEL.")
    email = secrets.token_hex(16) + "@example.com"
    uid = None
    with TestClient(
        app,
        base_url="https://testserver/api/v1/",
        headers={"X-BriefReady": "1", "Origin": cfg.frontend_url},
    ) as client:
        assert client.get("health").status_code == 200
        try:
            response = client.post(
                "auth/register",
                json=dict(
                    email=email, name="BriefReady smoke check", password=secrets.token_urlsafe(24)
                ),
            )
            response.raise_for_status()
            with SessionLocal() as db:
                uid = db.scalar(select(User.id).where(User.email == email))
                assert uid is not None
            assert client.get("auth/me").json()["email"] == email
            assert client.get("projects").json() == []
            print(
                "Database and account checks passed.",
                "Neon host."
                if (engine.url.host or "").endswith(".neon.tech")
                else "Non-Neon or custom host.",
            )
            if args.live:
                result = client.post("analyze", json={"original_request": SOURCE})
                result.raise_for_status()
                preview = result.json()
                assert client.get("projects").json() == []
                items = preview["preview"]["requirements"]
                for r in items:
                    if r["status"] == "MISSING":
                        assert r["source_quote"] is None
                    else:
                        assert r["source_quote"] and r["source_quote"] in SOURCE
                assert any(
                    r["status"] == "CONFIRMED" and "menu" in r["requirement_text"].lower()
                    for r in items
                )
                assert not any(
                    r["status"] == "CONFIRMED" and "payment" in r["requirement_text"].lower()
                    for r in items
                )
                assert any(r["status"] == "MISSING" and r["category"] == "Budget" for r in items)
                result = client.post("projects", json={**preview, "title": "Bakery verification"})
                result.raise_for_status()
                pid = UUID(result.json()["id"])
                with SessionLocal() as db:
                    assert db.get(Project, pid).original_request == SOURCE
                assert client.get(f"projects/{pid}/runs/1").is_success
                assert client.delete(f"projects/{pid}").status_code == 204
                print("Gemini, evidence, project readback and deletion passed.")
            elif not cfg.gemini_api_key.get_secret_value() or not cfg.gemini_model:
                assert client.post("analyze", json={"original_request": SOURCE}).status_code == 503
                print("Missing credentials correctly return 503.")
            assert client.post("auth/logout").is_success
            assert client.get("auth/me").status_code == 401
        finally:
            if uid:
                with SessionLocal.begin() as db:
                    db.execute(delete(User).where(User.id == uid, User.email == email))


if __name__ == "__main__":
    main()
