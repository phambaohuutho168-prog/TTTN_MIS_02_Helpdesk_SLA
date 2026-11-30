"""Require a personal password after an administrator issues credentials."""
from alembic import op
import sqlalchemy as sa

revision = "20261130_0014"
down_revision = "20261116_0013"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("must_change_password", sa.Boolean(),
                                     nullable=False, server_default=sa.false()))


def downgrade():
    op.drop_column("users", "must_change_password")
