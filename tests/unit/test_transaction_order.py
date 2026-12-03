"""E1/E2: real HTTP orchestration with explicit offline transaction spies."""
import ast
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import Mock
from uuid import UUID

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.exc import OperationalError

from travel_concierge_api.api.dependencies import AppDependencies
from travel_concierge_api.api.v1 import trips
from travel_concierge_api.main import create_app
from travel_concierge_database.models import TripDraft
from travel_concierge_database.repositories.trips import TripDraftRepository
from travel_concierge_domain.trips import TripDraftData

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("failure", [None, "after_flush", "commit"])
def test_http_success_follows_commit_and_failures_cleanup(settings, resources, monkeypatch, failure):
    order = []
    data = TripDraftData(UUID(int=1), "Synthetic ordering trip", datetime(2026, 12, 2, tzinfo=timezone.utc))

    class SessionSpy:
        def begin(self):
            return self
        def __enter__(self):
            order.append("begin")
        def __exit__(self, kind, value, traceback):
            if kind is not None:
                order.append("transaction_rollback")
            else:
                order.append("commit_started")
                if failure == "commit":
                    raise OperationalError("private-commit-value", {}, Exception("private-driver-value"))
                order.append("commit_completed")
        def rollback(self):
            order.append("cleanup_rollback")
        def close(self):
            order.append("session_closed")

    def allocate():
        order.append("session_created")
        return SessionSpy()

    def create(repository, label):
        order.append("repository_flushed")
        if failure == "after_flush":
            raise RuntimeError("private-after-flush-value")
        return data

    repository = Mock(side_effect=lambda session: Mock(create=lambda label: create(session, label)))
    monkeypatch.setattr(trips, "TripDraftRepository", repository)
    resources.session_factory.side_effect = allocate
    app = create_app(settings, dependencies=AppDependencies(resource_factory=lambda settings: resources))

    async def observe(scope, receive, send):
        async def recorded(message):
            if message["type"] == "http.response.start":
                order.append("http_" + str(message["status"]))
                if message["status"] == 201:
                    assert "commit_completed" in order
            await send(message)
        await app(scope, receive, recorded)

    with TestClient(observe) as client:
        response = client.post("/api/v1/trips", json={"label": data.label})
    assert resources.session_factory.call_count == repository.call_count == 1
    assert order.index("repository_flushed") > order.index("begin")
    assert order.count("cleanup_rollback") == order.count("session_closed") == 1
    assert order.index("cleanup_rollback") < order.index("session_closed")
    if failure is None:
        assert response.status_code == 201
        assert order.index("commit_completed") < order.index("http_201")
    else:
        assert response.status_code == (503 if failure == "commit" else 500)
        assert "http_201" not in order and "commit_completed" not in order
        assert "private-" not in response.text
        assert response.json()["error"]["code"] == ("database_unavailable" if failure == "commit" else "internal_error")
        if failure == "after_flush":
            assert "transaction_rollback" in order
    UUID(response.headers["X-Request-ID"])


def test_repository_flush_refresh_and_projection_never_commit():
    session = Mock()
    row = None
    def flush():
        nonlocal row
        row = session.add.call_args.args[0]
        row.id = UUID(int=3)
        row.created_at = datetime(2026, 12, 2, tzinfo=timezone.utc)
    session.flush.side_effect = flush
    data = TripDraftRepository(session).create("Synthetic repository trip")
    assert isinstance(row, TripDraft) and isinstance(data, TripDraftData)
    assert data.id == row.id and data.created_at == row.created_at
    session.flush.assert_called_once_with()
    session.refresh.assert_called_once_with(row)
    session.commit.assert_not_called()
    with pytest.raises(FrozenInstanceError):
        data.label = "mutated"


def test_repository_missing_get_and_domain_import_boundary():
    session = Mock()
    session.get.return_value = None
    assert TripDraftRepository(session).get(UUID(int=4)) is None
    session.flush.assert_not_called()
    session.commit.assert_not_called()
    import travel_concierge_domain.trips as domain
    tree = ast.parse(Path(domain.__file__).read_text())
    roots = {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    assert not roots.intersection({"sqlalchemy", "fastapi", "travel_concierge_database", "travel_concierge_api"})


def test_live_collection_reads_no_credentials_or_network(tmp_path):
    repository = Path(__file__).resolve().parents[2]
    code = r'''
import os,sys
from pathlib import Path
import platform
# Windows platform.machine() can invoke cmd/ver; cache that stdlib probe before
# guarding application/test collection. No database configuration is read.
platform.machine()
os.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
def audit(event,args):
    if event in {'socket.connect','socket.bind','socket.getaddrinfo','subprocess.Popen'}:
        raise AssertionError('Collection attempted network/process work.')
    if event=='open' and isinstance(args[0],(str,bytes)):
        path=Path(os.fsdecode(args[0]))
        if '.secrets' in path.parts or path.name.startswith('.env') or path.name in {'allocation.json','suite.json'}:
            raise AssertionError('Collection attempted to read live configuration.')
sys.addaudithook(audit)
import pytest
raise SystemExit(pytest.main(['tests/integration','--collect-only','-q']))
'''
    result = subprocess.run([sys.executable, "-I", "-B", "-c", code], cwd=repository,
                            text=True, capture_output=True, timeout=30)
    assert result.returncode == 0, "Live collection violated isolation or failed."
    assert "collected" in result.stdout


def test_explicit_live_request_without_targets_fails_instead_of_skipping():
    repository = Path(__file__).resolve().parents[2]
    result = subprocess.run([
        sys.executable, "-B", "-m", "pytest",
        "tests/integration/test_checkpoint_2e.py::test_e3_independent_commit_and_recreated_application",
        "-q", "--tb=short", "--show-capture=no",
    ], cwd=repository, capture_output=True, text=True, timeout=30)
    assert result.returncode == 1
    assert "explicit fresh 2E suite manifest is required" in result.stdout
    assert re.search(r"\b[1-9][0-9]* skipped\b", result.stdout) is None
