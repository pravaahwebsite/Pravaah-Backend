"""Track private Drive copies of approved payment screenshots."""

import sqlalchemy as sa
from alembic import op

revision = "d29cb5629d4b"
down_revision = "ca1e73f12e41"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "payments", sa.Column("upi_drive_file_id", sa.String(), nullable=True)
    )


def downgrade():
    op.drop_column("payments", "upi_drive_file_id")
