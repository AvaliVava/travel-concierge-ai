"""Offline 2C guards. These tests never start Docker or connect to PostgreSQL."""
import importlib.util
import json
from pathlib import Path
import secrets
import sys
from unittest.mock import Mock

import pytest
from sqlalchemy.engine import URL

from travel_concierge_shared.database_targets import (
    DatabaseTargetError, local_target, require_target, require_allocated_test_target,
)

pytestmark = pytest.mark.unit
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("local_postgres_utility", ROOT / "automation/scripts/local_postgres.py")
utility = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = utility
spec.loader.exec_module(utility)


@pytest.fixture
def target_factory():
    def make(**changes):
        values = dict(drivername="postgresql+psycopg", username="tc_api", password=secrets.token_urlsafe(48), host="127.0.0.1", port=5432, database="travel_concierge_dev")
        values.update(changes)
        return URL.create(**values).render_as_string(hide_password=False)
    return make


@pytest.mark.parametrize("changes", [
    {"drivername": "postgresql"}, {"drivername": "sqlite"},
    {"host": "example.invalid"}, {"host": "0.0.0.0"}, {"host": None},
    {"username": None}, {"username": ""}, {"password": None}, {"password": " "},
    {"database": None}, {"database": " "}, {"port": None}, {"port": 0}, {"port": 65536},
    {"query": {"host": "example.invalid"}}, {"query": {"service": "outside"}},
])
def test_local_target_rejects_invalid_or_routed_urls(target_factory, changes):
    with pytest.raises(DatabaseTargetError) as error:
        local_target(target_factory(**changes))
    assert str(error.value) == "Invalid explicit local PostgreSQL target."


@pytest.mark.parametrize("value", ["", "not-a-url", "postgresql+psycopg://%ZZ", None])
def test_malformed_targets_are_sanitized(value):
    with pytest.raises(DatabaseTargetError):
        local_target(value)


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "::1"])
def test_supported_loopback_hosts(target_factory, host):
    assert local_target(target_factory(host=host)).host == host


@pytest.mark.parametrize("changes", [{"username": "tc_migration"}, {"database": "postgres"}, {"port": 5433}, {"host": "localhost"}])
def test_command_requires_exact_role_database_port_and_host(target_factory, changes):
    with pytest.raises(DatabaseTargetError, match="command's local identity"):
        require_target(target_factory(**changes), database="travel_concierge_dev", username="tc_api", port=5432)


def test_exact_target_is_accepted_without_secret_in_error(target_factory):
    value = target_factory()
    assert require_target(value, database="travel_concierge_dev", username="tc_api", port=5432).database == "travel_concierge_dev"


@pytest.mark.parametrize("allocation,target_name", [
    (None, "travel_concierge_test_" + "a" * 32),
    ("travel_concierge_dev", "travel_concierge_dev"),
    ("travel_concierge_test_" + "a" * 32, "travel_concierge_test_" + "b" * 32),
    ("travel_concierge_test_bad", "travel_concierge_test_bad"),
])
def test_prefix_or_development_name_cannot_authorize_cleanup(target_factory, allocation, target_name):
    with pytest.raises(DatabaseTargetError, match="exact, allocated"):
        require_allocated_test_target(target_factory(database=target_name), target_factory(), allocated_database=allocation)


def test_allocated_target_requires_same_server(target_factory):
    name = "travel_concierge_test_" + "c" * 32
    with pytest.raises(DatabaseTargetError):
        require_allocated_test_target(target_factory(database=name, port=5433), target_factory(), allocated_database=name)
    assert require_allocated_test_target(target_factory(database=name), target_factory(), allocated_database=name).database == name


@pytest.mark.parametrize("port", [0, 1, 1023, 65536, -1, True])
def test_invalid_host_port_is_rejected_before_binding(port):
    with pytest.raises(utility.LocalPostgresError, match="invalid_host_port"):
        utility.check_port(port)


def test_occupied_port_fails_closed(monkeypatch):
    probe = Mock()
    probe.__enter__ = Mock(return_value=probe)
    probe.__exit__ = Mock(return_value=False)
    probe.bind.side_effect = OSError("synthetic port in use")
    monkeypatch.setattr(utility.socket, "socket", Mock(return_value=probe))
    with pytest.raises(utility.LocalPostgresError, match="host_port_unavailable"):
        utility.check_port(5432)
    probe.bind.assert_called_once_with(("127.0.0.1", 5432))


def test_missing_configuration_is_sanitized(tmp_path, monkeypatch):
    monkeypatch.setattr(utility, "ENV_FILE", tmp_path / "absent.env")
    monkeypatch.setattr(utility, "ignored", lambda path: None)
    with pytest.raises(utility.LocalPostgresError, match="missing_or_invalid"):
        utility.load_config()


@pytest.fixture
def local_files(tmp_path, monkeypatch, target_factory):
    location = tmp_path / "private"
    location.mkdir()
    passwords = {role: secrets.token_urlsafe(48) for role in ("bootstrap", *utility.ROLES)}
    for role, value in passwords.items():
        (location / (role + "_password")).write_text(value + "\n", encoding="utf-8")
    config_path = tmp_path / "local.env"
    lines = ["LOCAL_POSTGRES_PORT=5432", "LOCAL_POSTGRES_ALLOCATION_ID=" + "a" * 32]
    for role, (key, database, username) in utility.ROLES.items():
        lines.append(key + "=" + target_factory(password=passwords[role], username=username, database=database))
    config_path.write_text("\n".join(lines), encoding="utf-8")
    monkeypatch.setattr(utility, "ENV_FILE", config_path)
    monkeypatch.setattr(utility, "SECRET_DIRECTORY", location)
    monkeypatch.setattr(utility, "ignored", lambda path: None)
    return config_path, location, passwords


def test_separate_configuration_loads_with_private_repr(local_files):
    config = utility.load_config()
    assert len(set(config.passwords.values())) == 4
    assert all(password not in repr(config) for password in config.passwords.values())
    assert set(config.targets) == set(utility.ROLES)


def test_reused_password_is_rejected(local_files):
    _, location, passwords = local_files
    (location / "allocator_password").write_text(passwords["api"], encoding="utf-8")
    with pytest.raises(utility.LocalPostgresError, match="credentials_not_separate"):
        utility.load_config()


def test_mismatched_url_secret_is_rejected(local_files):
    _, location, _ = local_files
    (location / "api_password").write_text(secrets.token_urlsafe(48), encoding="utf-8")
    with pytest.raises(utility.LocalPostgresError, match="credential_file_mismatch"):
        utility.load_config()


def test_existing_credentials_are_never_reinitialized(local_files, monkeypatch):
    monkeypatch.setattr(utility, "engine_check", lambda: None)
    monkeypatch.setattr(utility, "check_port", lambda port: None)
    monkeypatch.setattr(utility, "volume_info", lambda: None)
    monkeypatch.setattr(utility, "containers", lambda: [])
    with pytest.raises(utility.LocalPostgresError, match="existing_credentials_not_overwritten"):
        utility.initialize(5432)


def test_unowned_existing_volume_is_rejected(local_files, monkeypatch):
    monkeypatch.setattr(utility, "engine_check", lambda: None)
    monkeypatch.setattr(utility, "check_port", lambda port: None)
    monkeypatch.setattr(utility, "volume_info", lambda: {"Labels": {"owner": "unrelated"}})
    with pytest.raises(utility.LocalPostgresError, match="existing_volume_requires_review"):
        utility.initialize(5432)


def test_native_docker_error_is_not_exposed(monkeypatch):
    monkeypatch.setattr(utility.subprocess, "run", Mock(return_value=Mock(returncode=1, stderr="private-driver-sentinel", stdout="")))
    with pytest.raises(utility.LocalPostgresError) as error:
        utility.docker("info")
    assert "private-driver-sentinel" not in str(error.value)


@pytest.mark.parametrize("state,message,expected,accepted", [
    ("28P01", "private sentinel", "28P01", True),
    (None, "password authentication failed", "28P01", True),
    (None, "permission denied for database", "42501", True),
    (None, "connection refused", "28P01", False),
    (None, "connection timed out", "42501", False),
    ("08006", "password authentication failed", "28P01", False),
])
def test_connection_failures_require_the_expected_category(state, message, expected, accepted):
    error = RuntimeError(message)
    error.sqlstate = state
    assert utility.connection_failure_matches(error, expected) is accepted


@pytest.fixture
def compose_document(local_files):
    config = utility.load_config()
    return config, {
        "name": utility.PROJECT,
        "services": {"postgres": {
            "image": utility.IMAGE, "platform": "linux/amd64", "restart": "no",
            "ports": [{"host_ip": "127.0.0.1", "target": 5432, "published": "5432", "protocol": "tcp"}],
            "environment": {"PGDATA": "/var/lib/postgresql/18/docker"},
            "volumes": [{"type": "volume", "source": "postgres_data", "target": "/var/lib/postgresql"}],
            "labels": {"io.travel-concierge.owner": utility.PROJECT, "io.travel-concierge.allocation": config.allocation},
            "healthcheck": {"test": ["CMD-SHELL", "psql -c 'SELECT 1'"]},
        }},
        "volumes": {"postgres_data": {"name": utility.VOLUME, "external": True}},
        "secrets": {role + "_password": {} for role in ("bootstrap", *utility.ROLES)},
    }


@pytest.mark.parametrize("host", ["0.0.0.0", "::", "localhost", ""])
def test_compose_refuses_non_ipv4_loopback_binding(compose_document, host):
    config, document = compose_document
    document["services"]["postgres"]["ports"][0]["host_ip"] = host
    with pytest.raises(utility.LocalPostgresError, match="unsafe_database_port"):
        utility.validate_compose(document, config)


@pytest.mark.parametrize("change", ["port", "image", "mount", "restart", "health", "project"])
def test_compose_changes_to_critical_contracts_are_rejected(compose_document, change):
    config, document = compose_document
    service = document["services"]["postgres"]
    if change == "port":
        service["ports"][0]["published"] = "5433"
    elif change == "image":
        service["image"] = "postgres:17"
    elif change == "mount":
        service["volumes"][0]["target"] = "/var/lib/postgresql/data"
    elif change == "restart":
        service["restart"] = "always"
    elif change == "health":
        service["healthcheck"]["test"] = ["CMD", "true"]
    else:
        document["name"] = "unrelated"
    with pytest.raises(utility.LocalPostgresError):
        utility.validate_compose(document, config)


def test_preflight_refuses_unowned_volume_before_port_or_start(compose_document, monkeypatch):
    config, document = compose_document
    monkeypatch.setattr(utility, "engine_check", lambda: None)
    monkeypatch.setattr(utility, "compose", lambda *args: json.dumps(document))
    monkeypatch.setattr(utility, "volume_info", lambda: {"Labels": {"io.travel-concierge.owner": "unrelated"}})
    port = Mock()
    monkeypatch.setattr(utility, "check_port", port)
    with pytest.raises(utility.LocalPostgresError, match="existing_volume_not_owned"):
        utility.preflight(config)
    port.assert_not_called()


def test_private_configuration_acl_failure_writes_no_secret(tmp_path, monkeypatch):
    destination = tmp_path / "local.env"
    monkeypatch.setattr(utility, "ENV_FILE", destination)
    monkeypatch.setattr(utility, "SECRET_DIRECTORY", tmp_path / "private")
    monkeypatch.setattr(utility, "engine_check", lambda: None)
    monkeypatch.setattr(utility, "check_port", lambda port: None)
    monkeypatch.setattr(utility, "volume_info", lambda: None)
    monkeypatch.setattr(utility, "containers", lambda: [])
    monkeypatch.setattr(utility, "ignored", lambda path: None)

    def deny_file_acl(path, *, directory=False):
        if not directory:
            assert path.read_bytes() == b""
            raise utility.LocalPostgresError("private_file_acl_failed")
    monkeypatch.setattr(utility, "secure_acl", deny_file_acl)
    with pytest.raises(utility.LocalPostgresError, match="private_file_acl_failed"):
        utility.initialize(5432)
    assert destination.read_bytes() == b""
