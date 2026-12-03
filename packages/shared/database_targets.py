"""Command-specific local database guards; no configuration or I/O at import."""
import re

from sqlalchemy.engine import URL, make_url


class DatabaseTargetError(ValueError):
    """A diagnostic that never contains the rejected URL."""


def local_target(value: str) -> URL:
    try:
        if re.search(r"%(?![0-9a-fA-F]{2})", value):
            raise ValueError
        target = make_url(value)
        valid = (
            target.drivername == "postgresql+psycopg"
            and target.host in {"127.0.0.1", "localhost", "::1"}
            and target.port is not None and 0 < target.port < 65536
            and bool(target.database and target.database.strip())
            and bool(target.username and target.username.strip())
            and bool(target.password and target.password.strip())
            and not target.query
        )
        if not valid:
            raise ValueError
        return target
    except Exception:
        raise DatabaseTargetError("Invalid explicit local PostgreSQL target.") from None


def require_target(value: str, *, database: str, username: str, port: int) -> URL:
    target = local_target(value)
    if (target.host, target.port, target.database, target.username) != (
        "127.0.0.1", port, database, username,
    ):
        raise DatabaseTargetError("Database target does not match this command's local identity.")
    return target


def require_allocated_test_target(
    value: str, development_value: str, *, allocated_database: str | None,
) -> URL:
    """Future callers must supply exact recorded ownership, never a guessed name.

    This performs no allocation or deletion. A matching prefix alone is insufficient.
    """
    target, development = local_target(value), local_target(development_value)
    if (
        allocated_database is None
        or re.fullmatch(r"travel_concierge_test_[0-9a-f]{32}", allocated_database) is None
        or target.database != allocated_database
        or target.database == development.database
        or (target.host, target.port) != (development.host, development.port)
    ):
        raise DatabaseTargetError("An exact, allocated local test database is required.")
    return target
