"""Offline HTTP mapping. Injected repositories are not PostgreSQL evidence."""
from datetime import datetime, timezone
from unittest.mock import MagicMock
from uuid import UUID

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.exc import IntegrityError, OperationalError, ProgrammingError, TimeoutError

from travel_concierge_api.api.dependencies import AppDependencies, get_session
from travel_concierge_api.api.v1 import trips
from travel_concierge_api.main import create_app
from travel_concierge_domain.trips import TripDraftData

pytestmark = pytest.mark.contract


@pytest.fixture
def draft_app(settings, resources, monkeypatch):
    data = TripDraftData(UUID(int=1), "Synthetic trip alpha", datetime(2026, 12, 1, tzinfo=timezone.utc))
    repository = MagicMock()
    repository.create.return_value = data
    repository.get.return_value = data
    monkeypatch.setattr(trips, "TripDraftRepository", lambda session: repository)
    session = MagicMock()
    app = create_app(settings, dependencies=AppDependencies(resource_factory=lambda settings: resources))
    app.dependency_overrides[get_session] = lambda: session
    yield app, repository, session
    app.dependency_overrides.clear()


def assert_safe_error(response, status, code):
    assert response.status_code == status
    body = response.json()
    assert set(body) == {"error", "request_id"}
    assert set(body["error"]) == {"code", "message", "details"}
    assert body["error"]["code"] == code
    assert response.headers["X-Request-ID"] == body["request_id"]
    UUID(body["request_id"])
    assert "private-sentinel" not in response.text


def test_post_get_exact_contract_and_location(draft_app):
    app, repository, session = draft_app
    with TestClient(app) as client:
        post = client.post("/api/v1/trips", json={"label": "  Synthetic trip alpha  "})
        assert post.status_code == 201
        assert post.headers["Location"] == "/api/v1/trips/" + str(UUID(int=1))
        assert post.json() == {"id": str(UUID(int=1)), "label": "Synthetic trip alpha", "created_at": "2026-12-01T00:00:00Z"}
        get = client.get(post.headers["Location"])
        assert get.status_code == 200 and get.json() == post.json()
        assert post.headers["X-Request-ID"] != get.headers["X-Request-ID"]
    repository.create.assert_called_once_with("Synthetic trip alpha")
    assert session.begin.call_count == 2


@pytest.mark.parametrize("payload", [{}, {"label": None}, {"label": 1}, {"label": True}, {"label": ""}, {"label": " \t"},
                                    {"label": "x" * 121}, {"label": "synthetic", "private-sentinel": "private-sentinel"}])
def test_real_route_validation_precedes_persistence(draft_app, payload):
    app, repository, session = draft_app
    with TestClient(app) as client:
        assert_safe_error(client.post("/api/v1/trips", json=payload), 422, "validation_error")
    repository.create.assert_not_called()
    session.begin.assert_not_called()


def test_missing_draft_malformed_uuid_json_and_wrong_method(draft_app):
    app, repository, session = draft_app
    repository.get.return_value = None
    with TestClient(app) as client:
        assert_safe_error(client.get("/api/v1/trips/" + str(UUID(int=2))), 404, "not_found")
        assert_safe_error(client.get("/api/v1/trips/private-sentinel"), 422, "validation_error")
        assert_safe_error(client.post("/api/v1/trips", content="private-sentinel", headers={"Content-Type": "application/json"}), 422, "validation_error")
        wrong = client.delete("/api/v1/trips/" + str(UUID(int=2)))
        assert_safe_error(wrong, 405, "method_not_allowed")
        assert "GET" in wrong.headers["Allow"]


@pytest.mark.parametrize("exception,status,code", [
    (OperationalError("private-sentinel", {}, Exception("private-sentinel")), 503, "database_unavailable"),
    (TimeoutError("private-sentinel"), 503, "database_unavailable"),
    (IntegrityError("private-sentinel", {}, Exception("private-sentinel")), 500, "internal_error"),
    (ProgrammingError("private-sentinel", {}, Exception("private-sentinel")), 500, "internal_error"),
])
def test_storage_failures_have_sanitized_envelopes_without_retries(draft_app, exception, status, code, caplog):
    app, repository, session = draft_app
    repository.create.side_effect = exception
    with TestClient(app) as client:
        assert_safe_error(client.post("/api/v1/trips", json={"label": "Synthetic trip alpha"}), status, code)
    repository.create.assert_called_once()
    assert "private-sentinel" not in caplog.text


@pytest.mark.parametrize("state,status,code", [("42P01", 503, "database_unavailable"), ("42601", 500, "internal_error")])
def test_missing_required_table_is_unavailable_but_other_programming_faults_are_internal(draft_app, state, status, code):
    class DriverFault(Exception):
        sqlstate = state
    app, repository, session = draft_app
    repository.create.side_effect = ProgrammingError("private-sentinel", {}, DriverFault("private-sentinel"))
    with TestClient(app) as client:
        assert_safe_error(client.post("/api/v1/trips", json={"label": "Synthetic missing schema"}), status, code)
    repository.create.assert_called_once()
