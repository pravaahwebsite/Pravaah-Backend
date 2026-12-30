"""Record accommodation category and room type."""

import sqlalchemy as sa
from alembic import op

revision = "32ad2e49c2c1"
down_revision = "399fea9057aa"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("accommodations", sa.Column("category", sa.String(), nullable=True))
    op.add_column("accommodations", sa.Column("room_type", sa.String(), nullable=True))


def downgrade():
    op.drop_column("accommodations", "room_type")
    op.drop_column("accommodations", "category")
