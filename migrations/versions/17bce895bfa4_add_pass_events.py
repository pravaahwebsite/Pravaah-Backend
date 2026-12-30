"""Store event selections on the pass."""

import sqlalchemy as sa
from alembic import op

revision = "17bce895bfa4"
down_revision = "bbd8b2c2adb4"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("passes", sa.Column("events", sa.JSON(), nullable=True))


def downgrade():
    op.drop_column("passes", "events")
