from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.authorization import AdminContext, AnyBusinessRoleContext
from app.core.response import success_response
from app.database.session import get_db
from app.schemas.catalog import (
    CategoryCreateRequest,
    CategoryResponse,
    CategoryUpdateRequest,
    PriorityCreateRequest,
    PriorityResponse,
    PriorityUpdateRequest,
    TicketStatusResponse,
)
from app.schemas.common import SuccessResponse
from app.services import catalog_service


router = APIRouter(tags=["Catalogs"])
admin_router = APIRouter(prefix="/admin", tags=["Admin - Catalogs"])


@router.get(
    "/categories",
    response_model=SuccessResponse[list[CategoryResponse]],
    summary="CAT-01 - Danh mục Ticket",
)
async def list_categories(
    request: Request,
    _context: AnyBusinessRoleContext,
    session: Annotated[AsyncSession, Depends(get_db)],
    q: Annotated[str | None, Query(max_length=100)] = None,
    is_active: bool | None = True,
):
    data = await catalog_service.list_categories(
        session,
        q=q,
        is_active=is_active,
    )
    return success_response(
        request,
        data=data,
        message="Lấy danh mục Ticket thành công.",
    )


@router.get(
    "/priorities",
    response_model=SuccessResponse[list[PriorityResponse]],
    summary="CAT-02 - Danh mục mức ưu tiên",
)
async def list_priorities(
    request: Request,
    _context: AnyBusinessRoleContext,
    session: Annotated[AsyncSession, Depends(get_db)],
    q: Annotated[str | None, Query(max_length=100)] = None,
    is_active: bool | None = True,
):
    data = await catalog_service.list_priorities(
        session,
        q=q,
        is_active=is_active,
    )
    return success_response(
        request,
        data=data,
        message="Lấy danh mục mức ưu tiên thành công.",
    )


@router.get(
    "/ticket-statuses",
    response_model=SuccessResponse[list[TicketStatusResponse]],
    summary="CAT-03 - Danh mục trạng thái Ticket",
)
async def list_ticket_statuses(
    request: Request,
    _context: AnyBusinessRoleContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await catalog_service.list_ticket_statuses(session)
    return success_response(
        request,
        data=data,
        message="Lấy danh mục trạng thái Ticket thành công.",
    )


@admin_router.post(
    "/categories",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[CategoryResponse],
    summary="CAT-04 - Tạo danh mục Ticket",
)
async def create_category(
    request: Request,
    payload: CategoryCreateRequest,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await catalog_service.create_category(session, payload)
    return success_response(
        request,
        data=data,
        code="CATEGORY_CREATED",
        message="Tạo danh mục Ticket thành công.",
    )


@admin_router.patch(
    "/categories/{category_id}",
    response_model=SuccessResponse[CategoryResponse],
    summary="CAT-05 - Cập nhật danh mục Ticket",
)
async def update_category(
    request: Request,
    category_id: int,
    payload: CategoryUpdateRequest,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await catalog_service.update_category(
        session,
        category_id=category_id,
        payload=payload,
    )
    return success_response(
        request,
        data=data,
        message="Cập nhật danh mục Ticket thành công.",
    )


@admin_router.post(
    "/priorities",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[PriorityResponse],
    summary="CAT-06 - Tạo mức ưu tiên",
)
async def create_priority(
    request: Request,
    payload: PriorityCreateRequest,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await catalog_service.create_priority(session, payload)
    return success_response(
        request,
        data=data,
        code="PRIORITY_CREATED",
        message="Tạo mức ưu tiên thành công.",
    )


@admin_router.patch(
    "/priorities/{priority_id}",
    response_model=SuccessResponse[PriorityResponse],
    summary="CAT-07 - Cập nhật mức ưu tiên",
)
async def update_priority(
    request: Request,
    priority_id: int,
    payload: PriorityUpdateRequest,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await catalog_service.update_priority(
        session,
        priority_id=priority_id,
        payload=payload,
    )
    return success_response(
        request,
        data=data,
        message="Cập nhật mức ưu tiên thành công.",
    )

from pydantic import BaseModel, StrictBool
from sqlalchemy import select as settings_select
from sqlalchemy.exc import IntegrityError as SettingsIntegrityError
from app.models.operating_settings import OperatingSettings
from app.services.operating_settings_service import read_settings
from app.repositories import audit_repository as settings_audit
from app.core.errors import AppError as SettingsError

class OperatingSettingsPayload(BaseModel):
    auto_assign: StrictBool
    assignment_notice: StrictBool
    sla_notice: StrictBool
    rating_enabled: StrictBool

@admin_router.get("/operating-settings")
async def get_operating_settings(request: Request, context: AdminContext, session: Annotated[AsyncSession, Depends(get_db)]):
    return success_response(request, data=await read_settings(session), message="Lấy cấu hình thành công.")

@admin_router.put("/operating-settings")
async def save_operating_settings(request: Request, payload: OperatingSettingsPayload, context: AdminContext, session: Annotated[AsyncSession, Depends(get_db)]):
    row = await session.scalar(settings_select(OperatingSettings).where(OperatingSettings.id == 1).with_for_update())
    old = await read_settings(session)
    new = payload.model_dump()
    if row is None:
        session.add(OperatingSettings(id=1, **new))
    else:
        for key, value in new.items():
            setattr(row, key, value)
    try:
        await session.flush()
        await settings_audit.append_audit(session, actor_user_id=context.user.user_id,
            action_code="SYSTEM_SETTINGS_CHANGED", entity_type="SYSTEM_SETTINGS", entity_id=1,
            old_value=old, new_value=new, ip_address=request.client.host if request.client else None)
        await session.commit()
    except SettingsIntegrityError:
        await session.rollback()
        raise SettingsError(409, "SETTINGS_CONFLICT", "Cấu hình vừa thay đổi. Vui lòng tải lại.")
    return success_response(request, data=new, message="Lưu cấu hình thành công.")


# SLA_ADMIN_V1
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from sqlalchemy import select
from app.models.priority import Priority
from app.models.sla_policy import SLAPolicy
from app.core.errors import AppError
from app.repositories import audit_repository

class SLAPolicyAdminPayload(BaseModel):
    expected_version: int = Field(ge=0)
    response_target_minutes: int = Field(gt=0, le=525600)
    resolution_target_minutes: int = Field(gt=0, le=525600)
    warning_percent: int = Field(ge=1, le=99)
    escalation_percent: int = Field(ge=100, le=1000)

def sla_admin_dict(p):
    return dict(sla_policy_id=p.sla_policy_id, version_no=p.version_no,
        response_target_minutes=p.response_target_minutes,
        resolution_target_minutes=p.resolution_target_minutes,
        warning_percent=p.warning_percent, escalation_percent=p.escalation_percent,
        effective_from=p.effective_from.isoformat(),
        effective_to=p.effective_to.isoformat() if p.effective_to else None,
        is_active=p.is_active)

@admin_router.get('/sla-policies')
async def list_sla_admin(request: Request, context: AdminContext, session: Annotated[AsyncSession, Depends(get_db)]):
    from app.repositories.ticket_repository import get_effective_sla_policy
    priorities=(await session.scalars(select(Priority).order_by(Priority.priority_level))).all()
    now=datetime.now(timezone.utc)
    data=[]
    for priority in priorities:
        policies=(await session.scalars(select(SLAPolicy).where(SLAPolicy.priority_id==priority.priority_id).order_by(SLAPolicy.version_no.desc()))).all()
        current=await get_effective_sla_policy(session, priority_id=priority.priority_id, effective_at=now)
        data.append(dict(priority_id=priority.priority_id, priority_code=priority.priority_code,
            priority_name=priority.priority_name, is_active=priority.is_active,
            latest_version=policies[0].version_no if policies else 0,
            current=sla_admin_dict(current) if current else None,
            history=[sla_admin_dict(p) for p in policies]))
    return success_response(request,data=data,message='Lấy chính sách SLA thành công.')

@admin_router.post('/sla-policies/{priority_id}/versions')
async def create_sla_admin_version(request: Request, priority_id: int, payload: SLAPolicyAdminPayload, context: AdminContext, session: Annotated[AsyncSession, Depends(get_db)]):
    priority=await session.scalar(select(Priority).where(Priority.priority_id==priority_id).with_for_update())
    if priority is None or not priority.is_active:
        raise AppError(400,'INVALID_PRIORITY','Mức ưu tiên không hoạt động hoặc không tồn tại.')
    policies=(await session.scalars(select(SLAPolicy).where(SLAPolicy.priority_id==priority_id).order_by(SLAPolicy.version_no.desc()).with_for_update())).all()
    latest=policies[0].version_no if policies else 0
    if latest!=payload.expected_version:
        raise AppError(409,'SLA_VERSION_CONFLICT','Chính sách vừa thay đổi. Vui lòng tải lại.')
    if payload.resolution_target_minutes < payload.response_target_minutes:
        raise AppError(400,'INVALID_SLA_TARGET','Thời hạn giải quyết phải lớn hơn hoặc bằng thời hạn phản hồi.')
    now=datetime.now(timezone.utc)
    def utc(d): return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    if any(p.is_active and utc(p.effective_from)>=now for p in policies):
        raise AppError(409,'SLA_FUTURE_POLICY','Có chính sách tương lai hoặc trùng thời điểm. Không thể tạo phiên bản.')
    old=[]
    for p in policies:
        if p.is_active and (p.effective_to is None or utc(p.effective_to)>now):
            old.append(sla_admin_dict(p))
            p.effective_to=now
    new=SLAPolicy(priority_id=priority_id,version_no=latest+1,effective_from=now,is_active=True,**payload.model_dump(exclude={'expected_version'}))
    session.add(new)
    await session.flush()
    data=sla_admin_dict(new)
    await audit_repository.append_audit(session,actor_user_id=context.user.user_id,action_code='SLA_POLICY_VERSION_CREATED',entity_type='SLA_POLICY',entity_id=new.sla_policy_id,old_value={'policies':old},new_value=data,ip_address=request.client.host if request.client else None)
    await session.commit()
    return success_response(request,data=data,message='Đã tạo phiên bản SLA mới.')
