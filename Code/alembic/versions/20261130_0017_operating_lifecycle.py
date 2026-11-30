from alembic import op
import sqlalchemy as sa
revision = "20261130_0017"
down_revision = "20261130_0016"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("operating_settings", sa.Column("max_active_tickets", sa.Integer(), nullable=False, server_default='10'))
    op.add_column("operating_settings", sa.Column("auto_close_enabled", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("operating_settings", sa.Column("auto_close_days", sa.Integer(), nullable=False, server_default='3'))
    op.add_column("operating_settings", sa.Column("reopen_limit_enabled", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("operating_settings", sa.Column("reopen_days", sa.Integer(), nullable=False, server_default='3'))

def downgrade():
    op.drop_column("operating_settings", "reopen_days")
    op.drop_column("operating_settings", "reopen_limit_enabled")
    op.drop_column("operating_settings", "auto_close_days")
    op.drop_column("operating_settings", "auto_close_enabled")
    op.drop_column("operating_settings", "max_active_tickets")
