from alembic import op
import sqlalchemy as sa
revision = "20261130_0020"
down_revision = "20261130_0019"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("operating_settings", sa.Column("recovery_enabled", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("operating_settings", sa.Column("recovery_expiry_minutes", sa.Integer(), nullable=False, server_default="15"))

def downgrade():
    op.drop_column("operating_settings", "recovery_expiry_minutes")
    op.drop_column("operating_settings", "recovery_enabled")
