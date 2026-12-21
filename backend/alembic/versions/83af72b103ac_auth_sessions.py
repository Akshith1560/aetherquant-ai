"""Add per-login refresh state without storing bearer credentials."""

import sqlalchemy as sa

from alembic import op

revision = "83af72b103ac"
down_revision = "7210478e9b43"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "auth_sessions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Uuid(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("current_jti", sa.Uuid(), nullable=False),
        sa.Column("expires_at", sa.BigInteger(), nullable=False),
    )
    for column in ("user_id", "expires_at"):
        op.create_index(f"ix_auth_sessions_{column}", "auth_sessions", [column])


def downgrade() -> None:
    op.drop_table("auth_sessions")
