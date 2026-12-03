"""Executed by Alembic only; online operations require the guarded runner."""
from alembic import context

from travel_concierge_database.migration import MigrationError, verify_allocation
from travel_concierge_database.models import Base


def run_migrations() -> None:
    if context.is_offline_mode():
        context.configure(
            dialect_name="postgresql", target_metadata=Base.metadata,
            literal_binds=True, version_table_schema="public",
        )
        with context.begin_transaction():
            context.run_migrations()
        return
    connection = context.config.attributes.get("connection")
    allocation = context.config.attributes.get("allocation")
    if connection is None or allocation is None:
        raise MigrationError("Online migrations require an explicitly verified allocation.")
    verify_allocation(connection, allocation)
    context.configure(
        connection=connection, target_metadata=Base.metadata,
        compare_type=True, compare_server_default=True, include_schemas=True,
        version_table_schema="public",
        # PostgreSQL reflection normalizes its default public schema to None.
        # Exclude only Alembic's own metadata, including that normalized form.
        include_object=lambda obj, name, kind, reflected, compare_to: not (
            kind == "table" and name == "alembic_version" and obj.schema in {None, "public"}
        ),
    )
    with context.begin_transaction():
        context.run_migrations()


run_migrations()
