"""Company websites and icons."""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"


def upgrade() -> None:
    op.create_table(
        "company_logos",
        sa.Column("symbol", sa.String(32), primary_key=True),
        sa.Column("website", sa.String(255), nullable=True),
        sa.Column("image", sa.LargeBinary, nullable=True),
        sa.Column("content_type", sa.String(64), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("company_logos")
