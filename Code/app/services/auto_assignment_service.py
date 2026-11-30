from datetime import datetime, timezone

from sqlalchemy import select, func
from app.core.config import settings
from app.models.user import User
from app.models.user_role import UserRole
from app.models.role import Role
from app.models.ticket import Ticket
from app.models.ticket_status import TicketStatus
from app.models.ticket_assignment import TicketAssignment
from app.repositories import ticket_repository
from app.services import notification_service


async def auto_assign_new_ticket(session, ticket, requester):
    from app.services.operating_settings_service import read_settings
    config = await read_settings(session)
    if not config["auto_assign"]:
        return None
    # Serialize automatic selections on PostgreSQL; SQLite already serializes writes.
    role_id = await session.scalar(select(Role.role_id).where(
        Role.role_code == "PROCESSOR", Role.is_active.is_(True)
    ).with_for_update())
    if role_id is None:
        return None
    if await ticket_repository.get_status_by_code(session, "ASSIGNED") is None:
        return None
    load = (select(TicketAssignment.assignee_id.label("uid"),
                   func.count(TicketAssignment.assignment_id).label("n"))
            .join(Ticket, Ticket.ticket_id == TicketAssignment.ticket_id)
            .join(TicketStatus, TicketStatus.status_code == Ticket.current_status_code)
            .where(TicketAssignment.is_current.is_(True), TicketStatus.is_terminal.is_(False))
            .group_by(TicketAssignment.assignee_id).subquery())
    assignee_id = await session.scalar(
        select(User.user_id).join(UserRole, UserRole.user_id == User.user_id)
        .outerjoin(load, load.c.uid == User.user_id)
        .where(UserRole.role_id == role_id, User.is_active.is_(True),
               User.must_change_password.is_(False), User.user_id != requester.user_id,
               func.coalesce(load.c.n, 0) < config["max_active_tickets"])
        .order_by(func.coalesce(load.c.n, 0), User.user_id).limit(1)
        .with_for_update(of=User)
    )
    if assignee_id is None:
        return None
    # Load relationships before calling existing notification service.
    ticket = await ticket_repository.get_ticket_by_id(session, ticket.ticket_id)
    if ticket.current_status_code != "NEW" or ticket.current_assignment is not None:
        return None
    now = datetime.now(timezone.utc)
    reason = "Phân công tự động (Least Load) khi tạo ticket"
    assignment = await ticket_repository.create_assignment_record(
        session, ticket_id=ticket.ticket_id, assignee_id=assignee_id,
        assigned_by=requester.user_id, assigned_at=now, reason=reason)
    ticket.current_status_code = "ASSIGNED"
    await ticket_repository.create_status_history_record(
        session, ticket_id=ticket.ticket_id, from_status_code="NEW",
        to_status_code="ASSIGNED", changed_by=requester.user_id, reason=reason)
    await ticket_repository.create_assignment_audit_record(
        session, actor_user_id=requester.user_id, ticket_id=ticket.ticket_id,
        assignment_id=assignment.assignment_id, action_code="TICKET_ASSIGNED",
        old_value={"assignment_id": None, "assignee_id": None, "status_code": "NEW"},
        new_value={"assignment_id": assignment.assignment_id, "assignee_id": assignee_id,
                   "status_code": "ASSIGNED", "automatic": True},
        reason=reason, ip_address=None)
    await notification_service.notify_assignment(session, ticket=ticket,
        assignee_id=assignee_id, is_reassignment=False, created_at=now)
    await notification_service.notify_status_change(session, ticket=ticket,
        actor_id=None, from_status_code="NEW", to_status_code="ASSIGNED", created_at=now)
    return assignee_id
