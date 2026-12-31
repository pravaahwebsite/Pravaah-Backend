"""Add Day 0 and preserve accommodation registration details and quotes."""

import sqlalchemy as sa
from alembic import op

revision = "a6ab01ef4d72"
down_revision = "d29cb5629d4b"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "accommodations",
        sa.Column("day0", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column(
        "accommodations", sa.Column("student_details", sa.JSON(), nullable=True)
    )
    op.add_column(
        "accommodations", sa.Column("quoted_amount", sa.Integer(), nullable=True)
    )


def downgrade():
    op.drop_column("accommodations", "quoted_amount")
    op.drop_column("accommodations", "student_details")
    op.drop_column("accommodations", "day0")
