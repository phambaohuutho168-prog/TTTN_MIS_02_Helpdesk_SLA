from sqlalchemy import String, Text, ForeignKey, Integer, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base, BIGINT_PK

class KnowledgeArticle(Base):
    __tablename__ = "knowledge_articles"
    __table_args__ = (CheckConstraint("status IN ('DRAFT','PUBLISHED','ARCHIVED')", name="ck_kb_status"),)
    id: Mapped[int] = mapped_column(BIGINT_PK, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    category_id: Mapped[int | None] = mapped_column(BIGINT_PK, ForeignKey("categories.category_id", ondelete="SET NULL"))
    author_id: Mapped[int] = mapped_column(BIGINT_PK, ForeignKey("users.user_id"))
    status: Mapped[str] = mapped_column(String(12), default="DRAFT")
    views: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

class KnowledgeVote(Base):
    __tablename__ = "knowledge_votes"
    article_id: Mapped[int] = mapped_column(BIGINT_PK, ForeignKey("knowledge_articles.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[int] = mapped_column(BIGINT_PK, ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True)
