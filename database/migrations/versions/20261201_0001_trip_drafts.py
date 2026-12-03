"""Initial synthetic draft schema. Downgrade irreversibly loses draft rows."""
from alembic import op
import sqlalchemy as sa

revision = "20261201_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trip_drafts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("label", sa.String(120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.PrimaryKeyConstraint("id", name="pk_trip_drafts"),
        sa.CheckConstraint("char_length(label) BETWEEN 1 AND 120",
                           name=op.f("ck_trip_drafts_label_length")),
        schema="public",
    )
    # Existing local roles only. No broad/default/future-table grants.
    op.execute("GRANT USAGE ON SCHEMA public TO tc_api")
    op.execute("GRANT SELECT, INSERT ON TABLE public.trip_drafts TO tc_api")
    op.execute("GRANT SELECT ON TABLE public.alembic_version TO tc_api")


def downgrade() -> None:
    op.drop_table("trip_drafts", schema="public")
