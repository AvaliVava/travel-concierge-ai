"""One bounded live D2-D5 run, outside 2E's repeat/rollback/commit-proof suite."""
import json
from uuid import UUID, uuid4

from alembic.runtime.migration import MigrationContext
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import DBAPIError

from travel_concierge_api.main import create_app
from travel_concierge_database.migration import run_migration, supported_head, verify_allocation
from travel_concierge_database.readiness import schema_matches
from travel_concierge_database.session import create_database_resources

pytestmark = [pytest.mark.integration, pytest.mark.migration]


@pytest.fixture(scope="module")
def migrated_target(allocated_target):
    allocation, migration, settings, directory = allocated_target
    from sqlalchemy import create_engine
    engine = create_engine(migration.get_secret_value(), hide_parameters=True, echo=False,
                           connect_args={"connect_timeout": 2, "options": "-c statement_timeout=1000 -c timezone=UTC"})
    report = {"database": allocation.database, "database_oid": allocation.database_oid,
              "allocation_id": allocation.allocation_id, "owner": allocation.owner,
              "head": supported_head()}
    try:
        with engine.connect() as connection:
            verify_allocation(connection, allocation)
            assert inspect(connection).get_table_names(schema="public") == []
            assert connection.execute(text("SELECT current_database(), current_user, current_setting('server_version'), 1")).one() == (
                allocation.database, "tc_migration", "18.7 (Debian 18.7-1.pgdg13+5)", 1,
            )
        with TestClient(create_app(settings)) as client:
            assert client.get("/health/live").status_code == 200
            assert client.get("/health/ready").status_code == 503
        run_migration("upgrade", value=migration.get_secret_value(), allocation=allocation)
        with engine.begin() as connection:
            assert set(inspect(connection).get_table_names(schema="public")) == {"trip_drafts", "alembic_version"}
            assert schema_matches(connection)
            assert MigrationContext.configure(connection, opts={"version_table_schema": "public"}).get_current_heads() == (supported_head(),)
            assert connection.execute(text("SELECT count(*) FROM public.trip_drafts")).scalar_one() == 0
            connection.execute(text("INSERT INTO public.trip_drafts(id, label) VALUES (:id, :label)"),
                               {"id": uuid4(), "label": "Synthetic row lost by disposable downgrade"})
        report["upgrade_from_empty"] = True
        run_migration("check", value=migration.get_secret_value(), allocation=allocation)
        run_migration("downgrade", value=migration.get_secret_value(), allocation=allocation)
        with engine.connect() as connection:
            assert inspect(connection).get_table_names(schema="public") == ["alembic_version"]
            assert MigrationContext.configure(connection, opts={"version_table_schema": "public"}).get_current_heads() == ()
        with TestClient(create_app(settings)) as client:
            assert client.get("/health/ready").status_code == 503
            assert client.get("/health/live").status_code == 200
        report["downgrade_to_base_table_absent"] = True
        run_migration("upgrade", value=migration.get_secret_value(), allocation=allocation)
        with engine.connect() as connection:
            assert schema_matches(connection)
            assert connection.execute(text("SELECT count(*) FROM public.trip_drafts")).scalar_one() == 0
            assert MigrationContext.configure(connection, opts={"version_table_schema": "public"}).get_current_heads() == (supported_head(),)
        run_migration("check", value=migration.get_secret_value(), allocation=allocation)
        report.update(reupgrade_empty=True, drift_check_passed=True, synthetic_downgrade_data_loss_verified=True)
        yield allocation, migration, settings, report
    finally:
        engine.dispose()
        # Retain exact allocated database/data for independent review; no DROP DB.
        (directory / "verification.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


def test_d2_d3_migration_roundtrip(migrated_target):
    report = migrated_target[3]
    assert all(report[key] for key in ("upgrade_from_empty", "downgrade_to_base_table_absent", "reupgrade_empty", "drift_check_passed"))


def test_d4_api_grants_and_denied_authority(migrated_target):
    allocation, migration, settings, report = migrated_target
    resources = create_database_resources(settings)
    try:
        with resources.engine.connect() as connection:
            assert connection.execute(text("SELECT current_user, current_database()")).one() == ("tc_api", allocation.database)
            assert connection.execute(text("SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname=current_user")).one() == (False, False, False)
            assert connection.execute(text("SELECT has_schema_privilege(current_user,'public','CREATE'), has_database_privilege(current_user,current_database(),'CREATE')")).one() == (False, False)
            privileges = connection.execute(text("SELECT privilege_type FROM information_schema.role_table_grants WHERE grantee=current_user AND table_schema='public' AND table_name='trip_drafts'")).scalars().all()
            assert set(privileges) == {"SELECT", "INSERT"}
            assert connection.execute(text("SELECT version_num FROM public.alembic_version")).scalar_one() == supported_head()
        for statement in (
            "CREATE DATABASE tc_denied_" + uuid4().hex,
            "CREATE SCHEMA tc_denied_" + uuid4().hex,
            "ALTER TABLE public.trip_drafts ADD COLUMN unauthorized integer",
            "DROP TABLE public.trip_drafts",
            "UPDATE public.alembic_version SET version_num='unauthorized'",
            "DELETE FROM public.trip_drafts",
        ):
            with resources.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
                with pytest.raises(DBAPIError) as error:
                    connection.execute(text(statement))
                assert error.value.orig.sqlstate == "42501"
        report["api_grants"] = ["schema USAGE", "trip_drafts SELECT", "trip_drafts INSERT", "alembic_version SELECT"]
        report["api_denied_statements"] = 6
    finally:
        resources.close()


def test_d5_real_post_get_and_readiness(migrated_target):
    allocation, migration, settings, report = migrated_target
    with TestClient(create_app(settings)) as client:
        ready = client.get("/health/ready")
        assert ready.status_code == 200 and ready.json() == {"status": "ready"}
        post = client.post("/api/v1/trips", json={"label": "  Synthetic checkpoint 2D trip  "})
        assert post.status_code == 201
        body = post.json()
        assert set(body) == {"id", "label", "created_at"}
        UUID(body["id"])
        assert body["label"] == "Synthetic checkpoint 2D trip" and body["created_at"].endswith("Z")
        assert post.headers["Location"] == "/api/v1/trips/" + body["id"]
        get = client.get(post.headers["Location"])
        assert get.status_code == 200 and get.json() == body
        for response in (ready, post, get):
            UUID(response.headers["X-Request-ID"])
        assert client.get("/health/live").json() == {"status": "ok"}
    report.update(post_status=201, get_status=200, readiness_with_head=200,
                  readiness_without_schema=503, liveness_with_and_without_schema=200,
                  post_get_fields=["id", "label", "created_at"])
