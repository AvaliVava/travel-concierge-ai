"""Account foundation only. Forward-only; legacy drafts are not changed."""
from alembic import op
import sqlalchemy as sa

revision = "20261221_0002"
down_revision = "20261201_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "accounts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("issuer", sa.String(512, collation="C"), nullable=False),
        sa.Column("subject", sa.String(255, collation="C"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.PrimaryKeyConstraint("id", name="pk_accounts"),
        sa.UniqueConstraint("issuer", "subject", name="uq_accounts_issuer_subject"),
        sa.CheckConstraint("char_length(issuer) BETWEEN 1 AND 512", name=op.f("ck_accounts_issuer_length")),
        sa.CheckConstraint("char_length(subject) BETWEEN 1 AND 255", name=op.f("ck_accounts_subject_length")),
        sa.CheckConstraint("subject !~ '[^!-~]'", name=op.f("ck_accounts_subject_format")),
        schema="public",
    )
    # The runtime cannot explicitly set active/created_at or reactivate an account.
    op.execute("GRANT SELECT ON TABLE public.accounts TO tc_api")
    op.execute("GRANT INSERT (id, issuer, subject) ON TABLE public.accounts TO tc_api")


def downgrade() -> None:
    raise RuntimeError("Account migrations are forward-only; use a separately reviewed forward correction.")
