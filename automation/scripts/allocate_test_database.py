"""Explicit purpose-bound allocation; legacy 2D or account-foundation targets only.

Never deletes a database or changes existing roles. Historical purpose is the
default; account targets require the explicit milestone-3e-accounts selection.

The local allocator creates its own empty database. The existing bootstrap role
performs a bounded ownership handoff because CREATEDB does not grant SET ROLE.
Only then may the existing migration role perform application DDL.
"""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import uuid

from psycopg import sql

import local_postgres as local
from travel_concierge_database.migration import Allocation


def allocate(directory: Path, *, purpose: str = "checkpoint-2d") -> dict:
    local.require(purpose in {"checkpoint-2d", "milestone-3e-accounts"}, "unsupported_allocation_purpose")
    directory = directory.resolve()
    local.require(directory.is_relative_to(local.ROOT / "tmp"), "allocation_must_be_in_ignored_tmp")
    local.ignored(directory / "allocation.json")
    local.require(not directory.exists(), "allocation_directory_already_exists")
    config = local.load_config()
    baseline = local.verify_existing(config) if purpose == "milestone-3e-accounts" else local.verify(config)
    database = "travel_concierge_test_" + uuid.uuid4().hex
    allocation_id = uuid.uuid4().hex
    directory.mkdir(parents=True)
    local.secure_acl(directory, directory=True)
    # Persist intent first. Interrupted allocations are retained for investigation.
    intent = directory / "allocation-intent.json"
    intent.write_text(json.dumps({"database": database, "allocation_id": allocation_id,
                                  "cluster_allocation": config.allocation,
                                  "system_identifier": baseline["system_identifier"], "purpose": purpose}, indent=2), encoding="utf-8")
    local.secure_acl(intent)
    with local.connect(config.targets["allocator"]) as connection:
        local.require(connection.execute("SELECT oid FROM pg_database WHERE datname = %s", (database,)).fetchone() is None,
                      "generated_database_already_exists")
        connection.execute(sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(sql.Identifier(database)))
        identity = connection.execute(
            "SELECT d.oid::bigint, r.rolname FROM pg_database d JOIN pg_roles r ON r.oid = d.datdba WHERE d.datname = %s",
            (database,),
        ).fetchone()
        local.require(identity[1] == "tc_test_allocator", "new_database_owner_mismatch")
    allocation = Allocation(database, allocation_id, identity[0], "tc_migration", "127.0.0.1",
                            config.port, baseline["system_identifier"], purpose=purpose)
    bootstrap = config.targets["api"].set(username="tc_local_admin", password=config.passwords["bootstrap"], database="postgres")
    with local.connect(bootstrap) as connection:
        current = connection.execute(
            "SELECT d.oid::bigint, r.rolname FROM pg_database d JOIN pg_roles r ON r.oid = d.datdba WHERE d.datname = %s",
            (database,),
        ).fetchone()
        local.require(current == identity, "new_database_identity_changed")
        connection.execute(sql.SQL("COMMENT ON DATABASE {} IS {}").format(sql.Identifier(database), sql.Literal(allocation.marker)))
        connection.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(sql.Identifier(database)))
        connection.execute(sql.SQL("ALTER DATABASE {} OWNER TO tc_migration").format(sql.Identifier(database)))
        connection.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO tc_api").format(sql.Identifier(database)))
        connection.execute(sql.SQL("ALTER DATABASE {} SET timezone = 'UTC'").format(sql.Identifier(database)))
    with local.connect(config.targets["migration"].set(database=database)) as connection:
        actual = connection.execute(
            "SELECT current_database(), current_user, d.oid::bigint, shobj_description(d.oid, 'pg_database') "
            "FROM pg_database d WHERE d.datname = current_database()"
        ).fetchone()
        local.require(actual == (database, "tc_migration", allocation.database_oid, allocation.marker), "allocation_handoff_failed")
        local.require(connection.execute("SELECT count(*) FROM pg_tables WHERE schemaname = 'public'").fetchone()[0] == 0,
                      "allocated_database_not_empty")
        connection.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
        connection.execute("GRANT USAGE ON SCHEMA public TO tc_api")
    record = directory / "allocation.json"
    record.write_text(json.dumps(asdict(allocation), indent=2), encoding="utf-8")
    local.secure_acl(record)
    environment = directory / ".env.allocated-postgres"
    api_url = config.targets["api"].set(database=database).render_as_string(hide_password=False)
    migration_url = config.targets["migration"].set(database=database).render_as_string(hide_password=False)
    environment.write_text("APP_ENV=test\nDATABASE_URL=" + api_url + "\nMIGRATION_DATABASE_URL=" + migration_url
                           + "\nTEST_DATABASE_URL=" + api_url + "\n", encoding="utf-8")
    local.secure_acl(environment)
    return {"database": database, "database_oid": allocation.database_oid, "owner": allocation.owner,
            "purpose": purpose,
            "allocation_id": allocation_id, "system_identifier": allocation.system_identifier,
            "allocation_record": str(record.relative_to(local.ROOT)), "empty_database_verified": True}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--purpose", choices=["checkpoint-2d", "milestone-3e-accounts"], default="checkpoint-2d")
    args = parser.parse_args()
    try:
        print(json.dumps(allocate(args.directory, purpose=args.purpose), sort_keys=True))
        return 0
    except Exception:
        print("Disposable allocation failed. Inspect the recorded intent privately; no cleanup or retry was attempted.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
