"""The offline schema export must not discover settings or construct resources."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from sqlalchemy.engine import Engine

pytestmark = pytest.mark.unit
SCRIPT = Path(__file__).resolve().parents[2] / "automation/codegen/export_openapi.py"


def exporter():
    spec = importlib.util.spec_from_file_location("schema_export_tool", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_export_preserves_existing_routes_and_label_contract():
    document = exporter().export_document()
    assert set(document["paths"]) == {
        "/health/live", "/health/ready", "/api/v1/trips", "/api/v1/trips/{trip_id}",
        "/api/v1/accounts", "/api/v1/me",
    }
    label = document["components"]["schemas"]["TripDraftCreate"]["properties"]["label"]
    assert label["maxLength"] == 120
    assert document["components"]["schemas"]["TripDraftResponse"]["required"] == ["id", "label", "created_at"]


def test_export_never_reads_database_configuration_or_constructs_engine(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "must-not-be-read")
    original = os._Environ.__getitem__

    def guarded(environment, key):
        if key in {"APP_ENV", "DATABASE_URL", "MIGRATION_DATABASE_URL", "TEST_DATABASE_URL", "TEST_DATABASE_ADMIN_URL"}:
            raise AssertionError("Schema export read local configuration.")
        return original(environment, key)

    monkeypatch.setattr(os._Environ, "__getitem__", guarded)
    monkeypatch.setattr(Engine, "__init__", lambda *a, **k: pytest.fail("Schema export constructed an engine."))
    assert exporter().export_document()["openapi"].startswith("3.")


def test_schema_output_is_deterministic_and_excludes_synthetic_credentials(monkeypatch):
    module = exporter()
    canary = "schema_export_" + "private_canary"
    monkeypatch.setattr(module.secrets, "token_urlsafe", lambda _: canary)
    first = json.dumps(module.export_document(), sort_keys=True)
    assert canary not in first and "postgresql+psycopg://" not in first
    assert first == json.dumps(module.export_document(), sort_keys=True)


def test_export_cli_works_outside_checkout_without_services(tmp_path):
    destination = tmp_path / "openapi.json"
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(SCRIPT), "--output", str(destination)],
        cwd=tmp_path, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "" and result.stderr == ""
    assert json.loads(destination.read_text(encoding="utf-8"))["info"]["version"] == "0.1.0"
