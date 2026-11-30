from alembic import op
import sqlalchemy as sa
revision = "20261130_0018"
down_revision = "20261130_0017"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("operating_settings", sa.Column("sla_warning_minutes", sa.Integer(), nullable=False, server_default="30"))

def downgrade():
    op.drop_column("operating_settings", "sla_warning_minutes")
