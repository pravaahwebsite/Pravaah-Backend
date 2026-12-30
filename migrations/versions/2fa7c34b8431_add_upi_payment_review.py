"""Store UPI references and private receipts."""

import sqlalchemy as sa
from alembic import op

revision = "2fa7c34b8431"
down_revision = "83ff302bd114"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("payments", sa.Column("upi_utr", sa.String(), nullable=True))
    op.add_column("payments", sa.Column("upi_proof", sa.LargeBinary(), nullable=True))
    op.create_index("ix_payments_upi_utr", "payments", ["upi_utr"], unique=True)


def downgrade():
    op.drop_index("ix_payments_upi_utr", table_name="payments")
    op.drop_column("payments", "upi_proof")
    op.drop_column("payments", "upi_utr")
