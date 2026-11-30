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
    max_active_tickets: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    auto_close_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    auto_close_days: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    reopen_limit_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    reopen_days: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    sla_warning_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    heli_chat_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    heli_classify_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    heli_solution_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    recovery_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    recovery_expiry_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
