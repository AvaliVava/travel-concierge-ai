"""Fresh, read-only connectivity/revision/schema verification; never migrate."""
from alembic.runtime.migration import MigrationContext
import re
from sqlalchemy import Boolean, DateTime, String, Uuid, inspect, text

from travel_concierge_database.migration import supported_head
from travel_concierge_database.session import DatabaseResources


def schema_matches(connection) -> bool:
    inspector = inspect(connection)
    if set(inspector.get_table_names(schema="public")) != {"alembic_version", "trip_drafts", "accounts"}:
        return False
    columns = {column["name"]: column for column in inspector.get_columns("trip_drafts", schema="public")}
    if set(columns) != {"id", "label", "created_at"} or any(c["nullable"] for c in columns.values()):
        return False
    if not (
        isinstance(columns["id"]["type"], Uuid)
        and columns["id"]["default"] is None
        and isinstance(columns["label"]["type"], String)
        and columns["label"]["type"].length == 120
        and columns["label"]["default"] is None
        and isinstance(columns["created_at"]["type"], DateTime)
        and columns["created_at"]["type"].timezone
        and (columns["created_at"]["default"] or "").upper() == "CURRENT_TIMESTAMP"
    ):
        return False
    primary = inspector.get_pk_constraint("trip_drafts", schema="public")
    checks = inspector.get_check_constraints("trip_drafts", schema="public")
    if len(checks) != 1:
        return False
    expression = re.sub(r"[\s()\"]", "", checks[0]["sqltext"].lower().replace("::text", ""))
    return (
        primary["name"] == "pk_trip_drafts" and primary["constrained_columns"] == ["id"]
        and checks[0]["name"] == "ck_trip_drafts_label_length"
        and expression in {"char_lengthlabelbetween1and120", "char_lengthlabel>=1andchar_lengthlabel<=120"}
        and account_schema_matches(connection)
    )


def account_schema_matches(connection) -> bool:
    inspector = inspect(connection)
    columns = {c["name"]: c for c in inspector.get_columns("accounts", schema="public")}
    if set(columns) != {"id", "issuer", "subject", "created_at", "active"} or any(c["nullable"] for c in columns.values()):
        return False
    if not (isinstance(columns["id"]["type"], Uuid) and columns["id"]["default"] is None
            and isinstance(columns["issuer"]["type"], String) and columns["issuer"]["type"].length == 512
            and isinstance(columns["subject"]["type"], String) and columns["subject"]["type"].length == 255
            and columns["issuer"]["default"] is None and columns["subject"]["default"] is None
            and isinstance(columns["created_at"]["type"], DateTime) and columns["created_at"]["type"].timezone
            and (columns["created_at"]["default"] or "").upper() == "CURRENT_TIMESTAMP"
            and isinstance(columns["active"]["type"], Boolean) and columns["active"]["default"] == "true"):
        return False
    pk = inspector.get_pk_constraint("accounts", schema="public")
    unique = inspector.get_unique_constraints("accounts", schema="public")
    if pk["name"] != "pk_accounts" or pk["constrained_columns"] != ["id"] or len(unique) != 1:
        return False
    if unique[0]["name"] != "uq_accounts_issuer_subject" or unique[0]["column_names"] != ["issuer", "subject"]:
        return False
    if inspector.get_foreign_keys("accounts", schema="public"):
        return False
    # PostgreSQL reflection omits the PK index but includes the unique
    # constraint's backing index. Do not mistake that duplicate for extra DDL.
    indexes = inspector.get_indexes("accounts", schema="public")
    if len(indexes) != 1:
        return False
    index = indexes[0]
    if (index["name"] != "uq_accounts_issuer_subject" or index["column_names"] != ["issuer", "subject"]
            or index["unique"] is not True or index.get("duplicates_constraint") != "uq_accounts_issuer_subject"):
        return False
    checks = {c["name"]: re.sub(r"[\s()\"]", "", c["sqltext"].lower().replace("::text", ""))
              for c in inspector.get_check_constraints("accounts", schema="public")}
    for name, size in (("issuer", 512), ("subject", 255)):
        expression = checks.pop("ck_accounts_" + name + "_length", None)
        if expression not in {f"char_length{name}between1and{size}", f"char_length{name}>=1andchar_length{name}<={size}"}:
            return False
    if checks != {"ck_accounts_subject_format": "subject!~'[^!-~]'"}:
        return False
    collations = connection.execute(text(
        "SELECT a.attname,c.collname FROM pg_attribute a JOIN pg_collation c ON c.oid=a.attcollation "
        "WHERE a.attrelid='public.accounts'::regclass AND a.attname IN ('issuer','subject') ORDER BY a.attname"
    )).all()
    return list(map(tuple, collations)) == [("issuer", "C"), ("subject", "C")]


def runtime_access_matches(connection) -> bool:
    permissions = connection.execute(text(
        "SELECT has_table_privilege(current_user,'public.accounts','SELECT'), "
        "has_column_privilege(current_user,'public.accounts','id','INSERT'), "
        "has_column_privilege(current_user,'public.accounts','issuer','INSERT'), "
        "has_column_privilege(current_user,'public.accounts','subject','INSERT'), "
        "NOT has_column_privilege(current_user,'public.accounts','active','INSERT'), "
        "NOT has_column_privilege(current_user,'public.accounts','created_at','INSERT'), "
        "NOT has_table_privilege(current_user,'public.accounts','UPDATE'), "
        "NOT has_table_privilege(current_user,'public.accounts','DELETE'), "
        "NOT has_table_privilege(current_user,'public.accounts','TRUNCATE'), "
        "NOT has_schema_privilege(current_user,'public','CREATE'), "
        "NOT EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid='public.accounts'::regclass "
        "AND a.attnum>0 AND NOT a.attisdropped AND has_column_privilege(current_user,a.attrelid,a.attnum,'UPDATE')), "
        "(SELECT tableowner='tc_migration' FROM pg_tables WHERE schemaname='public' AND tablename='accounts')"
    )).one()
    return all(value is True for value in permissions)


def database_ready(resources: DatabaseResources) -> bool:
    try:
        expected = supported_head()
        with resources.engine.connect() as connection:
            if connection.execute(text("SELECT 1")).scalar_one() != 1:
                return False
            actual = MigrationContext.configure(
                connection, opts={"version_table_schema": "public"},
            ).get_current_heads()
            if actual != (expected,) or not schema_matches(connection) or not runtime_access_matches(connection):
                return False
            # Check runtime SELECT authority as well as catalog visibility.
            connection.execute(text("SELECT id, label, created_at FROM public.trip_drafts WHERE false"))
            connection.execute(text("SELECT id, issuer, subject, created_at, active FROM public.accounts WHERE false"))
            return True
    except Exception:
        return False
