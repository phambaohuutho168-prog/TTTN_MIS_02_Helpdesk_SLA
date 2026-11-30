"""Add session version to users for token revocation.
Revision ID: 20261116_0013
Revises: 20260904_0012
"""
from typing import Sequence
from alembic import op
import sqlalchemy as sa
revision: str = "20261116_0013"
down_revision: str | None = "20260904_0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None
def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "session_version",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
def downgrade() -> None:
    op.drop_column("users", "session_version")
