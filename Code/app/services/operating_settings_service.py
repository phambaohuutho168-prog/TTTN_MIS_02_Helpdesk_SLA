from sqlalchemy import select
from app.core.config import settings
from app.models.operating_settings import OperatingSettings

DEFAULTS = dict(auto_assign=True, assignment_notice=True, sla_notice=True, rating_enabled=True)

async def read_settings(session):
    row = await session.scalar(select(OperatingSettings).where(OperatingSettings.id == 1))
    if row is None:
        return dict(DEFAULTS, auto_assign=settings.AUTO_ASSIGN_TICKETS)
    return {key: getattr(row, key) for key in DEFAULTS}
