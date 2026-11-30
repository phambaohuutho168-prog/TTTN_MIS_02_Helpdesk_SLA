from sqlalchemy import Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base

class OperatingSettings(Base):
    __tablename__ = "operating_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    auto_assign: Mapped[bool] = mapped_column(Boolean, nullable=False)
    assignment_notice: Mapped[bool] = mapped_column(Boolean, nullable=False)
    sla_notice: Mapped[bool] = mapped_column(Boolean, nullable=False)
    rating_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False)
