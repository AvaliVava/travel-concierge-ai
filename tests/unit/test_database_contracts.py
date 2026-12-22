"""Offline domain, metadata, migration-target and readiness contracts."""
import json
from unittest.mock import Mock, patch

import pytest
from sqlalchemy import DateTime, String, Uuid

from travel_concierge_database import readiness
from travel_concierge_database.migration import (
    Allocation, MigrationError, MigrationSettings, run_migration,
    supported_head, validate_migration_target, verify_allocation,
)
from travel_concierge_database.models import Base, TripDraft
from travel_concierge_domain.trips import create_draft, normalize_label

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("value", [None, 1, True, "", " \t\n", "a" * 121])
def test_domain_rejects_invalid_labels_before_repository_use(value):
    repository = Mock()
    with pytest.raises(ValueError):
        create_draft(repository, value)
    repository.create.assert_not_called()


@pytest.mark.parametrize("value", ["Synthetic trip alpha", "  Synthetic trip alpha  ", "\U0001f30d" * 120])
def test_domain_trims_and_counts_unicode_codepoints(value):
    assert normalize_label(value) == value.strip()


def test_metadata_is_only_the_approved_table_and_named_constraints():
    assert set(Base.metadata.tables) == {"public.trip_drafts", "public.accounts"}
    table = TripDraft.__table__
    assert list(table.c.keys()) == ["id", "label", "created_at"]
    assert all(not c.nullable for c in table.c)
    assert isinstance(table.c.id.type, Uuid) and table.c.id.server_default is None
    assert isinstance(table.c.label.type, String) and table.c.label.type.length == 120
    assert isinstance(table.c.created_at.type, DateTime) and table.c.created_at.type.timezone
    assert str(table.c.created_at.server_default.arg) == "CURRENT_TIMESTAMP"
    assert {c.name for c in table.constraints} == {"pk_trip_drafts", "ck_trip_drafts_label_length"}
    assert not table.indexes


def test_packaged_revision_chain_and_offline_sql_need_no_configuration():
    assert supported_head() == "20261221_0002"
    assert run_migration("heads") == "20261221_0002"
    assert "20261201_0001" in run_migration("history")
    sql = run_migration("sql")
    for statement in ("CREATE TABLE public.trip_drafts", "VARCHAR(120)", "TIMESTAMP WITH TIME ZONE", "CURRENT_TIMESTAMP",
                      "ck_trip_drafts_label_length", "GRANT SELECT, INSERT", "GRANT SELECT ON TABLE public.alembic_version"):
        assert statement in sql


@pytest.fixture
def allocation():
    return Allocation("travel_concierge_test_" + "a" * 32, "b" * 32, 18000,
                      "tc_migration", "127.0.0.1", 5432, "7714354641624707115")


@pytest.mark.parametrize("change", [{"database": "travel_concierge_dev"}, {"username": "tc_api"},
                                    {"host": "example.invalid"}, {"port": 5433}, {"database": "travel_concierge_test_" + "c" * 32}])
def test_migration_rejects_wrong_target_offline(allocation, dsn_factory, change):
    values = dict(username=allocation.owner, database=allocation.database)
    values.update(change)
    with pytest.raises((MigrationError, ValueError)):
        validate_migration_target(dsn_factory(**values), allocation)


@pytest.mark.parametrize("action", ["upgrade", "downgrade", "check", "stamp"])
def test_unguarded_online_commands_are_rejected_without_network(action):
    with pytest.raises(MigrationError) as error:
        run_migration(action)
    assert "://" not in str(error.value)


def test_migration_settings_require_own_variable_without_api_fallback(monkeypatch, dsn_factory):
    monkeypatch.delenv("MIGRATION_DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", dsn_factory())
    with pytest.raises(ValueError):
        MigrationSettings()


@pytest.mark.parametrize("change", [{"database": "travel_concierge_dev"}, {"database_oid": 0}, {"owner": "tc_api"},
                                    {"allocation_id": "prefix-is-not-proof"}, {"host": "outside.invalid"}])
def test_malformed_allocation_records_fail_closed(tmp_path, allocation, change):
    from dataclasses import asdict
    value = asdict(allocation)
    value.update(change)
    record = tmp_path / "allocation.json"
    record.write_text(json.dumps(value))
    with pytest.raises(MigrationError):
        Allocation.read(record)


@pytest.mark.parametrize("column,value", [(0, "travel_concierge_dev"), (1, "tc_api"), (2, 18001),
                                         (3, "tc_test_allocator"), (4, "different-marker"), (5, 170000)])
def test_ownership_oid_role_marker_and_server_are_verified_before_ddl(allocation, dsn_factory, column, value):
    from sqlalchemy.engine import make_url
    connection = Mock()
    connection.engine.url = make_url(dsn_factory(username=allocation.owner, database=allocation.database))
    row = [allocation.database, allocation.owner, allocation.database_oid, allocation.owner, allocation.marker, 180007]
    row[column] = value
    connection.execute.return_value.one.return_value = tuple(row)
    with pytest.raises(MigrationError):
        verify_allocation(connection, allocation)


@pytest.mark.parametrize("heads", [(), ("old",), ("unknown",), ("20261201_0001", "other")])
def test_readiness_rejects_missing_wrong_or_multiple_revisions(resources, heads):
    from unittest.mock import MagicMock
    resources.engine.connect.return_value = MagicMock()
    connection = resources.engine.connect.return_value.__enter__.return_value
    connection.execute.return_value.scalar_one.return_value = 1
    with patch.object(readiness.MigrationContext, "configure") as context, patch.object(readiness, "schema_matches") as schema:
        context.return_value.get_current_heads.return_value = heads
        assert readiness.database_ready(resources) is False
        schema.assert_not_called()
    resources.engine.connect.return_value.__exit__.assert_called_once()


@pytest.mark.parametrize("schema_valid", [False, True])
def test_readiness_checks_schema_and_releases_own_connection(resources, schema_valid):
    from unittest.mock import MagicMock
    resources.engine.connect.return_value = MagicMock()
    connection = resources.engine.connect.return_value.__enter__.return_value
    connection.execute.return_value.scalar_one.return_value = 1
    with patch.object(readiness.MigrationContext, "configure") as context, patch.object(readiness, "schema_matches", return_value=schema_valid):
        context.return_value.get_current_heads.return_value = ("20261221_0002",)
        with patch.object(readiness, "runtime_access_matches", return_value=True):
            assert readiness.database_ready(resources) is schema_valid
    resources.engine.connect.return_value.__exit__.assert_called_once()


def test_readiness_connection_failure_is_fail_closed(resources):
    resources.engine.connect.side_effect = RuntimeError("private-driver-sentinel")
    assert readiness.database_ready(resources) is False
