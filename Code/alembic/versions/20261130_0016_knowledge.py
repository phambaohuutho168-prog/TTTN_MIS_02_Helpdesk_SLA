from alembic import op
import sqlalchemy as sa
from app.database.base import BIGINT_PK
revision = "20261130_0016"
down_revision = "20261130_0015"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("knowledge_articles", sa.Column("id", BIGINT_PK, primary_key=True, autoincrement=True), sa.Column("title", sa.String(200), nullable=False), sa.Column("content", sa.Text, nullable=False), sa.Column("category_id", BIGINT_PK, sa.ForeignKey("categories.category_id", ondelete="SET NULL")), sa.Column("author_id", BIGINT_PK, sa.ForeignKey("users.user_id"), nullable=False), sa.Column("status", sa.String(12), nullable=False), sa.Column("views", sa.Integer, nullable=False, server_default="0"), sa.CheckConstraint("status IN ('DRAFT','PUBLISHED','ARCHIVED')", name="ck_kb_status"))
    op.create_table("knowledge_votes", sa.Column("article_id", BIGINT_PK, sa.ForeignKey("knowledge_articles.id", ondelete="CASCADE"), primary_key=True), sa.Column("user_id", BIGINT_PK, sa.ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True))

def downgrade():
    op.drop_table("knowledge_votes")
    op.drop_table("knowledge_articles")
