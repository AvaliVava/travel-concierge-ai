"""Packaged, local-only migration commands; no configuration/I/O at import.

Online commands require a recorded disposable target. The accounts head requires
its new allocation purpose; account downgrades are refused. No development DDL,
arbitrary revision selection or stamp command is exposed.
"""
import argparse
from dataclasses import dataclass
from importlib.resources import files
import io
import json
from pathlib import Path
import re

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection
from sqlalchemy.pool import NullPool

from travel_concierge_shared.database_targets import local_target


class MigrationError(RuntimeError):
    """Fixed diagnostic; no driver exception or URL is exposed."""


@dataclass(frozen=True)
class Allocation:
    database: str
    allocation_id: str
    database_oid: int
    owner: str
    host: str
    port: int
    system_identifier: str
    purpose: str = "checkpoint-2d"

    @classmethod
    def read(cls, path: Path) -> "Allocation":
        try:
            result = cls(**json.loads(path.read_text(encoding="utf-8")))
            if (
                re.fullmatch(r"travel_concierge_test_[0-9a-f]{32}", result.database) is None
                or re.fullmatch(r"[0-9a-f]{32}", result.allocation_id) is None
                or type(result.database_oid) is not int or result.database_oid <= 0
                or result.owner != "tc_migration" or result.host != "127.0.0.1"
                or type(result.port) is not int or not 1024 <= result.port <= 65535
                or re.fullmatch(r"[0-9]{10,}", result.system_identifier) is None
                or result.purpose not in {"checkpoint-2d", "milestone-3e-accounts"}
            ):
                raise ValueError
            return result
        except Exception:
            raise MigrationError("Missing or invalid disposable allocation record.") from None

    @property
    def marker(self) -> str:
        return "travel-concierge-ai:" + self.purpose + ":" + self.allocation_id


class MigrationSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=None, extra="ignore", case_sensitive=True, hide_input_in_errors=True,
    )
    migration_database_url: SecretStr = Field(validation_alias="MIGRATION_DATABASE_URL")


def validate_migration_target(value: str, allocation: Allocation):
    target = local_target(value)
    if (target.host, target.port, target.database, target.username) != (
        allocation.host, allocation.port, allocation.database, allocation.owner,
    ):
        raise MigrationError("Migration target does not match its recorded allocation and DDL role.")
    return target


def verify_allocation(connection: Connection, allocation: Allocation) -> None:
    validate_migration_target(connection.engine.url.render_as_string(hide_password=False), allocation)
    actual = connection.execute(text(
        "SELECT current_database(), current_user, d.oid::bigint, r.rolname, "
        "shobj_description(d.oid, 'pg_database'), current_setting('server_version_num')::int "
        "FROM pg_database d JOIN pg_roles r ON r.oid = d.datdba "
        "WHERE d.datname = current_database()"
    )).one()
    if tuple(actual[:5]) != (
        allocation.database, allocation.owner, allocation.database_oid,
        allocation.owner, allocation.marker,
    ) or not 180000 <= actual[5] < 190000:
        raise MigrationError("Disposable database identity or ownership verification failed.")
    if allocation.purpose == "milestone-3e-accounts":
        system = connection.execute(text("SELECT system_identifier::text FROM pg_control_system()")).scalar_one()
        if system != allocation.system_identifier:
            raise MigrationError("Disposable cluster identity verification failed.")


def alembic_config(*, output: io.StringIO | None = None) -> Config:
    directory = Path(str(files("travel_concierge_database").joinpath("migrations")))
    return Config(str(directory / "alembic.ini"), stdout=output or io.StringIO(), output_buffer=output)


def supported_head() -> str:
    heads = ScriptDirectory.from_config(alembic_config()).get_heads()
    if len(heads) != 1:
        raise MigrationError("Exactly one supported migration head is required.")
    return heads[0]


def run_migration(action: str, *, value: str | None = None,
                  allocation: Allocation | None = None, revision: str = "head") -> str:
    output = io.StringIO()
    config = alembic_config(output=output)
    try:
        if revision not in {"head", "20261201_0001"} or (revision != "head" and action != "upgrade"):
            raise MigrationError("Unsupported migration revision selection.")
        if action == "heads":
            return supported_head()
        if action == "history":
            command.history(config)
        elif action == "sql":
            command.upgrade(config, "head", sql=True)
        elif action in {"upgrade", "downgrade", "check"}:
            if value is None or allocation is None:
                raise MigrationError("Explicit migration settings and an allocation are required.")
            target = validate_migration_target(value, allocation)
            if allocation.purpose == "milestone-3e-accounts" and action == "downgrade":
                raise MigrationError("Account allocations are forward-only.")
            if (action in {"upgrade", "check"} and revision == "head"
                    and allocation.purpose != "milestone-3e-accounts"):
                raise MigrationError("The account head requires a newly purpose-bound account allocation.")
            engine = create_engine(
                target, poolclass=NullPool, echo=False, hide_parameters=True,
                connect_args={"connect_timeout": 2, "options": "-c statement_timeout=1000 -c timezone=UTC"},
            )
            try:
                # Identity check and DDL share the same connection/transaction.
                with engine.begin() as connection:
                    verify_allocation(connection, allocation)
                    config.attributes.update(connection=connection, allocation=allocation)
                    if action == "check":
                        command.check(config)
                    elif action == "upgrade":
                        command.upgrade(config, revision)
                    else:
                        command.downgrade(config, "base")
            finally:
                engine.dispose()
        else:
            raise MigrationError("Unsupported migration command.")
        return output.getvalue()
    except Exception:
        raise MigrationError("Migration command failed; verify the allocated target and schema privately.") from None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["heads", "history", "sql", "upgrade", "downgrade", "check"])
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--allocation", type=Path)
    parser.add_argument("--revision", choices=["head", "20261201_0001"], default="head")
    args = parser.parse_args()
    try:
        kwargs = {}
        if args.action in {"upgrade", "downgrade", "check"}:
            if args.allocation is None:
                raise MigrationError("A recorded disposable allocation is required.")
            settings = MigrationSettings(_env_file=args.env_file)
            kwargs = dict(value=settings.migration_database_url.get_secret_value(),
                          allocation=Allocation.read(args.allocation))
        result = run_migration(args.action, revision=args.revision, **kwargs)
        print(result.strip() or "Migration command completed.")
        return 0
    except Exception:
        print("Migration command failed; no credentials or driver diagnostics are displayed.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
