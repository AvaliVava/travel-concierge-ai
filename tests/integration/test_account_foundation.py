"""Real PostgreSQL accounts on fresh, purpose-bound targets only; no old allocations."""
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import threading
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from travel_concierge_api.api.dependencies import AppDependencies, get_session
from travel_concierge_api.main import create_app
from travel_concierge_database.migration import Allocation, MigrationError, MigrationSettings, run_migration, validate_migration_target, verify_allocation
from travel_concierge_database.repositories.accounts import SqlAccountRepository
from travel_concierge_database.session import create_database_resources
from travel_concierge_shared.config import Settings
from travel_concierge_shared.database_targets import local_target

pytestmark = pytest.mark.integration
HEAD = "20261221_0002"


def validate_account_api_target(value, allocation):
    """Reject a swapped API environment before any test connection or request."""
    target = local_target(value)
    if (target.host, target.port, target.database, target.username) != (
        allocation.host, allocation.port, allocation.database, "tc_api",
    ):
        raise ValueError("API test target does not match its recorded allocation.")


class AccountHarness:
    def __init__(self, manifest, identity):
        self.document = json.loads(manifest.read_text(encoding="utf-8"))
        self.identity = identity
        self.targets = {}
        for name, target in self.document["targets"].items():
            allocation = Allocation.read(Path(target["record"]))
            assert allocation.purpose == "milestone-3e-accounts"
            assert allocation.system_identifier == self.document["system_identifier"]
            settings = Settings(_env_file=Path(target["environment"]))
            validate_account_api_target(settings.database_url.get_secret_value(), allocation)
            migration = MigrationSettings(_env_file=Path(target["environment"]))
            validate_migration_target(migration.migration_database_url.get_secret_value(), allocation)
            assert settings.app_env == "test"
            self.targets[name] = (allocation, settings, migration)
            with self.owner(name):
                pass
        for name in ("application", "constraints"):
            self.migrate(name)

    @contextmanager
    def owner(self, name="application"):
        allocation, _, migration = self.targets[name]
        engine = create_engine(migration.migration_database_url.get_secret_value(), poolclass=NullPool,
                               hide_parameters=True, echo=False, connect_args={"connect_timeout": 2})
        try:
            with engine.begin() as connection:
                verify_allocation(connection, allocation)
                yield connection
        finally:
            engine.dispose()

    def migrate(self, name="application", action="upgrade", revision="head"):
        allocation, _, migration = self.targets[name]
        return run_migration(action, value=migration.migration_database_url.get_secret_value(),
                             allocation=allocation, revision=revision)

    def count(self, subject=None):
        with self.owner() as connection:
            if subject is None:
                return connection.exec_driver_sql("SELECT count(*) FROM public.accounts").scalar_one()
            return connection.execute(text("SELECT count(*) FROM public.accounts WHERE subject=:subject"),
                                      {"subject": subject}).scalar_one()

    @contextmanager
    def client(self, *, joined=False, name="application", issuer=None):
        settings = self.targets[name][1]
        resources = create_database_resources(settings)
        app = create_app(settings, dependencies=AppDependencies(resource_factory=lambda _: resources,
            access_token_verifier=self.identity.verifier() if issuer is None else self.identity.verifier(issuer)))
        connection = resources.engine.connect() if joined else None
        outer = connection.begin() if joined else None
        if joined:
            def session_dependency():
                session = Session(bind=connection, expire_on_commit=False, join_transaction_mode="create_savepoint")
                try:
                    yield session
                finally:
                    session.rollback()
                    session.close()
            app.dependency_overrides[get_session] = session_dependency
        try:
            with TestClient(app, raise_server_exceptions=False) as client:
                try:
                    yield SimpleNamespace(client=client, app=app, connection=connection, resources=resources)
                finally:
                    app.dependency_overrides.clear()
                    if outer is not None:
                        outer.rollback()
                        connection.close()
            assert resources.engine.pool.checkedout() == 0
            assert not app.state.started and app.state.resources is None
        finally:
            resources.close()

    def headers(self, subject, scopes="account:bootstrap account:read", **kwargs):
        return {"Authorization": "Bearer " + self.identity.token(subject, scopes, **kwargs)}


@pytest.fixture(scope="module")
def account_pg(request, account_identity):
    manifest = request.config.getoption("--account-foundation-manifest")
    if manifest is None:
        pytest.fail("An explicit fresh account-foundation manifest is required; no live tests skipped.", pytrace=False)
    harness = AccountHarness(manifest, account_identity)
    yield harness
    evidence = Path(harness.document["retained_evidence"]) / "application-proof.json"
    with evidence.open("x", encoding="utf-8") as f:
        json.dump(harness.document.get("evidence", {}), f, indent=2)


def test_empty_upgrade_schema_readiness_grants_and_drift(account_pg):
    pg = account_pg
    with pg.owner() as c:
        assert set(inspect(c).get_table_names(schema="public")) == {"trip_drafts", "accounts", "alembic_version"}
        assert c.exec_driver_sql("SELECT version_num FROM public.alembic_version").scalar_one() == HEAD
        assert c.exec_driver_sql("SELECT count(*) FROM public.trip_drafts").scalar_one() == 0
        assert c.exec_driver_sql("SELECT count(*) FROM public.accounts").scalar_one() == 0
    assert "No new upgrade operations detected" in pg.migrate(action="check")
    pg.migrate()
    with pg.client() as ctx:
        assert ctx.client.get("/health/ready").status_code == 200
        assert ctx.client.get("/health/live").status_code == 200


def test_legacy_upgrade_preserves_exact_rows_and_requires_new_head(account_pg):
    pg = account_pg
    pg.migrate("legacy", revision="20261201_0001")
    legacy_id = uuid4()
    with pg.owner("legacy") as c:
        c.execute(text("INSERT INTO public.trip_drafts (id,label) VALUES (:id,:label)"),
                  {"id": legacy_id, "label": "Synthetic preserved account-foundation legacy"})
        before = tuple(c.exec_driver_sql("SELECT id,label,created_at FROM public.trip_drafts").one())
    with pg.client(name="legacy") as ctx:
        assert ctx.client.get("/health/ready").status_code == 503
        assert ctx.client.get("/health/live").status_code == 200
    pg.migrate("legacy")
    with pg.owner("legacy") as c:
        assert tuple(c.exec_driver_sql("SELECT id,label,created_at FROM public.trip_drafts").one()) == before
        assert c.exec_driver_sql("SELECT count(*) FROM public.accounts").scalar_one() == 0
        assert c.exec_driver_sql("SELECT to_regclass('public.trip_draft_ownership')").scalar_one() is None
    with pg.client(name="legacy") as ctx:
        assert ctx.client.get("/health/ready").status_code == 200
        # Existing local synthetic route deliberately remains anonymous.
        response = ctx.client.get("/api/v1/trips/" + str(legacy_id))
        assert response.status_code == 200 and response.json()["label"] == before[1]
    assert "No new upgrade operations detected" in pg.migrate("legacy", action="check")


def test_committed_bootstrap_independent_connection_and_recreated_app(account_pg):
    pg = account_pg
    subject = "persisted-" + uuid4().hex
    with pg.client() as ctx:
        response = ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject))
        assert response.status_code == 201 and response.headers["location"] == "/api/v1/me"
        identifier = response.json()["id"]
        assert set(response.json()) == {"id"}
        # A distinct engine/connection while the application remains alive.
        with pg.owner() as independent:
            row = independent.execute(text("SELECT id,issuer,subject,active,created_at FROM public.accounts WHERE id=:id"),
                                      {"id": identifier}).one()
            assert str(row.id) == identifier and row.issuer == pg.identity.issuer and row.subject == subject
            assert row.active is True and row.created_at.tzinfo is not None
    with pg.client() as recreated:
        read = recreated.client.get("/api/v1/me", headers=pg.headers(subject, "account:read"))
        repeat = recreated.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject, "account:bootstrap"))
        assert read.status_code == repeat.status_code == 200
        assert read.json() == repeat.json() == {"id": identifier}
    pg.document.setdefault("evidence", {})["independent_commit"] = {"id": identifier, "independent_engine": True,
                                                                  "recreated_application": True}


def test_concurrent_bootstrap_has_one_binding_and_one_creator(account_pg):
    pg = account_pg
    subject = "race-" + uuid4().hex
    barrier = threading.Barrier(4)
    def invoke(_):
        with pg.client() as ctx:
            barrier.wait(timeout=15)
            response = ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject))
            return response.status_code, response.json().get("id")
    with ThreadPoolExecutor(max_workers=4) as executor:
        result = list(executor.map(invoke, range(4)))
    assert sorted(status for status, _ in result) == [200, 200, 200, 201]
    assert len({value for _, value in result}) == 1 and pg.count(subject) == 1
    pg.document.setdefault("evidence", {})["race"] = {"requests": 4, "creators": 1, "bindings": 1}


@pytest.mark.parametrize("change", ["subject_case", "issuer"])
def test_identity_binding_is_exact_and_case_sensitive(account_pg, change):
    pg = account_pg
    subject = "Case-" + uuid4().hex
    other_subject = subject.lower() if change == "subject_case" else subject
    other_issuer = pg.identity.issuer + "-other" if change == "issuer" else pg.identity.issuer
    with pg.client() as ctx:
        first = ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject))
        assert first.status_code == 201
        assert ctx.client.get("/api/v1/me", headers=pg.headers(subject)).json() == first.json()
    with pg.client(issuer=other_issuer) as ctx:
        headers = pg.headers(other_subject, iss=other_issuer)
        second = ctx.client.post("/api/v1/accounts", json={}, headers=headers)
        assert second.status_code == 201 and second.json() != first.json()
        read = ctx.client.get("/api/v1/me", headers=headers)
        assert read.status_code == 200 and read.json() == second.json()
    with pg.client() as recreated:
        read = recreated.client.get("/api/v1/me", headers=pg.headers(subject))
        assert read.status_code == 200 and read.json() == first.json()
    with pg.owner() as c:
        for issuer, value, response in [(pg.identity.issuer, subject, first), (other_issuer, other_subject, second)]:
            actual = c.execute(text("SELECT id FROM public.accounts WHERE issuer=:issuer AND subject=:subject"),
                               dict(issuer=issuer, subject=value)).scalar_one()
            assert str(actual) == response.json()["id"]
    pg.document.setdefault("evidence", {}).setdefault("exact_identity_reads", {})[change] = {
        "distinct_accounts": True, "each_verified_identity_reads_own_id": True,
        "recreated_application": True, "independent_database_bindings": True}


def test_disabled_account_cannot_bootstrap_or_read_and_missing_read_is_passive(account_pg):
    pg = account_pg
    subject = "disabled-" + uuid4().hex
    with pg.client() as ctx:
        missing = ctx.client.get("/api/v1/me", headers=pg.headers(subject))
        assert missing.status_code == 403 and missing.json()["error"]["code"] == "account_required"
        assert pg.count(subject) == 0
        response = ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject))
        assert response.status_code == 201
    with pg.owner() as c:
        c.execute(text("UPDATE public.accounts SET active=false WHERE subject=:subject"), {"subject": subject})
    with pg.client() as ctx:
        for response in [ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject)),
                         ctx.client.get("/api/v1/me", headers=pg.headers(subject))]:
            assert response.status_code == 403 and response.json()["error"]["code"] == "permission_denied"
    with pg.owner() as c:
        assert c.execute(text("SELECT active FROM public.accounts WHERE subject=:subject"), {"subject": subject}).scalar_one() is False


def test_exception_after_insert_rolls_back_and_next_request_succeeds(account_pg, monkeypatch):
    pg = account_pg
    subject = "rollback-" + uuid4().hex
    original = SqlAccountRepository.create_or_get
    def injected(self, issuer, subject):
        original(self, issuer, subject)
        raise RuntimeError("private-injected-after-account-insert")
    with pg.client() as ctx:
        with monkeypatch.context() as patch:
            patch.setattr(SqlAccountRepository, "create_or_get", injected)
            failed = ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject))
        assert failed.status_code == 500 and "private-injected" not in failed.text
        assert pg.count(subject) == 0
        next_request = ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject))
        assert next_request.status_code == 201 and pg.count(subject) == 1
    pg.document.setdefault("evidence", {})["rollback"] = {"failed_row_absent_independently": True, "next_request": 201}


@pytest.mark.parametrize("field,value,state", [("issuer", None, "23502"), ("issuer", "", "23514"),
    ("issuer", "x" * 513, "22001"), ("subject", None, "23502"), ("subject", "", "23514"),
    ("subject", "x" * 256, "22001"), ("subject", "two words", "23514")])
def test_database_constraints_reject_and_session_remains_usable(account_pg, field, value, state):
    pg = account_pg
    with pg.client(joined=True) as ctx:
        session = Session(bind=ctx.connection, join_transaction_mode="create_savepoint")
        try:
            with session.begin():
                with pytest.raises(DBAPIError) as error:
                    with session.begin_nested():
                        values = dict(id=uuid4(), issuer=pg.identity.issuer, subject="constraint-" + uuid4().hex)
                        values[field] = value
                        session.execute(text("INSERT INTO public.accounts (id,issuer,subject) VALUES (:id,:issuer,:subject)"), values)
                assert error.value.orig.sqlstate == state
                assert session.execute(text("SELECT 1")).scalar_one() == 1
                session.execute(text("INSERT INTO public.accounts (id,issuer,subject) VALUES (:id,:issuer,:subject)"),
                                dict(id=uuid4(), issuer=pg.identity.issuer, subject="valid-" + uuid4().hex))
        finally:
            session.close()


@pytest.mark.parametrize("statement", ["CREATE TABLE public.denied_account_test (id int)",
    "ALTER TABLE public.accounts ADD COLUMN forbidden int", "UPDATE public.accounts SET active=true",
    "DELETE FROM public.accounts", "TRUNCATE public.accounts",
    "INSERT INTO public.accounts(id,issuer,subject,active) VALUES ('00000000-0000-0000-0000-000000000001','https://a.invalid','a',false)",
    "INSERT INTO public.accounts(id,issuer,subject,created_at) VALUES ('00000000-0000-0000-0000-000000000001','https://a.invalid','a',now())"])
def test_runtime_grants_are_narrow_and_denials_do_not_poison_session(account_pg, statement):
    with account_pg.client(joined=True) as ctx:
        with pytest.raises(DBAPIError) as error:
            with ctx.connection.begin_nested():
                ctx.connection.exec_driver_sql(statement)
        assert error.value.orig.sqlstate == "42501"
        assert ctx.connection.exec_driver_sql("SELECT 1").scalar_one() == 1


@pytest.mark.parametrize("alter,restore", [
    ("REVOKE SELECT ON public.accounts FROM tc_api", "GRANT SELECT ON public.accounts TO tc_api"),
    ("GRANT UPDATE(active) ON public.accounts TO tc_api", "REVOKE UPDATE(active) ON public.accounts FROM tc_api"),
    ("GRANT INSERT(active) ON public.accounts TO tc_api", "REVOKE INSERT(active) ON public.accounts FROM tc_api"),
])
def test_required_and_excess_grants_readiness_failure_and_recovery(account_pg, alter, restore):
    pg = account_pg
    with pg.client(name="constraints") as ctx:
        assert ctx.client.get("/health/ready").status_code == 200
    with pg.owner("constraints") as c:
        c.exec_driver_sql(alter)
    try:
        with pg.client(name="constraints") as ctx:
            assert ctx.client.get("/health/ready").status_code == 503
            assert ctx.client.get("/health/live").status_code == 200
    finally:
        with pg.owner("constraints") as c:
            c.exec_driver_sql(restore)
    with pg.client(name="constraints") as ctx:
        assert ctx.client.get("/health/ready").status_code == 200


@pytest.mark.parametrize("alter,restore", [
    ("ALTER TABLE public.accounts ADD CONSTRAINT unexpected_account_fk FOREIGN KEY(id) REFERENCES public.trip_drafts(id)",
     "ALTER TABLE public.accounts DROP CONSTRAINT unexpected_account_fk"),
    ("CREATE UNIQUE INDEX unexpected_account_index ON public.accounts(issuer)", "DROP INDEX public.unexpected_account_index"),
    ("CREATE INDEX unexpected_account_index ON public.accounts(subject)", "DROP INDEX public.unexpected_account_index"),
])
def test_unapproved_account_schema_drift_fails_readiness_and_recovers(account_pg, alter, restore):
    pg = account_pg
    with pg.client(name="constraints") as ctx:
        assert ctx.client.get("/health/ready").status_code == 200
    with pg.owner("constraints") as c:
        c.exec_driver_sql(alter)
    try:
        with pg.client(name="constraints") as ctx:
            assert ctx.client.get("/health/ready").status_code == 503
            assert ctx.client.get("/health/live").status_code == 200
    finally:
        with pg.owner("constraints") as c:
            c.exec_driver_sql(restore)
    with pg.client(name="constraints") as ctx:
        assert ctx.client.get("/health/ready").status_code == 200
    with pg.owner("constraints") as c:
        assert c.exec_driver_sql("SELECT version_num FROM public.alembic_version").scalar_one() == HEAD
        assert c.exec_driver_sql("SELECT count(*) FROM public.accounts").scalar_one() == 0
    pg.document.setdefault("evidence", {}).setdefault("schema_drift_rejections", []).append({
        "object": "foreign_key" if "FOREIGN KEY" in alter else "unique_index" if "UNIQUE" in alter else "index",
        "baseline": 200, "drifted": 503, "liveness": 200, "restored": 200, "account_rows": 0})


def test_forward_only_allocation_guard_leaves_data_and_revision_unchanged(account_pg):
    pg = account_pg
    before = pg.count()
    with pytest.raises(MigrationError):
        pg.migrate(action="downgrade")
    assert pg.count() == before
    with pg.owner() as c:
        assert c.exec_driver_sql("SELECT version_num FROM public.alembic_version").scalar_one() == HEAD


def test_savepoint_tests_do_not_leave_application_rows(account_pg):
    pg = account_pg
    before = pg.count()
    subject = "savepoint-" + uuid4().hex
    with pg.client(joined=True) as ctx:
        response = ctx.client.post("/api/v1/accounts", json={}, headers=pg.headers(subject))
        assert response.status_code == 201
        assert ctx.client.get("/api/v1/me", headers=pg.headers(subject)).json() == response.json()
        assert pg.count(subject) == 0
    assert pg.count() == before and pg.count(subject) == 0
