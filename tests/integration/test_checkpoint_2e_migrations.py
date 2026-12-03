"""Real revision round trip on the separate, newly owned migration target."""
from uuid import uuid4

from alembic.runtime.migration import MigrationContext
import pytest
from sqlalchemy import inspect, text

from travel_concierge_database.migration import supported_head
from travel_concierge_database.readiness import schema_matches

pytestmark = [pytest.mark.integration, pytest.mark.migration]


def test_migration_upgrade_downgrade_reupgrade_drift(pg):
    assert pg.count("migration") == 0
    pg.migrate("downgrade")
    with pg.owner("migration") as connection:
        assert connection.exec_driver_sql("SELECT to_regclass('public.trip_drafts')").scalar_one() is None
    pg.migrate("upgrade")
    with pg.owner("migration") as connection:
        assert set(inspect(connection).get_table_names(schema="public")) == {"trip_drafts", "alembic_version"}
        assert schema_matches(connection)
        assert MigrationContext.configure(connection, opts={"version_table_schema": "public"}).get_current_heads() == (supported_head(),)
        connection.execute(text("INSERT INTO public.trip_drafts(id,label) VALUES (:id,:label)"),
                           {"id": uuid4(), "label": "Synthetic migration data-loss proof"})
    pg.migrate("check")
    pg.migrate("downgrade")
    with pg.owner("migration") as connection:
        assert inspect(connection).get_table_names(schema="public") == ["alembic_version"]
        assert MigrationContext.configure(connection, opts={"version_table_schema": "public"}).get_current_heads() == ()
    pg.migrate("upgrade")
    pg.migrate("check")
    assert pg.count("migration") == 0
    pg.evidence["migration_roundtrip"] = {"upgrade": True, "synthetic_row_lost_at_downgrade": True,
                                          "base_table_absent": True, "reupgrade_empty": True,
                                          "drift_check": True, "separate_from_application": True}
