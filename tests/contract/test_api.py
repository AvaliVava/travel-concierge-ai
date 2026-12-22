import json
import logging
from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from travel_concierge_api.api.dependencies import AppDependencies
from travel_concierge_api.main import create_app
from travel_concierge_shared.schemas.health import LivenessResponse
from travel_concierge_shared.schemas.trips import TripDraftCreate, TripDraftResponse

pytestmark = pytest.mark.contract


def make_app(settings, resources, probe=None):
    kwargs = {"resource_factory": lambda config: resources}
    if probe is not None:
        kwargs["readiness_probe"] = probe
    return create_app(settings, dependencies=AppDependencies(**kwargs))


def assert_error(response, status, code):
    assert response.status_code == status
    body = response.json()
    assert set(body) == {"error", "request_id"}
    assert set(body["error"]) == {"code", "message", "details"}
    assert body["error"]["code"] == code
    assert str(UUID(body["request_id"])) == response.headers["x-request-id"]
    return body


def test_liveness_does_not_touch_probe_or_session(settings, resources):
    def forbidden_probe(resource):
        raise AssertionError("Liveness must not call the probe")
    with TestClient(make_app(settings, resources, forbidden_probe)) as client:
        response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    resources.session_factory.assert_not_called()


@pytest.mark.parametrize("result,expected", [(False, 503), (True, 200), ("ready", 503), (1, 503), (None, 503)])
def test_readiness_requires_explicit_boolean_probe_evidence(settings, resources, result, expected):
    seen = []
    def probe(resource):
        seen.append(resource)
        return result
    with TestClient(make_app(settings, resources, probe)) as client:
        response = client.get("/health/ready")
    assert seen == [resources]
    if expected == 200:
        assert response.status_code == 200
        assert response.json() == {"status": "ready"}
    else:
        assert_error(response, 503, "not_ready")


def test_default_and_raising_probes_fail_closed(settings, resources, caplog):
    sentinel = "private-probe-exception-sentinel"
    def failing_probe(resource):
        raise RuntimeError(sentinel)
    for probe in (None, failing_probe):
        with TestClient(make_app(settings, resources, probe)) as client:
            response = client.get("/health/ready")
        assert_error(response, 503, "not_ready")
        assert sentinel not in response.text + caplog.text


def test_readiness_without_lifespan_does_not_call_probe(settings, resources):
    calls = []
    app = make_app(settings, resources, lambda resource: calls.append(resource) or True)
    response = TestClient(app).get("/health/ready")
    assert_error(response, 503, "not_ready")
    assert calls == []


def test_request_identifiers_are_server_generated_and_unique(settings, resources):
    with TestClient(make_app(settings, resources)) as client:
        supplied = str(uuid4())
        first = client.get("/health/live", headers={"X-Request-ID": supplied})
        second = client.get("/health/live")
    assert UUID(first.headers["x-request-id"]).version == 4
    assert first.headers["x-request-id"] != supplied
    assert first.headers["x-request-id"] != second.headers["x-request-id"]


@pytest.mark.parametrize("method,path,status,code", [
    ("get", "/absent", 404, "not_found"),
    ("post", "/health/live", 405, "method_not_allowed"),
])
def test_http_errors(settings, resources, method, path, status, code):
    with TestClient(make_app(settings, resources)) as client:
        response = getattr(client, method)(path)
    assert_error(response, status, code)
    if status == 405:
        assert "GET" in response.headers["allow"]


@pytest.mark.parametrize("failure", ["exception", "response_validation", "http_detail"])
def test_exception_and_response_errors_never_expose_values(settings, resources, caplog, failure):
    sentinel = "private-response-sentinel"
    app = make_app(settings, resources)
    @app.get("/_test/failure", response_model=LivenessResponse)
    def fail():
        if failure == "response_validation":
            return {"status": sentinel}
        if failure == "http_detail":
            raise HTTPException(status_code=503, detail=sentinel)
        raise RuntimeError(sentinel)
    with caplog.at_level(logging.INFO, logger="travel_concierge_api"):
        with TestClient(app) as client:
            response = client.get("/_test/failure")
    status, code = (503, "database_unavailable") if failure == "http_detail" else (500, "internal_error")
    assert_error(response, status, code)
    assert sentinel not in response.text + caplog.text


@pytest.fixture
def contract_app(settings, resources):
    app = make_app(settings, resources)
    @app.post("/_test/drafts/{trip_id}", response_model=TripDraftResponse)
    def validate_contract(trip_id: UUID, payload: TripDraftCreate):
        return TripDraftResponse(id=trip_id, label=payload.label, created_at=datetime(2026, 11, 10, tzinfo=timezone.utc))
    return app


@pytest.mark.parametrize("payload", [{}, {"label": None}, {"label": 42}, {"label": ""}, {"label": "  \t"}, {"label": "x" * 121}, {"label": "synthetic", "private-extra-key": "secret-value"}])
def test_invalid_draft_contracts_reject_without_echo(contract_app, payload):
    with TestClient(contract_app) as client:
        response = client.post("/_test/drafts/" + str(UUID(int=1)), json=payload)
    body = assert_error(response, 422, "validation_error")
    assert body["error"]["details"]
    assert "secret-value" not in response.text
    assert "private-extra-key" not in response.text
    assert "input" not in response.text


def test_invalid_path_and_json_have_project_error_contract(contract_app):
    with TestClient(contract_app) as client:
        path_error = client.post("/_test/drafts/private-path-value", json={"label": "synthetic"})
        json_error = client.post("/_test/drafts/" + str(UUID(int=1)), content="private-malformed-json", headers={"Content-Type": "application/json"})
    assert_error(path_error, 422, "validation_error")
    assert_error(json_error, 422, "validation_error")
    assert "private-path-value" not in path_error.text
    assert "private-malformed-json" not in json_error.text


def test_valid_contract_normalizes_label_and_timestamp(contract_app):
    with TestClient(contract_app) as client:
        response = client.post("/_test/drafts/" + str(UUID(int=1)), json={"label": "  Synthetic trip alpha  "})
    assert response.status_code == 200
    assert response.json() == {"id": str(UUID(int=1)), "label": "Synthetic trip alpha", "created_at": "2026-11-10T00:00:00Z"}


def test_logs_omit_query_paths_headers_and_exception_values(settings, resources, caplog):
    sentinel = "private-request-value"
    with caplog.at_level(logging.INFO, logger="travel_concierge_api"):
        with TestClient(make_app(settings, resources)) as client:
            client.get("/" + sentinel + "?token=" + sentinel, headers={"X-Request-ID": sentinel})
    records = [json.loads(record.message) for record in caplog.records if record.name == "travel_concierge_api"]
    assert len(records) == 1
    assert records[0]["route"] == "unmatched"
    assert sentinel not in json.dumps(records)


def test_openapi_routes_have_only_approved_account_foundation_scope(settings, resources):
    app = make_app(settings, resources)
    schema = app.openapi()
    assert set(schema["paths"]) == {"/health/live", "/health/ready", "/api/v1/trips", "/api/v1/trips/{trip_id}",
                                    "/api/v1/accounts", "/api/v1/me"}
    assert "ErrorResponse" in schema["components"]["schemas"]
    for route in ("/health/live", "/health/ready"):
        assert "503" in schema["paths"][route]["get"]["responses"]
    assert app.debug is False
