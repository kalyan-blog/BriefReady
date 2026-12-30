from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest
from fastapi import HTTPException
from google.genai import errors

from app.core.config import settings
from app.schemas.analysis import Extraction
from app.services import gemini_service as gemini

from .test_evidence import BAKERY, fixture


def test_retry_schema():
    client = Mock()
    fn = client.models.generate_content
    fn.side_effect = [SimpleNamespace(text="{"), SimpleNamespace(text="{}")]
    with pytest.raises(HTTPException, match="invalid structured"):
        gemini.structured(client, "extract", {}, Extraction)
    assert fn.call_count == 2
    schema = fn.call_args.kwargs["config"].response_json_schema
    assert "pattern" not in str(schema)
    assert "source_quote" in str(schema)
    fn.side_effect = [
        SimpleNamespace(text="{}"),
        SimpleNamespace(text=fixture()[0].model_dump_json()),
    ]
    assert gemini.structured(client, "extract", {}, Extraction) == fixture()[0]
    assert fn.call_count == 4


@pytest.mark.parametrize(
    "exc,code",
    [
        (httpx.ReadTimeout("timeout"), 504),
        (errors.APIError(429, {}), 429),
        (errors.APIError(503, {}), 502),
    ],
)
def test_provider_errors(exc, code):
    client = Mock()
    client.models.generate_content.side_effect = exc
    with pytest.raises(HTTPException) as failure:
        gemini.structured(client, "extract", {}, Extraction)
    assert failure.value.status_code == code
    assert client.models.generate_content.call_count == 1


def test_limits_and_failure_tracking(client, account, monkeypatch):
    assert client.post("analyze", json={"original_request": "  "}).status_code == 422
    body = {"original_request": BAKERY}
    assert client.post("analyze", json=body).status_code == 503
    assert client.get("usage").json()["failures"] == 1
    monkeypatch.setattr(settings(), "cooldown_seconds", 60)
    assert client.post("analyze", json=body).status_code == 429
    monkeypatch.setattr(settings(), "cooldown_seconds", 0)
    monkeypatch.setattr(settings(), "daily_quota", 1)
    assert client.post("analyze", json=body).status_code == 429
    assert client.get("usage").json()["attempts"] == 1
