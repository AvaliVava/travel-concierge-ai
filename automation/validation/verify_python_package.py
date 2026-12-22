"""Offline installed-package, import-side-effect and optional wheel/startup gates.

Run with the target environment's Python -I from outside the repository checkout.
Only stdlib and the installed runtime dependencies are used by this utility.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
from pathlib import Path
import pkgutil
import secrets
import socket
import sys
import sysconfig
import threading
from unittest.mock import patch
import zipfile

ROOTS = {
    "travel_concierge_api", "travel_concierge_database",
    "travel_concierge_domain", "travel_concierge_shared",
    "travel_concierge_security",
}
PACKAGES = ROOTS | {
    "travel_concierge_api.api", "travel_concierge_api.middleware",
    "travel_concierge_api.api.v1", "travel_concierge_database.models",
    "travel_concierge_database.repositories", "travel_concierge_domain.trips",
    "travel_concierge_shared.schemas",
}
MIGRATION_ASSETS = {
    "travel_concierge_database/migrations/" + name for name in (
        "alembic.ini", "env.py", "script.py.mako", "versions/20261201_0001_trip_drafts.py",
        "versions/20261221_0002_accounts.py",
    )
}


def verify_wheel(path: Path) -> int:
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
    roots = {name.split("/")[0] for name in names if not name.split("/")[0].endswith(".dist-info")}
    if roots != ROOTS:
        raise AssertionError("Unexpected wheel package roots.")
    for package in PACKAGES:
        if package.replace(".", "/") + "/__init__.py" not in names:
            raise AssertionError("Missing implemented regular package.")
    if not MIGRATION_ASSETS <= set(names):
        raise AssertionError("Missing migration assets.")
    for name in names:
        parts = Path(name).parts
        if any(part in {".env", ".gitkeep", "__pycache__", "tests", "tmp", "node_modules"} for part in parts):
            raise AssertionError("Unexpected development/sensitive artifact in wheel.")
        if not name.split("/")[0].endswith(".dist-info") and not name.endswith(".py") and name not in MIGRATION_ASSETS:
            raise AssertionError("Unexpected package resource payload.")
    return len(names)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--require-wheel-install", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    repository = Path(__file__).resolve().parents[2]
    if Path.cwd().resolve().is_relative_to(repository):
        raise AssertionError("Run this gate from outside the checkout.")
    report = {"outside_checkout": True, "isolated_python": bool(sys.flags.isolated)}
    if not sys.flags.isolated:
        raise AssertionError("Use Python -I to exclude checkout/PYTHONPATH imports.")
    if args.wheel:
        report["wheel_entries"] = verify_wheel(args.wheel)

    phase = {"name": "imports"}
    local_state = threading.local()
    original_pair = socket.socketpair
    original_getitem = os._Environ.__getitem__
    protected = {"DATABASE_URL", "MIGRATION_DATABASE_URL", "TEST_DATABASE_URL", "TEST_DATABASE_ADMIN_URL", "APP_ENV", "DB_POOL_SIZE", "DB_MAX_OVERFLOW", "DB_POOL_TIMEOUT", "DB_CONNECT_TIMEOUT", "DB_STATEMENT_TIMEOUT_MS"}

    def checked_environment(environment, key):
        if key in protected:
            raise AssertionError("Import attempted to read application configuration.")
        return original_getitem(environment, key)

    def local_pair(*pair_args, **pair_kwargs):
        local_state.pair = True
        try:
            return original_pair(*pair_args, **pair_kwargs)
        finally:
            local_state.pair = False

    def audit(event, event_args):
        if event in {"socket.connect", "socket.bind", "socket.getaddrinfo"}:
            if phase["name"] == "imports" or not getattr(local_state, "pair", False):
                raise AssertionError("Unexpected network activity.")

    sys.addaudithook(audit)
    modules = []
    installed_roots = {
        Path(sysconfig.get_path(kind)).resolve() for kind in ("purelib", "platlib")
    }
    from sqlalchemy.engine import Engine
    from sqlalchemy.orm import Session, sessionmaker
    denied_resource = AssertionError("Import attempted database resource construction.")
    with (
        patch.object(os._Environ, "__getitem__", checked_environment),
        patch.object(Engine, "__init__", side_effect=denied_resource),
        patch.object(Session, "__init__", side_effect=denied_resource),
        patch.object(sessionmaker, "__init__", side_effect=denied_resource),
        patch.object(threading.Thread, "start", side_effect=AssertionError("Import started a thread.")),
    ):
        for root in sorted(ROOTS):
            package = importlib.import_module(root)
            if args.require_wheel_install and not any(
                Path(package.__file__).resolve().is_relative_to(location)
                for location in installed_roots
            ):
                raise AssertionError("Expected an independently installed wheel.")
            modules.append(root)
            for item in pkgutil.walk_packages(package.__path__, root + "."):
                importlib.import_module(item.name)
                modules.append(item.name)
    report["imported_modules"] = len(modules)
    report["import_configuration_reads"] = 0
    report["import_network_activity"] = 0
    report["import_database_resources"] = 0
    from importlib.resources import files
    for name in MIGRATION_ASSETS:
        relative = name.split("/", 1)[1]
        assert files("travel_concierge_database").joinpath(relative).is_file()
    from travel_concierge_database.migration import run_migration
    assert run_migration("heads") == "20261221_0002"
    assert "CREATE TABLE public.trip_drafts" in run_migration("sql")
    report["installed_migration_assets"] = len(MIGRATION_ASSETS)
    report["migration_head"] = "20261221_0002"
    if args.require_wheel_install:
        report["wheel_install_locations_verified"] = True

    if args.smoke:
        phase["name"] = "runtime"
        import anyio
        from sqlalchemy.engine import URL
        from travel_concierge_api.main import create_app
        from travel_concierge_shared.config import Settings

        settings = Settings(
            app_env="test",
            database_url=URL.create(
                drivername="postgresql+psycopg", username="synthetic_local",
                password=secrets.token_urlsafe(24), host="127.0.0.1",
                database="travel_concierge_test",
            ).render_as_string(hide_password=False),
            db_pool_size=2, db_max_overflow=0, db_pool_timeout=1,
            db_connect_timeout=2, db_statement_timeout_ms=1000,
        )
        app = create_app(settings)

        async def request(path):
            messages = []
            async def receive():
                return {"type": "http.request", "body": b"", "more_body": False}
            async def send(message):
                messages.append(message)
            await app({
                "type": "http", "http_version": "1.1", "method": "GET",
                "scheme": "http", "path": path, "raw_path": path.encode("ascii"),
                "root_path": "", "query_string": b"", "headers": [],
                "server": ("127.0.0.1", 0), "client": ("127.0.0.1", 0),
            }, receive, send)
            status = next(message["status"] for message in messages if message["type"] == "http.response.start")
            body = b"".join(message.get("body", b"") for message in messages if message["type"] == "http.response.body")
            return status, json.loads(body)

        async def smoke():
            async with app.router.lifespan_context(app):
                assert app.state.started
                assert await request("/health/live") == (200, {"status": "ok"})
                status, body = await request("/health/ready")
                assert status == 503 and body["error"]["code"] == "not_ready"
            assert app.state.resources is None and not app.state.started

        with patch.object(socket, "socketpair", local_pair):
            anyio.run(smoke)
        report["runtime_smoke"] = {"startup": True, "liveness": 200, "readiness": 503, "cleanup": True}
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
