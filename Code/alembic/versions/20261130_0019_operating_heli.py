from alembic import op
import sqlalchemy as sa
revision = "20261130_0019"
down_revision = "20261130_0018"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("operating_settings", sa.Column("heli_chat_enabled", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("operating_settings", sa.Column("heli_classify_enabled", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("operating_settings", sa.Column("heli_solution_enabled", sa.Boolean(), nullable=False, server_default=sa.true()))

def downgrade():
    op.drop_column("operating_settings", "heli_solution_enabled")
    op.drop_column("operating_settings", "heli_classify_enabled")
    op.drop_column("operating_settings", "heli_chat_enabled")
