"""Actual FastAPI dependencies and RS256 verification with offline transaction spies."""
from contextlib import contextmanager
from types import SimpleNamespace
from uuid import UUID

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.exc import OperationalError

from travel_concierge_api.api.dependencies import AppDependencies
from travel_concierge_api.api.v1 import accounts
from travel_concierge_api.main import create_app
from travel_concierge_domain.accounts import AccountBootstrap, AccountData

pytestmark = pytest.mark.contract


@pytest.fixture
def account_api(settings, resources, account_identity, monkeypatch):
    state = SimpleNamespace(events=[], rows={}, failure=None, sessions=[])
    class Session:
        active = False
        @contextmanager
        def begin(self):
            state.events.append("begin")
            self.active = True
            try:
                yield self
                if state.failure == "commit":
                    raise OperationalError("private-commit-value", {}, Exception("private-driver-value"))
                state.events.append("committed")
            except BaseException:
                state.events.append("rolled_back")
                raise
            finally:
                self.active = False
        def rollback(self):
            state.events.append("cleanup")
        def close(self):
            state.events.append("closed")
    class Repository:
        def __init__(self, session):
            self.session = session
        def get(self, issuer, subject):
            assert self.session.active
            state.events.append("lookup")
            return state.rows.get((issuer, subject))
        def create_or_get(self, issuer, subject):
            assert self.session.active
            state.events.append("insert")
            if state.failure == "repository":
                raise RuntimeError("private-repository-value")
            key = issuer, subject
            created = key not in state.rows
            state.rows.setdefault(key, AccountData(UUID(int=len(state.rows) + 1), True))
            return AccountBootstrap(state.rows[key], created)
    def allocate():
        s = Session()
        state.sessions.append(s)
        return s
    resources.session_factory.side_effect = allocate
    monkeypatch.setattr(accounts, "SqlAccountRepository", Repository)
    app = create_app(settings, dependencies=AppDependencies(
        resource_factory=lambda _: resources, access_token_verifier=account_identity.verifier()))
    state.app = app
    async def observe(scope, receive, send):
        async def checked(message):
            if message["type"] == "http.response.start" and message["status"] in {200, 201}:
                assert "committed" in state.events, "HTTP success preceded commit"
            await send(message)
        await app(scope, receive, checked)
    with TestClient(observe, raise_server_exceptions=False) as client:
        state.client = client
        yield state


def assert_error(response, status, code):
    assert response.status_code == status
    assert response.json()["error"]["code"] == code
    assert str(UUID(response.json()["request_id"])) == response.headers["x-request-id"]
    assert "private-" not in response.text


def test_bootstrap_repeat_and_read_minimal_response(account_api, account_identity):
    api = account_api
    headers = {"Authorization": "Bearer " + account_identity.token()}
    first = api.client.post("/api/v1/accounts", json={}, headers=headers)
    assert first.status_code == 201 and first.headers["location"] == "/api/v1/me"
    assert set(first.json()) == {"id"} and "committed" in api.events
    repeat = api.client.post("/api/v1/accounts", json={}, headers=headers)
    read = api.client.get("/api/v1/me", headers=headers)
    assert repeat.status_code == read.status_code == 200
    assert first.json() == repeat.json() == read.json()
    assert len(api.rows) == 1
    assert api.events.count("closed") == api.events.count("cleanup") == 3


@pytest.mark.parametrize("path,method,scope", [("/api/v1/accounts", "post", "account:bootstrap"),
                                             ("/api/v1/me", "get", "account:read")])
@pytest.mark.parametrize("invalid", ["missing", "scheme", "malformed", "expired", "scope", "similar_scope"])
def test_authentication_and_exact_scope_before_data_access(account_api, account_identity, path, method, scope, invalid):
    api = account_api
    api.rows[(account_identity.issuer, "control")] = AccountData(UUID(int=55), True)
    valid = {"Authorization": "Bearer " + account_identity.token("control", scope)}
    request = lambda headers: api.client.request(method, path, headers=headers, **({"json": {}} if method == "post" else {}))
    assert request(valid).status_code == 200
    api.events.clear(); api.sessions.clear()
    value = account_identity.token("control", scope)
    if invalid == "missing": headers = {}
    elif invalid == "scheme": headers = {"Authorization": "Basic " + value}
    elif invalid == "malformed": headers = {"Authorization": "Bearer malformed"}
    elif invalid == "expired": headers = {"Authorization": "Bearer " + account_identity.token("control", scope, iat=1, exp=2)}
    else: headers = {"Authorization": "Bearer " + account_identity.token("control", "openid" if invalid == "scope" else scope + ":similar")}
    response = request(headers)
    status = 403 if invalid in {"scope", "similar_scope"} else 401
    assert_error(response, status, "permission_denied" if status == 403 else "authentication_required")
    if status == 401: assert response.headers["www-authenticate"] == "Bearer"
    assert not api.events and not api.sessions
    assert request(valid).status_code == 200


@pytest.mark.parametrize("payload", [None, [], {"issuer": "private-spoof"}, {"subject": "private-spoof"},
                                     {"id": "private-spoof"}, {"active": True}, {"email": "private-spoof"}])
def test_strict_empty_bootstrap_body(account_api, account_identity, payload):
    headers = {"Authorization": "Bearer " + account_identity.token()}
    control = account_api.client.post("/api/v1/accounts", json={}, headers=headers)
    assert control.status_code == 201
    before = dict(account_api.rows)
    account_api.events.clear()
    response = account_api.client.post("/api/v1/accounts", content="null" if payload is None else None,
                                       json=payload if payload is not None else None, headers=headers)
    assert_error(response, 422, "validation_error")
    assert account_api.rows == before and "insert" not in account_api.events


def test_missing_account_read_and_disabled_account(account_api, account_identity):
    api = account_api
    headers = {"Authorization": "Bearer " + account_identity.token()}
    assert_error(api.client.get("/api/v1/me", headers=headers), 403, "account_required")
    assert not api.rows and "insert" not in api.events
    api.rows[(account_identity.issuer, "synthetic-account")] = AccountData(UUID(int=8), False)
    for method, path in [("get", "/api/v1/me"), ("post", "/api/v1/accounts")]:
        response = api.client.request(method, path, headers=headers, **({"json": {}} if method == "post" else {}))
        assert_error(response, 403, "permission_denied")
    assert api.rows[(account_identity.issuer, "synthetic-account")].active is False


@pytest.mark.parametrize("path,method", [("/api/v1/me", "get"), ("/api/v1/accounts", "post")])
def test_account_identifier_query_is_not_an_alternative_identity(account_api, account_identity, path, method):
    headers = {"Authorization": "Bearer " + account_identity.token()}
    assert account_api.client.post("/api/v1/accounts", json={}, headers=headers).status_code == 201
    control = account_api.client.request(method, path, headers=headers, **({"json": {}} if method == "post" else {}))
    assert control.status_code == 200
    before = dict(account_api.rows)
    account_api.events.clear()
    response = account_api.client.request(method, path + "?subject=private-spoof", headers={
        "Authorization": "Bearer " + account_identity.token(),
    }, **({"json": {}} if method == "post" else {}))
    assert_error(response, 422, "validation_error")
    assert account_api.rows == before and "private-spoof" not in response.text
    assert "lookup" not in account_api.events and "insert" not in account_api.events


@pytest.mark.parametrize("failure,status", [("repository", 500), ("commit", 503)])
def test_repository_or_commit_failure_rolls_back_and_never_returns_success(account_api, account_identity, failure, status):
    api = account_api
    api.failure = failure
    response = api.client.post("/api/v1/accounts", json={}, headers={"Authorization": "Bearer " + account_identity.token()})
    assert_error(response, status, "database_unavailable" if status == 503 else "internal_error")
    assert "committed" not in api.events and "rolled_back" in api.events
    assert api.events[-2:] == ["cleanup", "closed"]


def test_framework_native_malformed_json_policy_and_missing_verifier(account_api, account_identity):
    api = account_api
    malformed = api.client.post("/api/v1/accounts", content="{private-invalid", headers={"Content-Type": "application/json"})
    assert_error(malformed, 422, "validation_error")
    assert not api.rows and "insert" not in api.events
    api.app.state.dependencies = AppDependencies(resource_factory=lambda _: None)
    response = api.client.post("/api/v1/accounts", json={}, headers={"Authorization": "Bearer " + account_identity.token()})
    assert_error(response, 500, "internal_error")
    assert "insert" not in api.events
