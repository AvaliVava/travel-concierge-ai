"""Offline account domain/repository and forward-migration safety tests."""
from dataclasses import FrozenInstanceError, replace
from unittest.mock import Mock, patch
from uuid import UUID

import pytest
from sqlalchemy.dialects import postgresql

from travel_concierge_database.migration import Allocation, MigrationError, run_migration
from travel_concierge_database.models.accounts import Account
from travel_concierge_database.repositories.accounts import SqlAccountRepository
from travel_concierge_domain.accounts import (
    AccountBootstrap, AccountData, AccountDisabled, AccountRequired, bootstrap_account, read_account,
)

pytestmark = pytest.mark.unit
ISSUER = "https://accounts.example.invalid/realms/synthetic"


@pytest.mark.parametrize("created", [True, False])
def test_domain_bootstrap_is_explicit_active_and_immutable(created):
    data = AccountData(UUID(int=1), True)
    repository = Mock()
    repository.create_or_get.return_value = AccountBootstrap(data, created)
    result = bootstrap_account(repository, ISSUER, "subject")
    assert result.account == data and result.created is created
    repository.create_or_get.assert_called_once_with(ISSUER, "subject")
    with pytest.raises(FrozenInstanceError):
        result.account.active = False


@pytest.mark.parametrize("operation", [bootstrap_account, read_account])
def test_disabled_account_never_reactivates(operation):
    repository = Mock()
    data = AccountData(UUID(int=1), False)
    repository.create_or_get.return_value = AccountBootstrap(data, False)
    repository.get.return_value = data
    with pytest.raises(AccountDisabled):
        operation(repository, ISSUER, "subject")
    repository.update.assert_not_called()


def test_missing_account_read_does_not_bootstrap():
    repository = Mock()
    repository.get.return_value = None
    with pytest.raises(AccountRequired):
        read_account(repository, ISSUER, "subject")
    repository.create_or_get.assert_not_called()


@pytest.mark.parametrize("issuer,subject", [("", "ok"), ("a" * 513, "ok"), (ISSUER, ""),
    (ISSUER, "a" * 256), (ISSUER, "with space"), (ISSUER, "\n"), (ISSUER, None)])
def test_incompatible_trusted_identity_does_not_reach_repository(issuer, subject):
    repository = Mock()
    with pytest.raises(ValueError, match="incompatible"):
        bootstrap_account(repository, issuer, subject)
    repository.create_or_get.assert_not_called()


@pytest.mark.parametrize("created", [True, False])
def test_postgresql_repository_uses_unique_conflict_target_and_no_commit(created):
    session = Mock()
    row = Account(id=UUID(int=4), issuer=ISSUER, subject="CaseSensitive", active=True)
    session.execute.return_value.scalar_one_or_none.side_effect = [row] if created else [None, row]
    result = SqlAccountRepository(session).create_or_get(ISSUER, "CaseSensitive")
    assert result == AccountBootstrap(AccountData(row.id, True), created)
    statement = session.execute.call_args_list[0].args[0].compile(dialect=postgresql.dialect())
    assert "ON CONFLICT ON CONSTRAINT uq_accounts_issuer_subject DO NOTHING" in str(statement)
    assert statement.params["issuer"] == ISSUER and statement.params["subject"] == "CaseSensitive"
    assert isinstance(statement.params["id"], UUID)
    assert "active" not in statement.params and "created_at" not in statement.params
    session.begin.assert_not_called()
    session.commit.assert_not_called()
    if not created:
        select = session.execute.call_args_list[1].args[0].compile(dialect=postgresql.dialect())
        assert "accounts.issuer =" in str(select) and "accounts.subject =" in str(select)
        assert select.params == {"issuer_1": ISSUER, "subject_1": "CaseSensitive"}


@pytest.mark.parametrize("issuer,subject", [(ISSUER, "CaseSensitive"), (ISSUER, "casesensitive"),
    (ISSUER + "-other", "CaseSensitive")])
def test_repository_read_preserves_exact_identity_values(issuer, subject):
    session = Mock()
    row = Account(id=UUID(int=5), issuer=issuer, subject=subject, active=True)
    session.execute.return_value.scalar_one_or_none.return_value = row
    assert SqlAccountRepository(session).get(issuer, subject) == AccountData(row.id, True)
    statement = session.execute.call_args.args[0].compile(dialect=postgresql.dialect())
    assert "accounts.issuer =" in str(statement) and "accounts.subject =" in str(statement)
    assert statement.params == {"issuer_1": issuer, "subject_1": subject}
    session.begin.assert_not_called()
    session.commit.assert_not_called()


@pytest.fixture
def account_catalog():
    """Otherwise-valid PostgreSQL reflection, including its duplicate UQ index."""
    catalog = Mock()
    catalog.get_columns.return_value = [dict(name=c.name, type=c.type, nullable=False,
        default=str(c.server_default.arg) if c.server_default is not None else None)
        for c in Account.__table__.columns]
    catalog.get_pk_constraint.return_value = dict(name="pk_accounts", constrained_columns=["id"])
    catalog.get_unique_constraints.return_value = [dict(name="uq_accounts_issuer_subject", column_names=["issuer", "subject"])]
    catalog.get_foreign_keys.return_value = []
    catalog.get_indexes.return_value = [dict(name="uq_accounts_issuer_subject", column_names=["issuer", "subject"],
        unique=True, duplicates_constraint="uq_accounts_issuer_subject")]
    catalog.get_check_constraints.return_value = [dict(name=c.name, sqltext=str(c.sqltext))
        for c in Account.__table__.constraints if hasattr(c, "sqltext")]
    connection = Mock()
    connection.execute.return_value.all.return_value = [("issuer", "C"), ("subject", "C")]
    from travel_concierge_database import readiness
    with patch.object(readiness, "inspect", return_value=catalog):
        assert readiness.account_schema_matches(connection) is True
        yield catalog, connection


@pytest.mark.parametrize("drift", ["foreign_key", "standalone_unique", "standalone_nonunique",
    "missing_backing_index", "wrong_index_columns", "wrong_index_name", "nonunique_backing", "unbound_index"])
def test_account_readiness_rejects_unapproved_relations_and_indexes(account_catalog, drift):
    from travel_concierge_database import readiness
    catalog, connection = account_catalog
    if drift == "foreign_key":
        catalog.get_foreign_keys.return_value = [dict(name="unexpected_account_fk", constrained_columns=["id"],
            referred_table="trip_drafts", referred_columns=["id"])]
    elif drift.startswith("standalone_"):
        catalog.get_indexes.return_value.append(dict(name="unexpected_account_index", column_names=["issuer"],
            unique=drift == "standalone_unique"))
    elif drift == "missing_backing_index":
        catalog.get_indexes.return_value = []
    else:
        index = catalog.get_indexes.return_value[0]
        key, value = {"wrong_index_columns": ("column_names", ["subject"]),
            "wrong_index_name": ("name", "unexpected_name"), "nonunique_backing": ("unique", False),
            "unbound_index": ("duplicates_constraint", None)}[drift]
        index[key] = value
    assert readiness.account_schema_matches(connection) is False


@pytest.mark.parametrize("purpose,action", [("checkpoint-2d", "upgrade"), ("checkpoint-2d", "check"),
                                           ("milestone-3e-accounts", "downgrade")])
def test_new_head_and_forward_only_guards_reject_before_engine_creation(dsn_factory, purpose, action):
    allocation = Allocation("travel_concierge_test_" + "a" * 32, "b" * 32, 99999,
                            "tc_migration", "127.0.0.1", 5432, "7714354641624707115", purpose)
    with patch("travel_concierge_database.migration.create_engine") as engine:
        with pytest.raises(MigrationError):
            run_migration(action, value=dsn_factory(database=allocation.database, username=allocation.owner), allocation=allocation)
        engine.assert_not_called()


def test_new_allocation_checks_actual_cluster_identifier(dsn_factory):
    from sqlalchemy.engine import make_url
    from travel_concierge_database.migration import verify_allocation
    allocation = Allocation("travel_concierge_test_" + "a" * 32, "b" * 32, 99999,
                            "tc_migration", "127.0.0.1", 5432, "7714354641624707115", "milestone-3e-accounts")
    connection = Mock()
    connection.engine.url = make_url(dsn_factory(database=allocation.database, username=allocation.owner))
    connection.execute.return_value.one.return_value = (allocation.database, allocation.owner, allocation.database_oid,
                                                       allocation.owner, allocation.marker, 180007)
    connection.execute.return_value.scalar_one.return_value = allocation.system_identifier
    verify_allocation(connection, allocation)
    connection.execute.return_value.scalar_one.return_value = "7714354641624707116"
    with pytest.raises(MigrationError, match="cluster identity"):
        verify_allocation(connection, allocation)


@pytest.mark.parametrize("change", [{"database": "travel_concierge_dev"},
    {"database": "travel_concierge_test_" + "c" * 32}, {"username": "tc_migration"},
    {"host": "localhost"}, {"port": 5433}])
def test_runtime_test_target_is_exact_before_connections(dsn_factory, change):
    import importlib.util
    from pathlib import Path
    file = Path(__file__).resolve().parents[1] / "integration/test_account_foundation.py"
    spec = importlib.util.spec_from_file_location("account_test_harness_contract", file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    allocation = Allocation("travel_concierge_test_" + "a" * 32, "b" * 32, 99999,
                            "tc_migration", "127.0.0.1", 5432, "7714354641624707115", "milestone-3e-accounts")
    values = dict(database=allocation.database, username="tc_api")
    module.validate_account_api_target(dsn_factory(**values), allocation)
    values.update(change)
    with pytest.raises(ValueError, match="recorded allocation"):
        module.validate_account_api_target(dsn_factory(**values), allocation)


@pytest.mark.parametrize("change", [{"database": "travel_concierge_dev"}, {"username": "tc_api"}, {"host": "example.invalid"}])
def test_harness_rejects_wrong_migration_url_before_connecting(tmp_path, dsn_factory, change, monkeypatch):
    from contextlib import nullcontext
    from dataclasses import asdict
    import importlib.util
    import json
    from pathlib import Path
    file = Path(__file__).resolve().parents[1] / "integration/test_account_foundation.py"
    spec = importlib.util.spec_from_file_location("account_target_guard_contract", file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    targets = {}
    for index, name in enumerate(["application", "legacy", "constraints"]):
        allocation = Allocation("travel_concierge_test_" + chr(ord('a') + index) * 32, "e" * 32,
                                99999 + index, "tc_migration", "127.0.0.1", 5432,
                                "7714354641624707115", "milestone-3e-accounts")
        record = tmp_path / (name + "-allocation.json")
        record.write_text(json.dumps(asdict(allocation)), encoding="utf-8")
        environment = tmp_path / (name + ".env")
        api = dsn_factory(database=allocation.database, username="tc_api")
        migration = dsn_factory(database=allocation.database, username="tc_migration")
        environment.write_text("APP_ENV=test\nDATABASE_URL=" + api + "\nMIGRATION_DATABASE_URL=" + migration + "\n", encoding="utf-8")
        targets[name] = dict(record=str(record), environment=str(environment))
    manifest = tmp_path / "account-suite.json"
    manifest.write_text(json.dumps(dict(system_identifier=allocation.system_identifier, targets=targets)), encoding="utf-8")
    owner = Mock(side_effect=lambda *args: nullcontext())
    monkeypatch.setattr(module.AccountHarness, "owner", owner)
    monkeypatch.setattr(module.AccountHarness, "migrate", Mock())
    module.AccountHarness(manifest, None)
    assert owner.call_count == 3
    owner.reset_mock()
    first = Allocation.read(Path(targets["application"]["record"]))
    values = dict(database=first.database, username=first.owner)
    values.update(change)
    path = Path(targets["application"]["environment"])
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(line if not line.startswith("MIGRATION_DATABASE_URL=")
        else "MIGRATION_DATABASE_URL=" + dsn_factory(**values) for line in lines) + "\n", encoding="utf-8")
    with pytest.raises((ValueError, MigrationError)) as error:
        module.AccountHarness(manifest, None)
    assert "://" not in str(error.value)
    owner.assert_not_called()
