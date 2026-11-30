from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.authorization import AdminContext
from app.core.response import success_response
from app.database.session import get_db
from app.schemas.common import SuccessResponse
from app.schemas.user import DepartmentResponse, RoleResponse
from app.services import role_service


router = APIRouter(prefix="/admin", tags=["Admin - Roles"])


@router.get(
    "/roles",
    response_model=SuccessResponse[list[RoleResponse]],
    summary="ADM-06 - Danh mục vai trò",
)
async def list_roles(
    request: Request,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await role_service.list_admin_roles(session)
    return success_response(
        request,
        data=data,
        message="Lấy danh mục vai trò thành công.",
    )


@router.get(
    "/departments",
    response_model=SuccessResponse[list[DepartmentResponse]],
    summary="ADM-07 - Danh mục phòng ban",
)
async def list_departments(
    request: Request,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
    q: Annotated[str | None, Query(max_length=100)] = None,
    is_active: bool | None = None,
):
    data = await role_service.list_admin_departments(
        session,
        q=q,
        is_active=is_active,
    )
    return success_response(
        request,
        data=data,
        message="Lấy danh mục phòng ban thành công.",
    )


# DEPARTMENT_MANAGEMENT_V1
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from app.models.department import Department
from app.models.user import User
from app.repositories.audit_repository import append_audit
from app.core.errors import AppError

class DepartmentWrite(BaseModel):
    department_name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    is_active: bool = True

@router.get('/departments/management')
async def department_management(request: Request, context: AdminContext, session: Annotated[AsyncSession, Depends(get_db)]):
    # DEPARTMENT_MANAGEMENT_V2
    counts = select(User.department_id.label('dept_id'), func.count(User.user_id).label('total')).group_by(User.department_id).subquery()
    stmt = select(Department.department_id, Department.department_name, Department.description, Department.is_active, func.coalesce(counts.c.total, 0).label('user_count')).outerjoin(counts, counts.c.dept_id == Department.department_id).order_by(Department.department_name)
    rows = (await session.execute(stmt)).mappings().all()
    return success_response(request, data=[dict(row) for row in rows], message="Lấy danh sách phòng ban thành công.")


async def save_department(request, context, session, payload, department_id=None):
    name = payload.department_name.strip()
    if not name:
        raise AppError(400, 'INVALID_NAME', 'Tên phòng ban không được để trống.')
    d = await session.get(Department, department_id) if department_id is not None else None
    if department_id is not None and d is None:
        raise AppError(404, 'DEPARTMENT_NOT_FOUND', 'Không tìm thấy phòng ban.')
    stmt = select(Department.department_id).where(func.lower(Department.department_name) == name.lower())
    if d is not None:
        stmt = stmt.where(Department.department_id != department_id)
    if (await session.execute(stmt)).first():
        raise AppError(409, 'DEPARTMENT_CONFLICT', 'Tên phòng ban đã tồn tại.')
    old = DepartmentResponse.model_validate(d).model_dump() if d else None
    if d is None:
        d = Department()
        session.add(d)
    d.department_name = name
    d.description = (payload.description or '').strip() or None
    d.is_active = payload.is_active
    try:
        await session.flush()
        data = DepartmentResponse.model_validate(d).model_dump()
        await append_audit(session, action_code='DEPARTMENT_UPDATED' if old else 'DEPARTMENT_CREATED', entity_type='DEPARTMENT', entity_id=d.department_id, actor_user_id=context.user.user_id, old_value=old, new_value=data)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise AppError(409, 'DEPARTMENT_CONFLICT', 'Không thể lưu phòng ban do xung đột dữ liệu.') from None
    return success_response(request, data=data, message='Đã lưu phòng ban.')

@router.post('/departments')
async def create_department(request: Request, payload: DepartmentWrite, context: AdminContext, session: Annotated[AsyncSession, Depends(get_db)]):
    return await save_department(request, context, session, payload)

@router.patch('/departments/{department_id}')
async def update_department(department_id: int, request: Request, payload: DepartmentWrite, context: AdminContext, session: Annotated[AsyncSession, Depends(get_db)]):
    return await save_department(request, context, session, payload, department_id)
