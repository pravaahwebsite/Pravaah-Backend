"""Add the Primary SuperAccount flag."""

import sqlalchemy as sa
from alembic import op

revision = "399fea9057aa"
down_revision = "2fa7c34b8431"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "users",
        sa.Column(
            "is_primary", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )
    primary_only = sa.column("is_primary").is_(True)
    op.create_index(
        "uq_users_single_primary",
        "users",
        ["is_primary"],
        unique=True,
        postgresql_where=primary_only,
        sqlite_where=primary_only,
    )


def downgrade():
    op.drop_index("uq_users_single_primary", table_name="users")
    op.drop_column("users", "is_primary")
