"""Require a separately recorded recipient credit for UPI approval."""

import sqlalchemy as sa
from alembic import op

revision = "ca1e73f12e41"
down_revision = "32ad2e49c2c1"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "upi_credits",
        sa.Column("utr", sa.String(12), primary_key=True),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("amount > 0", name="positive_upi_credit"),
    )
    if op.get_context().dialect.name == "postgresql":
        op.execute("ALTER TABLE upi_credits ENABLE ROW LEVEL SECURITY")


def downgrade():
    op.drop_table("upi_credits")
