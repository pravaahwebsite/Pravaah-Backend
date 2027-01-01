import sqlalchemy as sa
from alembic import op

revision = "82d9a91bc542"
down_revision = "a6ab01ef4d72"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "revoked_auth_tokens",
        sa.Column("digest", sa.String(64), primary_key=True),
        sa.Column("expires_at", sa.BigInteger(), nullable=False),
    )
    op.create_index(
        "ix_revoked_auth_tokens_expires_at", "revoked_auth_tokens", ["expires_at"]
    )


def downgrade():
    op.drop_index("ix_revoked_auth_tokens_expires_at", table_name="revoked_auth_tokens")
    op.drop_table("revoked_auth_tokens")
