from alembic import op
import sqlalchemy as sa
revision = "20261130_0015"
down_revision = "20261130_0014"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("operating_settings", sa.Column("id", sa.Integer(), primary_key=True),
        *[sa.Column(k, sa.Boolean(), nullable=False) for k in ("auto_assign", "assignment_notice", "sla_notice", "rating_enabled")])

def downgrade():
    op.drop_table("operating_settings")
