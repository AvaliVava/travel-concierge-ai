"""Guarded checkpoint 2C utilities. Importing performs no setup or connection.

Use the installed 2B interpreter; no dependency installation is performed here.
All diagnostics are fixed categories: never print native errors, settings or DSNs.
"""
import argparse
import csv
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import sys
import uuid

from sqlalchemy.engine import URL

from travel_concierge_shared.database_targets import require_target, DatabaseTargetError

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "infrastructure/docker"
COMPOSE = DIRECTORY / "compose.postgres.yaml"
ENV_FILE = DIRECTORY / ".env.local-postgres"
SECRET_DIRECTORY = DIRECTORY / ".secrets/local-postgres"
PROJECT = "travel-concierge-ai-local"
VOLUME = "travel-concierge-ai-local-pg18-data"
IMAGE = "postgres:18.7-trixie@sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3"
CONTEXT = "desktop-linux"
ROLES = {
    "api": ("DATABASE_URL", "travel_concierge_dev", "tc_api"),
    "migration": ("MIGRATION_DATABASE_URL", "travel_concierge_dev", "tc_migration"),
    "allocator": ("TEST_DATABASE_ADMIN_URL", "travel_concierge_test_admin", "tc_test_allocator"),
}


class LocalPostgresError(RuntimeError):
    pass


def require(condition: bool, category: str) -> None:
    if not condition:
        raise LocalPostgresError(category)


@dataclass(frozen=True)
class LocalConfig:
    port: int
    allocation: str
    targets: dict = field(repr=False)
    passwords: dict = field(repr=False)


def check_port(port: int) -> None:
    require(type(port) is int and 1024 <= port <= 65535, "invalid_host_port")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            probe.bind(("127.0.0.1", port))
    except OSError:
        raise LocalPostgresError("host_port_unavailable") from None


def docker(*arguments: str, config: LocalConfig | None = None, timeout: int = 30):
    environment = os.environ.copy()
    if config is not None:
        environment["LOCAL_POSTGRES_PORT"] = str(config.port)
        environment["LOCAL_POSTGRES_ALLOCATION_ID"] = config.allocation
    try:
        result = subprocess.run(
            ["docker", "--context", CONTEXT, *arguments], cwd=ROOT,
            env=environment, capture_output=True, text=True, timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError):
        raise LocalPostgresError("docker_unavailable") from None
    require(result.returncode == 0, "docker_command_failed")
    return result.stdout


def compose(config: LocalConfig, *arguments: str, timeout: int = 30):
    return docker(
        "compose", "--project-name", PROJECT, "--env-file", str(ENV_FILE),
        "--file", str(COMPOSE), *arguments, config=config, timeout=timeout,
    )


def engine_check() -> None:
    context = json.loads(docker("context", "inspect", CONTEXT))[0]
    require(
        context["Endpoints"]["docker"]["Host"] == "npipe:////./pipe/dockerDesktopLinuxEngine",
        "unexpected_docker_endpoint",
    )
    info = json.loads(docker("info", "--format", "{{json .}}"))
    require(info["OSType"] == "linux" and info["Architecture"] == "x86_64", "unsupported_docker_platform")


def ignored(path: Path) -> None:
    result = subprocess.run(
        ["git", "check-ignore", "-q", "--", str(path.relative_to(ROOT))], cwd=ROOT,
        capture_output=True,
    )
    require(result.returncode == 0, "local_secret_path_not_ignored")


def secure_acl(path: Path, *, directory: bool = False) -> None:
    if os.name != "nt":
        path.chmod(0o700 if directory else 0o600)
        return
    try:
        identity = subprocess.check_output(["whoami", "/user", "/fo", "csv", "/nh"], text=True)
        sid = next(csv.reader(identity.splitlines()))[1]
        require(re.fullmatch(r"S-[0-9-]+", sid) is not None, "invalid_local_user_identity")
        suffix = ":(OI)(CI)F" if directory else ":F"
        result = subprocess.run(
            ["icacls", str(path), "/inheritance:r", "/grant:r", "*" + sid + suffix,
             "*S-1-5-18" + suffix, "*S-1-5-32-544" + suffix],
            capture_output=True,
        )
        require(result.returncode == 0, "private_file_acl_failed")
    except (OSError, subprocess.SubprocessError, IndexError):
        raise LocalPostgresError("private_file_acl_failed") from None


def load_config() -> LocalConfig:
    try:
        ignored(ENV_FILE)
        entries = {}
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                key, separator, value = line.partition("=")
                require(bool(separator) and key not in entries, "invalid_local_configuration")
                entries[key] = value
        require(set(entries) == {"LOCAL_POSTGRES_PORT", "LOCAL_POSTGRES_ALLOCATION_ID", *(v[0] for v in ROLES.values())}, "unexpected_configuration_keys")
        port = int(entries["LOCAL_POSTGRES_PORT"])
        require(1024 <= port <= 65535, "invalid_host_port")
        allocation = entries["LOCAL_POSTGRES_ALLOCATION_ID"]
        require(re.fullmatch(r"[0-9a-f]{32}", allocation) is not None, "invalid_allocation_identity")
        targets, passwords = {}, {}
        for role in ("bootstrap", *ROLES):
            password_path = SECRET_DIRECTORY / (role + "_password")
            ignored(password_path)
            require(not password_path.is_symlink(), "unexpected_secret_link")
            passwords[role] = password_path.read_text(encoding="utf-8").strip()
            require(re.fullmatch(r"[A-Za-z0-9_-]{40,}", passwords[role]) is not None, "invalid_local_credential")
        require(len(set(passwords.values())) == 4, "credentials_not_separate")
        for role, (key, database, username) in ROLES.items():
            target = require_target(entries[key], database=database, username=username, port=port)
            require(target.password == passwords[role], "credential_file_mismatch")
            targets[role] = target
        return LocalConfig(port, allocation, targets, passwords)
    except LocalPostgresError:
        raise
    except Exception:
        raise LocalPostgresError("missing_or_invalid_local_configuration") from None


def volume_info():
    names = docker("volume", "ls", "--format", "{{.Name}}").splitlines()
    return json.loads(docker("volume", "inspect", VOLUME))[0] if VOLUME in names else None


def containers():
    identifiers = docker("ps", "--all", "--quiet").splitlines()
    return json.loads(docker("inspect", *identifiers)) if identifiers else []


def labels_match(labels: dict, config: LocalConfig) -> bool:
    return labels.get("io.travel-concierge.owner") == PROJECT and labels.get("io.travel-concierge.allocation") == config.allocation


def validate_compose(document: dict, config: LocalConfig) -> None:
    require(document["name"] == PROJECT and set(document["services"]) == {"postgres"}, "unexpected_compose_project")
    service = document["services"]["postgres"]
    require(service["image"] == IMAGE and service["platform"] == "linux/amd64", "unexpected_database_image")
    require(service["restart"] == "no", "unexpected_restart_policy")
    ports = service["ports"]
    require(len(ports) == 1 and ports[0]["host_ip"] == "127.0.0.1" and ports[0]["protocol"] == "tcp" and int(ports[0]["target"]) == 5432 and int(ports[0]["published"]) == config.port, "unsafe_database_port_binding")
    require(service["environment"]["PGDATA"] == "/var/lib/postgresql/18/docker", "unexpected_data_directory")
    volumes = service["volumes"]
    require(any(v["type"] == "volume" and v["source"] == "postgres_data" and v["target"] == "/var/lib/postgresql" for v in volumes), "unexpected_data_mount")
    require(document["volumes"]["postgres_data"] == {"name": VOLUME, "external": True}, "unexpected_volume_definition")
    require(labels_match(service["labels"], config), "unexpected_project_labels")
    require(set(document["secrets"]) == {role + "_password" for role in ("bootstrap", *ROLES)}, "unexpected_secrets")
    require("SELECT 1" in " ".join(service["healthcheck"]["test"]), "missing_sql_healthcheck")


def preflight(config: LocalConfig) -> dict:
    engine_check()
    validate_compose(json.loads(compose(config, "config", "--format", "json")), config)
    volume = volume_info()
    if volume:
        require(labels_match(volume.get("Labels") or {}, config), "existing_volume_not_owned")
    own = []
    for container in containers():
        labels = container["Config"].get("Labels") or {}
        if labels.get("com.docker.compose.project") == PROJECT or container["Name"] == "/" + PROJECT + "-postgres-1":
            require(labels_match(labels, config), "existing_container_not_owned")
            require(container["Config"]["Image"] == IMAGE, "existing_container_image_mismatch")
            require(container["HostConfig"]["PortBindings"] == {"5432/tcp": [{"HostIp": "127.0.0.1", "HostPort": str(config.port)}]}, "existing_container_port_mismatch")
            require(any(m.get("Name") == VOLUME and m["Destination"] == "/var/lib/postgresql" for m in container["Mounts"]), "existing_container_mount_mismatch")
            own.append(container)
    require(len(own) <= 1, "unexpected_project_containers")
    if not own or not own[0]["State"]["Running"]:
        check_port(config.port)
    return {"project": PROJECT, "volume": VOLUME, "port": config.port, "host_ip": "127.0.0.1", "image": IMAGE, "platform": "linux/amd64", "existing_owned_volume": volume is not None}


def initialize(port: int) -> dict:
    engine_check()
    check_port(port)
    require(volume_info() is None, "existing_volume_requires_review")
    require(not any((c["Config"].get("Labels") or {}).get("com.docker.compose.project") == PROJECT for c in containers()), "existing_project_requires_review")
    require(not ENV_FILE.exists() and not SECRET_DIRECTORY.exists(), "existing_credentials_not_overwritten")
    ignored(ENV_FILE)
    ignored(SECRET_DIRECTORY / "api_password")
    passwords = {role: secrets.token_urlsafe(48) for role in ("bootstrap", *ROLES)}
    allocation = uuid.uuid4().hex
    lines = ["LOCAL_POSTGRES_PORT=" + str(port), "LOCAL_POSTGRES_ALLOCATION_ID=" + allocation]
    for role, (key, database, username) in ROLES.items():
        url = URL.create("postgresql+psycopg", username=username, password=passwords[role], host="127.0.0.1", port=port, database=database)
        lines.append(key + "=" + url.render_as_string(hide_password=False))
    SECRET_DIRECTORY.mkdir(parents=True, mode=0o700)
    secure_acl(SECRET_DIRECTORY, directory=True)
    for role, value in passwords.items():
        path = SECRET_DIRECTORY / (role + "_password")
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(value + "\n")
        path.chmod(0o600)
    with ENV_FILE.open("x", encoding="utf-8", newline="\n") as stream:
        secure_acl(ENV_FILE)
        stream.write("\n".join(lines) + "\n")
    ENV_FILE.chmod(0o600)
    return {"initialized": True, "port": port, "separate_credentials": 4, "secrets_printed": False}


def start(config: LocalConfig) -> dict:
    evidence = preflight(config)
    docker("pull", "--platform", "linux/amd64", IMAGE, timeout=180)
    if volume_info() is None:
        docker("volume", "create", "--label", "io.travel-concierge.owner=" + PROJECT,
               "--label", "io.travel-concierge.allocation=" + config.allocation, VOLUME)
    require(labels_match(volume_info().get("Labels") or {}, config), "volume_ownership_changed")
    compose(config, "up", "--detach", "--no-recreate", "--wait", "--wait-timeout", "90", "postgres", timeout=120)
    return {**evidence, "started": True}


def connect(target: URL):
    import psycopg
    try:
        return psycopg.connect(
            **target.translate_connect_args(username="user", database="dbname"),
            connect_timeout=2, options="-c statement_timeout=1000", autocommit=True,
        )
    except Exception:
        raise LocalPostgresError("sql_connection_failed") from None


def connection_failure_matches(error: Exception, expected_state: str) -> bool:
    # libpq connection errors on this platform omit SQLSTATE. Inspect only the
    # expected fixed category in memory; never emit/store the raw driver message.
    state = getattr(error, "sqlstate", None)
    category = {"28P01": "password authentication failed", "42501": "permission denied for database"}[expected_state]
    return state == expected_state or (state is None and category in str(error).lower())


def verify_existing(config: LocalConfig) -> dict:
    """Read-only current-cluster verification; never assumes application tables are empty."""
    preflight(config)
    own = [c for c in containers() if labels_match(c["Config"].get("Labels") or {}, config)]
    require(len(own) == 1 and own[0]["State"].get("Health", {}).get("Status") == "healthy", "database_not_healthy")
    report = {"container_id": own[0]["Id"], "image": own[0]["Config"]["Image"], "volume": VOLUME, "roles": {}}
    for role, target in config.targets.items():
        with connect(target) as connection:
            connection.execute("SET default_transaction_read_only=on")
            actual = connection.execute("SELECT current_database(), current_user, current_setting('server_version_num')::int").fetchone()
            require(actual[:2] == (target.database, target.username) and 180000 <= actual[2] < 190000, "unexpected_server_identity")
            flags = connection.execute("SELECT rolsuper, rolcreatedb, rolcreaterole, rolreplication, rolbypassrls FROM pg_roles WHERE rolname=current_user").fetchone()
            require(flags == (False, role == "allocator", False, False, False), "unexpected_role_privileges")
            require(connection.execute("SELECT count(*) FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname=current_user)").fetchone()[0] == 0, "unexpected_role_membership")
            report["roles"][role] = {"database": actual[0], "user": actual[1], "privileges": flags}
    bootstrap = config.targets["api"].set(username="tc_local_admin", password=config.passwords["bootstrap"], database="postgres")
    with connect(bootstrap) as connection:
        connection.execute("SET default_transaction_read_only=on")
        directory, system = connection.execute("SELECT current_setting('data_directory'), system_identifier::text FROM pg_control_system()").fetchone()
        require(directory == "/var/lib/postgresql/18/docker", "server_data_directory_mismatch")
        report["system_identifier"] = system
    return report


def verify(config: LocalConfig) -> dict:
    preflight(config)
    own = [c for c in containers() if labels_match(c["Config"].get("Labels") or {}, config)]
    require(len(own) == 1 and own[0]["State"].get("Health", {}).get("Status") == "healthy", "database_not_healthy")
    report = {"container": own[0]["Name"].lstrip("/"), "container_id": own[0]["Id"], "health": "healthy", "volume": VOLUME, "host_ip": "127.0.0.1", "host_port": config.port, "roles": {}}
    checks = 1
    for role, target in config.targets.items():
        with connect(target) as connection:
            identity = connection.execute("SELECT current_database(), current_user, current_setting('server_version'), current_setting('server_version_num')::int, 1").fetchone()
            require(identity[0] == target.database and identity[1] == target.username and identity[2].split()[0] == "18.7" and 180000 <= identity[3] < 190000 and identity[4] == 1, "unexpected_server_identity")
            privileges = connection.execute("SELECT rolsuper, rolcreatedb, rolcreaterole, rolreplication, rolbypassrls FROM pg_roles WHERE rolname = current_user").fetchone()
            require(privileges == (False, role == "allocator", False, False, False), "unexpected_role_privileges")
            memberships = connection.execute("SELECT count(*) FROM pg_auth_members WHERE member = (SELECT oid FROM pg_roles WHERE rolname = current_user)").fetchone()[0]
            require(memberships == 0, "unexpected_role_membership")
            schema_create, database_create, temporary = connection.execute("SELECT has_schema_privilege(current_user, 'public', 'CREATE'), has_database_privilege(current_user, current_database(), 'CREATE'), has_database_privilege(current_user, current_database(), 'TEMP')").fetchone()
            require(schema_create == (role != "api") and database_create == (role != "api"), "unexpected_schema_authority")
            tables = connection.execute("SELECT count(*) FROM pg_tables WHERE schemaname NOT IN ('pg_catalog', 'information_schema')").fetchone()[0]
            require(tables == 0, "unexpected_application_tables")
            checks += 5
            if role == "api":
                require(not temporary, "unexpected_api_temporary_authority")
                for statement in ("CREATE DATABASE travel_concierge_denied_" + uuid.uuid4().hex, "CREATE SCHEMA tc_denied_" + uuid.uuid4().hex):
                    try:
                        connection.execute(statement)
                    except Exception as error:
                        require(getattr(error, "sqlstate", None) == "42501", "unexpected_privilege_failure")
                    else:
                        raise LocalPostgresError("api_privilege_boundary_failed")
                    checks += 1
            report["roles"][role] = {"database": identity[0], "current_user": identity[1], "server_version": identity[2], "select_1": identity[4], "superuser": privileges[0], "createdb": privileges[1], "createrole": privileges[2], "create_schema": schema_create, "user_tables": tables}
    # Deliberately wrong credentials and cross-purpose access on this owned server.
    import psycopg
    for target, expected_state in (
        (config.targets["api"].set(password=secrets.token_urlsafe(48)), "28P01"),
        (config.targets["allocator"].set(database="travel_concierge_dev"), "42501"),
        (config.targets["api"].set(database="travel_concierge_test_admin"), "42501"),
    ):
        try:
            with psycopg.connect(**target.translate_connect_args(username="user", database="dbname"), connect_timeout=2, autocommit=True):
                pass
        except psycopg.OperationalError as error:
            require(connection_failure_matches(error, expected_state), "unexpected_connection_failure_category")
        else:
            raise LocalPostgresError("connection_failure_check_failed")
        checks += 1
    with connect(config.targets["api"]) as connection:
        require(connection.execute("SELECT 1").fetchone() == (1,), "post_failure_connection_failed")
    checks += 1
    bootstrap = config.targets["api"].set(username="tc_local_admin", password=config.passwords["bootstrap"], database="postgres")
    with connect(bootstrap) as connection:
        directory, identifier = connection.execute("SELECT current_setting('data_directory'), system_identifier::text FROM pg_control_system()").fetchone()
        require(directory == "/var/lib/postgresql/18/docker", "server_data_directory_mismatch")
    report["data_directory"] = directory
    report["system_identifier"] = identifier
    checks += 1
    report["live_checks_passed"] = checks
    report["api_denied_create_database_and_schema"] = True
    report["wrong_password_and_cross_target_connections_denied"] = True
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("init", "preflight", "start", "verify", "stop"))
    parser.add_argument("--port", type=int, default=5432, help="Used by init only.")
    arguments = parser.parse_args()
    try:
        if arguments.operation == "init":
            report = initialize(arguments.port)
        else:
            config = load_config()
            if arguments.operation == "preflight":
                report = preflight(config)
            elif arguments.operation == "start":
                report = start(config)
            elif arguments.operation == "verify":
                report = verify(config)
            else:
                preflight(config)
                compose(config, "stop", "postgres")
                report = {"stopped_project": PROJECT, "volume_retained": VOLUME}
        print(json.dumps(report, sort_keys=True))
        return 0
    except (LocalPostgresError, DatabaseTargetError) as error:
        print("Local PostgreSQL check failed: " + str(error), file=sys.stderr)
        return 1
    except Exception:
        print("Local PostgreSQL operation failed; no raw diagnostic was emitted.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
