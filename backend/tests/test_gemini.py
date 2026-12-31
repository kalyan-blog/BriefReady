from types import SimpleNamespace
from unittest.mock import Mock, patch

import httpx
import pytest
from fastapi import HTTPException
from google.genai import errors
from pydantic import SecretStr, ValidationError

from app.core.config import Settings, settings
from app.schemas.analysis import Extraction
from app.services import extraction_service
from app.services import gemini_service as gemini

from .conftest import signup
from .test_evidence import BAKERY, fixture


def test_retry_schema():
    client = Mock()
    fn = client.models.generate_content
    fn.side_effect = [SimpleNamespace(text="{"), SimpleNamespace(text="{}")]
    with pytest.raises(HTTPException, match="invalid structured"):
        gemini.structured(client, "extract", {}, Extraction)
    assert fn.call_count == 2
    schema = fn.call_args.kwargs["config"].response_json_schema
    schema_text = str(schema)
    for forbidden in ("pattern", "minLength", "maxLength", "minItems", "maxItems", "title"):
        assert f"'{forbidden}'" not in schema_text
    assert "source_quote" in schema_text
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
        (errors.APIError(401, {}), 503),
        (errors.APIError(403, {}), 503),
        (errors.APIError(404, {}), 503),
        (errors.APIError(400, {}), 502),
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
    extraction_service.clear_cache()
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


def test_gateway_denial_is_actionable(monkeypatch):
    monkeypatch.setattr(settings(), "ai_provider", "neon_ai_gateway")
    monkeypatch.setattr(settings(), "neon_ai_gateway_base_url", "https://gateway.example.com")
    client = Mock()
    client.models.generate_content.side_effect = errors.APIError(403, {})
    with pytest.raises(HTTPException) as failure:
        gemini.structured(client, "extract", {}, Extraction)
    assert failure.value.status_code == 503
    assert "plan" in failure.value.detail
    assert client.models.generate_content.call_count == 1


def test_direct_gemini_ignores_gateway_env(monkeypatch):
    monkeypatch.setattr(settings(), "ai_provider", "gemini")
    monkeypatch.setattr(settings(), "neon_ai_gateway_base_url", "https://gateway.example.com")
    monkeypatch.setattr(settings(), "neon_ai_gateway_token", SecretStr("unused-gateway-token"))
    monkeypatch.setattr(settings(), "gemini_api_key", SecretStr(""))
    assert not gemini.is_configured()
    with pytest.raises(HTTPException) as failure:
        gemini.generate(BAKERY)
    assert failure.value.status_code == 503
    assert "Gemini API key" in failure.value.detail


def test_direct_gemini_client_options_and_usage(monkeypatch):
    monkeypatch.setattr(settings(), "ai_provider", "gemini")
    monkeypatch.setattr(settings(), "gemini_api_key", SecretStr("test-gemini-key"))
    monkeypatch.setattr(settings(), "gemini_model", "gemini-3.5-flash-lite")
    monkeypatch.setattr(settings(), "neon_ai_gateway_base_url", "https://gateway.example.com")
    monkeypatch.setattr(settings(), "neon_ai_gateway_token", SecretStr("unused-gateway-token"))
    extraction, verdicts = fixture()
    verification_json = (
        '{"verdicts":['
        + ",".join(f'{{"index":{i},"result":"{v}"}}' for i, v in verdicts.items())
        + "]}"
    )
    meta = SimpleNamespace(
        prompt_token_count=100,
        candidates_token_count=50,
        thoughts_token_count=0,
        total_token_count=150,
    )
    mock_client = Mock()
    mock_client.__enter__ = Mock(return_value=mock_client)
    mock_client.__exit__ = Mock(return_value=False)
    mock_client.models.generate_content.side_effect = [
        SimpleNamespace(text=extraction.model_dump_json(), usage_metadata=meta),
        SimpleNamespace(text=verification_json, usage_metadata=meta),
    ]
    with patch("app.services.gemini_service.genai.Client", return_value=mock_client) as factory:
        got_extraction, got_verdicts = gemini.generate(BAKERY)
    kwargs = factory.call_args.kwargs
    assert kwargs["api_key"] == "test-gemini-key"
    assert kwargs["http_options"].base_url is None
    assert kwargs["http_options"].headers is None
    assert got_extraction == extraction
    assert got_verdicts == verdicts
    assert gemini.last_token_usage()["input_tokens"] == 200
    assert gemini.last_token_usage()["output_tokens"] == 100
    assert gemini.last_token_usage()["calls"] == 2


def test_per_user_cache_reuse_and_isolation(client, monkeypatch):
    extraction_service.clear_cache()
    calls = {"count": 0}

    def counted(source):
        calls["count"] += 1
        return fixture(source)

    monkeypatch.setattr(gemini, "generate", counted)
    signup(client)
    first = client.post("analyze", json={"original_request": BAKERY})
    assert first.status_code == 200
    assert first.json()["reused"] is False
    assert calls["count"] == 1
    second = client.post("analyze", json={"original_request": BAKERY})
    assert second.status_code == 200
    assert second.json()["reused"] is True
    assert calls["count"] == 1
    stats = client.get("usage").json()
    assert stats["attempts"] == 1
    assert stats["cached"] == 1
    # Cached preview is still approvable and isolated to the same owner.
    saved = client.post("projects", json={**second.json(), "title": "Cached bakery"})
    assert saved.status_code == 201
    # Explicit reanalysis bypasses the cache.
    re = client.post(
        f"projects/{saved.json()['id']}/reanalyze", json={"revision": saved.json()["revision"]}
    )
    assert re.status_code == 200
    assert calls["count"] == 2
    # A different user must never receive the first user's cached preview.
    signup(client)
    other = client.post("analyze", json={"original_request": BAKERY})
    assert other.status_code == 200
    assert other.json()["reused"] is False
    assert calls["count"] == 3


def test_production_config_requires_direct_gemini_key(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    base = {
        "database_url": "postgresql+psycopg://user:pass@host/db?sslmode=require",
        "secret_key": "x" * 32,
        "environment": "production",
        "frontend_url": "https://briefready.example.com",
        "neon_ai_gateway_base_url": "https://gateway.example.com",
        "neon_ai_gateway_token": "tok",
    }
    with pytest.raises(ValidationError, match="GEMINI_API_KEY"):
        Settings(_env_file=None, **base)
    cfg = Settings(_env_file=None, **base, gemini_api_key="test-key")
    assert cfg.ai_provider == "gemini"
    assert cfg.gemini_model == "gemini-3.5-flash-lite"


def test_health_reports_ai_configuration(client):
    data = client.get("health").json()
    assert data["status"] == "ok"
    assert data["ai_provider"] == "gemini"
    assert data["ai_configured"] is False
    assert data["ai_model"] == "fixture-model"


def test_health_only_reports_a_valid_short_render_revision(client, monkeypatch):
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abc12345" * 5)
    assert client.get("health").json()["revision"] == "abc12345abc1"
    monkeypatch.setenv("RENDER_GIT_COMMIT", "unexpected value")
    assert "revision" not in client.get("health").json()


def test_provider_schema_strips_state_explosion_keywords():
    from app.schemas.analysis import Verification

    for model_cls in (Extraction, Verification):
        schema = gemini.provider_schema(model_cls)
        rendered = str(schema)
        for forbidden in gemini.STRIP_SCHEMA_KEYS:
            assert f"'{forbidden}'" not in rendered
        assert "properties" in schema
