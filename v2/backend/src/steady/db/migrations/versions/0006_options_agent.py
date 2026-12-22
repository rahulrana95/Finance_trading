"""Options paper agent: daily NSE option prices and the agent's append-only journal."""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"


def upgrade() -> None:
    op.create_table(
        "option_days",
        sa.Column("day", sa.Date, primary_key=True),
        sa.Column("holiday", sa.Boolean, nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("bars", sa.JSON, nullable=False),
    )
    op.create_table(
        "agent_events",
        sa.Column("seq", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("kind", sa.String(32), nullable=False, index=True),
        sa.Column("body", sa.JSON, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("agent_events")
    op.drop_table("option_days")
