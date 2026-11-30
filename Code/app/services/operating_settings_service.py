from sqlalchemy import select
from app.core.config import settings
from app.models.operating_settings import OperatingSettings

DEFAULTS = dict(auto_assign=True, assignment_notice=True, sla_notice=True, rating_enabled=True, max_active_tickets=10, auto_close_enabled=True, auto_close_days=3, reopen_limit_enabled=True, reopen_days=3, sla_warning_minutes=30, heli_chat_enabled=True, heli_classify_enabled=True, heli_solution_enabled=True, recovery_enabled=True, recovery_expiry_minutes=15)

async def read_settings(session):
    row = await session.scalar(select(OperatingSettings).where(OperatingSettings.id == 1))
    if row is None:
        return dict(DEFAULTS, auto_assign=settings.AUTO_ASSIGN_TICKETS)
    return {key: getattr(row, key) for key in DEFAULTS}
