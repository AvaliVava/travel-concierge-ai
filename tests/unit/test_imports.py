import json
from pathlib import Path
import socket
import subprocess
import sys

import pytest

pytestmark = pytest.mark.unit


def test_all_installed_modules_import_without_configuration_or_network(tmp_path):
    repository = Path(__file__).resolve().parents[2]
    # The runner supplies an outside-checkout --basetemp for this gate.
    assert not tmp_path.resolve().is_relative_to(repository)
    verifier = repository / "automation" / "validation" / "verify_python_package.py"
    result = subprocess.run(
        [sys.executable, "-I", str(verifier), "--smoke"],
        cwd=tmp_path, text=True, capture_output=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["outside_checkout"] and report["isolated_python"]
    assert report["import_configuration_reads"] == 0
    assert report["import_network_activity"] == 0
    assert report["import_database_resources"] == 0
    assert report["runtime_smoke"]["readiness"] == 503


def test_offline_fixture_rejects_application_connections():
    with socket.socket() as connection:
        with pytest.raises(AssertionError, match="Offline test attempted network"):
            connection.connect(("127.0.0.1", 5432))
    with pytest.raises(AssertionError, match="Offline test attempted network"):
        socket.getaddrinfo("example.invalid", 443)
