from copy import deepcopy

import pytest
from sqlalchemy import select

from app.database.session import SessionLocal
from app.models import AnalysisRun
from app.services import gemini_service, project_service

from .conftest import signup
from .test_evidence import BAKERY, fixture


@pytest.fixture
def approval(client, account, monkeypatch):
    monkeypatch.setattr(gemini_service, "generate", fixture)
    response = client.post("analyze", json={"original_request": BAKERY})
    assert response.status_code == 200, response.text
    assert client.get("projects").json() == []
    return {**response.json(), "title": "Bakery"}


def test_review(client, approval):
    tampered = deepcopy(approval)
    tampered["preview"]["requirements"][0]["status"] = "MISSING"
    assert client.post("projects", json=tampered).status_code == 409
    response = client.post("projects", json=approval)
    assert response.status_code == 201, response.text
    assert client.post("projects", json=approval).status_code == 409
    p = response.json()
    path = "projects/" + p["id"]
    assert client.get(path).json()["original_request"] == BAKERY
    assert client.get("projects").json()[0]["runs"] == 1
    assert p["brief"]["readiness_score"] == 49.2
    r = p["requirements"][2]
    url = "requirements/" + r["id"]
    edit = {
        "requirement_text": "No payments in scope",
        "user_status_override": "CONFIRMED",
        "revision": p["revision"],
    }
    p = client.put(url, json=edit).json()
    assert p["requirements"][2]["user_modified"]
    assert p["requirements"][2]["ai_status"] == "UNCLEAR"
    assert p["requirements"][2]["effective_status"] == "CONFIRMED"
    assert client.put(url, json=edit).status_code == 409
    content = p["brief"]["brief_content"] | {"objective": "Custom brief"}
    p = client.put(
        path + "/brief", json={"revision": p["revision"], "brief_content": content}
    ).json()
    qurl = path + "/questions/" + p["questions"][0]["id"]
    p = client.put(qurl, json={"revision": p["revision"], "is_answered": True}).json()
    p = client.post(path + "/reanalyze", json={"revision": p["revision"]}).json()
    assert len(p["history"]) == 2
    assert p["requirements"][2]["requirement_text"] == edit["requirement_text"]
    assert p["brief"]["objective"] == "Custom brief"
    assert any(q["is_answered"] for q in p["questions"])
    run = client.get(path + "/runs/1").json()
    assert run["analysis_result"]["requirements"][2]["status"] == "UNCLEAR"
    assert run["workspace_snapshot"]["brief"]["objective"] == "Custom brief"
    p = client.put(path, json={"title": "Site", "revision": p["revision"]}).json()
    assert p["title"] == "Site"
    assert client.delete(url + "?revision=" + str(p["revision"])).is_success
    assert client.delete(path).status_code == 204
    with SessionLocal() as db:
        assert not db.scalar(select(AnalysisRun).where(AnalysisRun.project_id == p["id"]))


def test_isolation(client, approval):
    p = client.post("projects", json=approval).json()
    path = "projects/" + p["id"]
    url = "requirements/" + p["requirements"][0]["id"]
    signup(client)
    assert client.get("projects").json() == []
    for endpoint in (path, path + "/brief", path + "/runs/1"):
        assert client.get(endpoint).status_code == 404
    assert client.delete(path).status_code == 404
    assert client.post(path + "/reanalyze", json={"revision": 1}).status_code == 404
    assert client.put(path, json={"title": "test", "revision": 1}).status_code == 404
    assert (
        client.put(
            path + "/brief", json={"brief_content": p["brief"]["brief_content"], "revision": 1}
        ).status_code
        == 404
    )
    assert (
        client.put(
            url, json={"requirement_text": "test", "user_status_override": None, "revision": 1}
        ).status_code
        == 404
    )
    assert client.delete(url + "?revision=1").status_code == 404


def test_rollback(client, approval, monkeypatch):
    original = project_service.sync

    def fail(db, project):
        original(db, project)
        raise RuntimeError("failed write")

    with monkeypatch.context() as patch:
        patch.setattr(project_service, "sync", fail)
        with pytest.raises(RuntimeError):
            client.post("projects", json=approval)
    assert client.get("projects").json() == []
    assert client.post("projects", json=approval).status_code == 201
