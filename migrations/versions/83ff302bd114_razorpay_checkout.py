"""Support Razorpay and multiple passes per payment."""

import sqlalchemy as sa
from alembic import op

revision = "83ff302bd114"
down_revision = "17bce895bfa4"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("payments") as batch:
        for key in ("checkout_id", "gateway_order_id", "gateway_payment_id"):
            batch.add_column(sa.Column(key, sa.String(), nullable=True))
            batch.create_unique_constraint(f"uq_payments_{key}", [key])
    if op.get_bind().dialect.name == "sqlite":
        # SQLite's original unique constraint has no explicit name.
        options = {"naming_convention": {"uq": "%(table_name)s_%(column_0_name)s_key"}}
    else:
        options = {}
    with op.batch_alter_table("passes", **options) as batch:
        batch.drop_constraint("passes_payment_id_key", type_="unique")
        batch.add_column(sa.Column("participant", sa.JSON(), nullable=True))
        batch.create_index("ix_passes_payment_id", ["payment_id"])
    op.drop_index("unique_event_attendance", table_name="logs")


def downgrade():
    op.create_index(
        "unique_event_attendance", "logs", ["user_id", "event"], unique=True
    )
    with op.batch_alter_table("passes") as batch:
        batch.drop_index("ix_passes_payment_id")
        batch.drop_column("participant")
        batch.create_unique_constraint("passes_payment_id_key", ["payment_id"])
    with op.batch_alter_table("payments") as batch:
        for key in ("gateway_payment_id", "gateway_order_id", "checkout_id"):
            batch.drop_constraint(f"uq_payments_{key}", type_="unique")
            batch.drop_column(key)
