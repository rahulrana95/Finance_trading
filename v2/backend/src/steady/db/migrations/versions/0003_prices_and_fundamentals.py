"""Saved daily prices and annual results, so screens do not refetch everything."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    op.create_table(
        "price_history",
        sa.Column("symbol", sa.String(32), primary_key=True),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("closes", sa.JSON, nullable=False),
    )
    op.create_table(
        "fundamentals",
        sa.Column("symbol", sa.String(32), primary_key=True),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("body", sa.JSON, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("fundamentals")
    op.drop_table("price_history")
