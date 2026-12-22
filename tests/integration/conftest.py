"""Explicit live 2D target selection; collection performs no I/O or allocation."""
from pathlib import Path

import pytest


def pytest_addoption(parser):
    parser.addoption("--account-foundation-manifest", type=Path)
    parser.addoption("--checkpoint-2d-allocation", type=Path)
    parser.addoption("--checkpoint-2d-env-file", type=Path)
    parser.addoption("--checkpoint-2e-manifest", type=Path)
    parser.addoption("--checkpoint-2e-evidence", type=Path)


@pytest.fixture(scope="module")
def allocated_target(request):
    from pydantic_settings import BaseSettings, SettingsConfigDict
    from pydantic import Field, SecretStr
    from travel_concierge_database.migration import Allocation, MigrationSettings, validate_migration_target
    from travel_concierge_shared.config import Settings
    from travel_concierge_shared.database_targets import require_allocated_test_target, local_target

    record = request.config.getoption("--checkpoint-2d-allocation")
    environment = request.config.getoption("--checkpoint-2d-env-file")
    if record is None or environment is None:
        pytest.fail("Explicit 2D allocation and environment files are required; no live test was skipped.", pytrace=False)
    try:
        allocation = Allocation.read(record)
        migration = MigrationSettings(_env_file=environment)
        settings = Settings(_env_file=environment)
        class TestSettings(BaseSettings):
            model_config = SettingsConfigDict(extra="ignore", case_sensitive=True, hide_input_in_errors=True)
            url: SecretStr = Field(validation_alias="TEST_DATABASE_URL")
        test = TestSettings(_env_file=environment)
        assert settings.app_env == "test"
        assert test.url.get_secret_value() == settings.database_url.get_secret_value()
        api = local_target(test.url.get_secret_value())
        assert api.username == "tc_api"
        development = api.set(database="travel_concierge_dev").render_as_string(hide_password=False)
        require_allocated_test_target(test.url.get_secret_value(), development, allocated_database=allocation.database)
        validate_migration_target(migration.migration_database_url.get_secret_value(), allocation)
        return allocation, migration.migration_database_url, settings, record.parent
    except Exception:
        pytest.fail("Invalid or mismatched explicit 2D targets; values are redacted.", pytrace=False)


class PostgresHarness:
    """Lazy, explicit test-only ownership/connection/cleanup boundary."""
    def __init__(self, manifest):
        import json
        import runpy
        from travel_concierge_database.migration import Allocation, MigrationSettings, validate_migration_target
        from travel_concierge_shared.config import Settings
        from travel_concierge_shared.database_targets import local_target, require_allocated_test_target
        self.root = Path(__file__).resolve().parents[2]
        self.local = runpy.run_path(str(self.root / "automation/scripts/local_postgres.py"))
        self.config = self.local["load_config"]()
        self.local["preflight"](self.config)
        bootstrap = self.config.targets["api"].set(username="tc_local_admin", password=self.config.passwords["bootstrap"], database="postgres")
        with self.local["connect"](bootstrap) as connection:
            system = connection.execute("SELECT system_identifier::text FROM pg_control_system()").fetchone()[0]
        document = json.loads(manifest.read_text(encoding="utf-8"))
        assert system == document["system_identifier"]
        assert document["container_id"] == "a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b"
        owned = [c for c in self.local["containers"]() if c["Id"] == document["container_id"]]
        assert len(owned) == 1 and owned[0]["State"]["Health"]["Status"] == "healthy"
        assert set(document["targets"]) == {"application", "migration", "regression"}
        self.targets = {}
        self.evidence = {}
        self.prepared = set()
        self.created = set()
        for name, item in document["targets"].items():
            allocation = Allocation.read(Path(item["record"]))
            assert allocation.system_identifier == system
            assert allocation.database_oid not in {16394, 16411}
            settings = Settings(_env_file=Path(item["environment"]))
            migration = MigrationSettings(_env_file=Path(item["environment"]))
            api = local_target(settings.database_url.get_secret_value())
            assert settings.app_env == "test" and api.username == "tc_api"
            assert (api.host, api.port) == (allocation.host, allocation.port)
            development = self.config.targets["api"].render_as_string(hide_password=False)
            require_allocated_test_target(settings.database_url.get_secret_value(), development, allocated_database=allocation.database)
            validate_migration_target(migration.migration_database_url.get_secret_value(), allocation)
            self.targets[name] = (allocation, migration.migration_database_url, settings)
            with self.owner(name) as connection:
                identity = connection.exec_driver_sql("SELECT current_database(), current_user, current_setting('server_version'), 1").one()
                assert identity == (allocation.database, "tc_migration", "18.7 (Debian 18.7-1.pgdg13+5)", 1)

    def owner(self, name="application"):
        from contextlib import contextmanager
        from sqlalchemy import create_engine
        from sqlalchemy.pool import NullPool
        from travel_concierge_database.migration import verify_allocation
        @contextmanager
        def connection_context():
            allocation, url, settings = self.targets[name]
            engine = create_engine(url.get_secret_value(), poolclass=NullPool, hide_parameters=True, echo=False,
                                   connect_args={"connect_timeout": 2, "options": "-c statement_timeout=1000 -c timezone=UTC"})
            try:
                with engine.begin() as connection:
                    verify_allocation(connection, allocation)
                    yield connection
            finally:
                engine.dispose()
        return connection_context()

    def migrate(self, action, name="migration"):
        from travel_concierge_database.migration import run_migration
        allocation, url, settings = self.targets[name]
        return run_migration(action, value=url.get_secret_value(), allocation=allocation)

    def prepare(self):
        if "application" not in self.prepared:
            from sqlalchemy import inspect
            with self.owner() as connection:
                assert inspect(connection).get_table_names(schema="public") == []
            self.migrate("upgrade", "application")
            self.prepared.add("application")

    def count(self, name="application"):
        with self.owner(name) as connection:
            if connection.exec_driver_sql("SELECT to_regclass('public.trip_drafts')").scalar_one() is None:
                return 0
            return connection.exec_driver_sql("SELECT count(*) FROM public.trip_drafts").scalar_one()

    def record_created(self, response):
        from uuid import UUID
        value = UUID(response.json()["id"])
        self.created.add(value)
        return value

    def delete_exact(self, ids, name="application"):
        from sqlalchemy import text
        # Owner/OID/marker are checked on the same transaction before any DELETE.
        with self.owner(name) as connection:
            for value in ids:
                connection.execute(text("DELETE FROM public.trip_drafts WHERE id=:id"), {"id": value})

    def client(self, *, joined=False, name="application", changes=None):
        from contextlib import contextmanager
        from types import SimpleNamespace
        from fastapi.testclient import TestClient
        from sqlalchemy.orm import Session
        from travel_concierge_api.api.dependencies import AppDependencies, get_session
        from travel_concierge_api.main import create_app
        from travel_concierge_database.session import create_database_resources
        @contextmanager
        def context():
            settings = self.targets[name][2]
            if changes:
                from travel_concierge_shared.config import Settings
                settings = Settings.model_validate(settings.model_copy(update=changes))
            resources = create_database_resources(settings)
            app = create_app(settings, dependencies=AppDependencies(resource_factory=lambda settings: resources))
            sessions = []
            connection = resources.engine.connect() if joined else None
            outer = connection.begin() if connection is not None else None
            if joined:
                def request_session():
                    with Session(bind=connection, expire_on_commit=False, join_transaction_mode="create_savepoint") as session:
                        sessions.append(session)
                        yield session
                app.dependency_overrides[get_session] = request_session
            try:
                with TestClient(app) as client:
                    try:
                        yield SimpleNamespace(client=client, app=app, resources=resources, sessions=sessions)
                    finally:
                        app.dependency_overrides.clear()
                        if outer is not None:
                            outer.rollback()
                        if connection is not None:
                            connection.close()
                assert not app.state.started and app.state.resources is None
                assert resources.engine.pool.checkedout() == 0
                assert all(not session.in_transaction() for session in sessions)
            finally:
                resources.close()
        return context()

    def independent_row(self, value):
        from sqlalchemy import create_engine, text
        from sqlalchemy.pool import NullPool
        from travel_concierge_shared.schemas.trips import TripDraftResponse
        settings = self.targets["application"][2]
        engine = create_engine(settings.database_url.get_secret_value(), poolclass=NullPool, hide_parameters=True, echo=False,
                               connect_args={"connect_timeout": 2})
        try:
            with engine.connect() as connection:
                pid = connection.exec_driver_sql("SELECT pg_backend_pid()").scalar_one()
                row = connection.execute(text("SELECT id,label,created_at FROM public.trip_drafts WHERE id=:id"), {"id": value}).mappings().one_or_none()
                return (TripDraftResponse(**row).model_dump(mode="json") if row else None), pid
        finally:
            engine.dispose()

    def boundary(self, *, regression=False):
        if self.created:
            self.delete_exact(self.created)
            self.created.clear()
        if regression:
            with self.owner("regression") as connection:
                rows = connection.exec_driver_sql("SELECT id,label FROM public.trip_drafts").all()
                assert all(row.label == "Synthetic checkpoint 2D trip" for row in rows)
            if rows:
                self.delete_exact([row.id for row in rows], "regression")
        assert self.count() == 0
        names = [target[0].database for target in self.targets.values()]
        bootstrap = self.config.targets["api"].set(username="tc_local_admin", password=self.config.passwords["bootstrap"], database="postgres")
        with self.local["connect"](bootstrap) as connection:
            leaking = connection.execute(
                "SELECT count(*) FROM pg_stat_activity WHERE datname=ANY(%s) AND (usename='tc_api' OR state LIKE 'idle in transaction%%')", (names,),
            ).fetchone()[0]
            assert leaking == 0
        return {"application_rows": 0, "api_or_idle_transaction_connections": 0}


@pytest.fixture(scope="session")
def pg(request):
    manifest = request.config.getoption("--checkpoint-2e-manifest")
    if manifest is None:
        pytest.fail("An explicit fresh 2E suite manifest is required; no database tests skipped.", pytrace=False)
    try:
        harness = PostgresHarness(manifest)
    except Exception:
        pytest.fail("PostgreSQL unavailable or allocation/cluster identity mismatch; targets redacted.", pytrace=False)
    yield harness
    import json
    report = request.config.getoption("--checkpoint-2e-evidence")
    if report:
        (report.parent / "acceptance-evidence.json").write_text(json.dumps(harness.evidence, indent=2), encoding="utf-8")


@pytest.fixture(autouse=True)
def isolated_live_boundary(request):
    if request.config.getoption("--checkpoint-2e-manifest") is None:
        yield
        return
    harness = request.getfixturevalue("pg")
    harness.prepare()
    assert harness.count() == 0
    yield
    boundary = harness.boundary(regression=request.node.path.name == "test_checkpoint_2d.py")
    harness.evidence.setdefault("per_test_isolation", []).append({"test": request.node.nodeid, **boundary})


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    output = item.config.getoption("--checkpoint-2e-evidence")
    if output is not None:
        import json
        data = {"test": item.nodeid, "phase": report.when, "outcome": report.outcome, "duration_seconds": round(report.duration, 4)}
        if call.excinfo is not None:
            data["exception_type"] = call.excinfo.type.__name__
            frame = call.excinfo.traceback[-1]
            data["failure_location"] = Path(str(frame.path)).name + ":" + str(frame.lineno + 1)
        with output.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(data) + "\n")
