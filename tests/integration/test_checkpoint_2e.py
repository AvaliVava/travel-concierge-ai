"""E3-E7 real PostgreSQL cases. Ordinary isolation and commit proof are distinct."""
from contextlib import ExitStack
import secrets
import socket
from time import perf_counter
from uuid import UUID, uuid4

import pytest
from pydantic import SecretStr
from sqlalchemy import event, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from travel_concierge_api.api.v1.trips import TripDraftRepository

pytestmark = pytest.mark.integration


def safe_error(response, status, code):
    assert response.status_code == status
    body = response.json()
    assert set(body) == {"error", "request_id"}
    assert set(body["error"]) == {"code", "message", "details"}
    assert body["error"]["code"] == code
    assert body["request_id"] == response.headers["X-Request-ID"]
    UUID(body["request_id"])
    for value in ("private-sentinel", "postgresql+psycopg://", "SELECT ", "INSERT ", "psycopg."):
        assert value not in response.text


def test_e3_independent_commit_and_recreated_application(pg):
    request_pids = []
    with pg.client() as first:
        event.listen(first.resources.engine, "checkout", lambda dbapi, record, proxy: request_pids.append(dbapi.info.backend_pid))
        response = first.client.post("/api/v1/trips", json={"label": "Synthetic durable trip"})
        assert response.status_code == 201
        value = pg.record_created(response)
        original = response.json()
        assert response.headers["Location"] == "/api/v1/trips/" + str(value)
        # This engine/connection is independent while the first app still exists.
        independent, independent_pid = pg.independent_row(value)
        assert independent == original and independent_pid not in request_pids
        first_engine = first.resources.engine
    assert first.app.state.resources is None
    with pg.client() as second:
        assert second.resources.engine is not first_engine
        retrieved = second.client.get("/api/v1/trips/" + str(value))
        assert retrieved.status_code == 200 and retrieved.json() == original
    pg.evidence["E3"] = {"independent_row_matches": True, "recreated_app_matches": True,
                         "request_backend_pids": request_pids, "independent_backend_pid": independent_pid,
                         "used_savepoint_override": False}


@pytest.mark.parametrize("payload", [{}, {"label": None}, {"label": 3}, {"label": True}, {"label": ""},
                                    {"label": " \t\n"}, {"label": "x" * 121},
                                    {"label": "Synthetic trip", "private-sentinel": "private-sentinel"}])
def test_e4_invalid_inputs_create_no_rows(pg, payload):
    with pg.client(joined=True) as case:
        response = case.client.post("/api/v1/trips", json=payload)
        safe_error(response, 422, "validation_error")
        assert case.resources.engine.pool.checkedout() == 1  # Only the outer test connection.
        assert pg.count() == 0


def test_e4_missing_invalid_paths_and_malformed_json(pg):
    with pg.client(joined=True) as case:
        safe_error(case.client.get("/api/v1/trips/" + str(uuid4())), 404, "not_found")
        safe_error(case.client.get("/api/v1/trips/private-sentinel"), 422, "validation_error")
        safe_error(case.client.post("/api/v1/trips", content="private-sentinel", headers={"Content-Type": "application/json"}), 422, "validation_error")
        assert pg.count() == 0


def test_e4_sql_like_text_duplicate_labels_and_unicode_are_literal(pg):
    label = "Synthetic '); DROP TABLE trip_drafts; --"
    with pg.client(joined=True) as case:
        responses = [case.client.post("/api/v1/trips", json={"label": label}) for _ in range(2)]
        assert all(response.status_code == 201 and response.json()["label"] == label for response in responses)
        assert responses[0].json()["id"] != responses[1].json()["id"]
        for response in responses:
            assert case.client.get(response.headers["Location"]).json() == response.json()
        unicode = case.client.post("/api/v1/trips", json={"label": "\U0001f30d" * 120})
        assert unicode.status_code == 201 and len(unicode.json()["label"]) == 120
        # Savepoint commits stay inside the outer transaction and are invisible here.
        assert pg.count() == 0
    assert pg.count() == 0
    pg.evidence["E4"] = {"literal_sql_like_text": True, "duplicates_allowed": True,
                         "unicode_codepoints": 120, "outer_rollback_verified": True}


def test_e5_after_flush_exception_rolls_back_and_next_request_works(pg, monkeypatch):
    original = TripDraftRepository.create
    failed_ids = []
    def fail_after_flush(repository, label):
        data = original(repository, label)
        failed_ids.append(data.id)
        raise RuntimeError("private-sentinel-after-flush")
    with pg.client() as case:
        with monkeypatch.context() as fault:
            fault.setattr(TripDraftRepository, "create", fail_after_flush)
            failed = case.client.post("/api/v1/trips", json={"label": "Synthetic rollback trip"})
        safe_error(failed, 500, "internal_error")
        assert len(failed_ids) == 1
        assert pg.independent_row(failed_ids[0])[0] is None
        assert case.resources.engine.pool.checkedout() == 0
        succeeded = case.client.post("/api/v1/trips", json={"label": "Synthetic recovery trip"})
        assert succeeded.status_code == 201
        value = pg.record_created(succeeded)
        assert pg.independent_row(value)[0] == succeeded.json()
    pg.evidence["E5_rollback"] = {"failed_flushed_row_absent_independently": True,
                                  "next_request_status": 201, "used_savepoint_override": False}


@pytest.mark.parametrize("label,expected", [(None, "23502"), ("", "23514"), ("x" * 121, "22001")])
def test_e5_database_constraints_rollback_and_session_recovery(pg, label, expected):
    with pg.client() as case:
        with case.resources.session_factory() as session:
            with pytest.raises(DBAPIError) as error:
                with session.begin():
                    session.execute(text("INSERT INTO public.trip_drafts(id,label) VALUES (:id,:label)"), {"id": uuid4(), "label": label})
            assert error.value.orig.sqlstate == expected
            assert not session.in_transaction()
            with session.begin():
                assert session.execute(text("SELECT 1")).scalar_one() == 1
        assert case.resources.engine.pool.checkedout() == 0
        assert pg.count() == 0
    pg.evidence.setdefault("E5_constraints", []).append({"sqlstate": expected, "session_recovered": True})


def test_e6_missing_schema_readiness_and_data_contract(pg):
    # This is the dedicated migration allocation, never application/development.
    assert pg.count("migration") == 0
    pg.migrate("downgrade")
    try:
        with pg.client(name="migration") as case:
            assert case.client.get("/health/live").json() == {"status": "ok"}
            safe_error(case.client.get("/health/ready"), 503, "not_ready")
            safe_error(case.client.post("/api/v1/trips", json={"label": "Synthetic absent schema"}), 503, "database_unavailable")
            safe_error(case.client.get("/api/v1/trips/" + str(uuid4())), 503, "database_unavailable")
    finally:
        pg.migrate("upgrade")
    pg.evidence["E6_missing_schema"] = {"ready": 503, "data": 503, "live": 200}


@pytest.mark.parametrize("versions", [[], ["old_revision"], ["unsupported_revision"], ["20261201_0001", "unexpected_head"]])
def test_e6_incorrect_or_unavailable_revision(pg, versions):
    with pg.owner() as connection:
        connection.exec_driver_sql("DELETE FROM public.alembic_version")
        for version in versions:
            connection.execute(text("INSERT INTO public.alembic_version(version_num) VALUES (:version)"), {"version": version})
    try:
        with pg.client() as case:
            safe_error(case.client.get("/health/ready"), 503, "not_ready")
            assert case.client.get("/health/live").status_code == 200
    finally:
        with pg.owner() as connection:
            connection.exec_driver_sql("DELETE FROM public.alembic_version")
            connection.exec_driver_sql("INSERT INTO public.alembic_version(version_num) VALUES ('20261201_0001')")
    pg.evidence.setdefault("E6_revision_states", []).append({"revision_count": len(versions), "ready": 503, "live": 200})


def test_e6_unavailable_credentials_are_sanitized(pg):
    target = make_url(pg.targets["application"][2].database_url.get_secret_value())
    wrong = SecretStr(target.set(password=secrets.token_urlsafe(48)).render_as_string(hide_password=False))
    with pg.client(changes={"database_url": wrong}) as case:
        safe_error(case.client.get("/health/ready"), 503, "not_ready")
        safe_error(case.client.post("/api/v1/trips", json={"label": "Synthetic unavailable"}), 503, "database_unavailable")
        safe_error(case.client.get("/api/v1/trips/" + str(uuid4())), 503, "database_unavailable")
        assert case.client.get("/health/live").status_code == 200
    pg.evidence["E6_unavailable"] = {"ready": 503, "data": 503, "live": 200, "fault": "rejected disposable-target credentials"}


def test_e6_pool_exhaustion_and_recovery(pg):
    with pg.client(changes={"db_pool_size": 1, "db_pool_timeout": 1}) as case:
        with case.resources.engine.connect():
            started = perf_counter()
            safe_error(case.client.get("/health/ready"), 503, "not_ready")
            elapsed = perf_counter() - started
            safe_error(case.client.post("/api/v1/trips", json={"label": "Synthetic pool fault"}), 503, "database_unavailable")
            safe_error(case.client.get("/api/v1/trips/" + str(uuid4())), 503, "database_unavailable")
            assert case.client.get("/health/live").status_code == 200
        assert case.client.get("/health/ready").status_code == 200
    pg.evidence["E6_pool"] = {"pool_size": 1, "pool_wait_seconds": 1, "ready": 503,
                              "recovered_ready": 200, "ready_elapsed_seconds": round(elapsed, 4)}


def test_e6_real_statement_timeout_and_recovery(pg):
    sqlstates = []
    with pg.client(changes={"db_statement_timeout_ms": 50}) as case:
        assert case.client.get("/health/ready").status_code == 200
        def delayed(connection, cursor, statement, parameters, context, many):
            if statement.strip() == "SELECT 1" or "public.trip_drafts" in statement:
                return "SELECT pg_sleep(0.25)", {}
            return statement, parameters
        def record_error(context):
            sqlstates.append(getattr(context.original_exception, "sqlstate", None))
        event.listen(case.resources.engine, "before_cursor_execute", delayed, retval=True)
        event.listen(case.resources.engine, "handle_error", record_error)
        try:
            safe_error(case.client.get("/health/ready"), 503, "not_ready")
            safe_error(case.client.post("/api/v1/trips", json={"label": "Synthetic timeout"}), 503, "database_unavailable")
            safe_error(case.client.get("/api/v1/trips/" + str(uuid4())), 503, "database_unavailable")
            assert case.client.get("/health/live").status_code == 200
        finally:
            event.remove(case.resources.engine, "before_cursor_execute", delayed)
            event.remove(case.resources.engine, "handle_error", record_error)
        assert sqlstates == ["57014"] * 3
        assert case.client.get("/health/ready").status_code == 200
        assert case.resources.engine.pool.checkedout() == 0
    pg.evidence["E6_statement_timeout"] = {"statement_timeout_ms": 50, "sqlstates": sqlstates,
                                          "ready": 503, "data": 503, "recovered_ready": 200}


def test_e7_exclusive_loopback_refusal_bounded(pg):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as reservation:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            reservation.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
        assert port != pg.targets["application"][0].port
        target = make_url(pg.targets["application"][2].database_url.get_secret_value()).set(port=port)
        with pg.client(changes={"database_url": SecretStr(target.render_as_string(hide_password=False)), "db_connect_timeout": 2}) as case:
            started = perf_counter()
            safe_error(case.client.get("/health/ready"), 503, "not_ready")
            elapsed = perf_counter() - started
            assert elapsed < 5
            assert case.client.get("/health/live").status_code == 200
            safe_error(case.client.post("/api/v1/trips", json={"label": "Synthetic refused"}), 503, "database_unavailable")
    pg.evidence["E7"] = {"host": "127.0.0.1", "reserved_nonlistening_port": port,
                         "ready": 503, "elapsed_seconds": round(elapsed, 4), "allowance_seconds": 5,
                         "production_latency_claim": False}
