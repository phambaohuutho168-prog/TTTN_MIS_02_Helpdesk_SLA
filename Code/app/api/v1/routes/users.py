from typing import Annotated

from fastapi import UploadFile, File
from fastapi.responses import StreamingResponse
from anyio import to_thread
from app.core.errors import AppError
from app.repositories import user_repository, role_repository
from app.services import user_import_service


from fastapi import APIRouter, Depends, Query, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.authorization import AdminContext, AnyBusinessRoleContext
from app.core.rbac import RoleCode
from app.core.response import success_response
from app.database.session import get_db
from app.schemas.common import PageData, SuccessResponse
from app.schemas.user import (
    AdminPasswordResetRequest,
    AdminUserCreateRequest,
    AdminUserUpdateRequest,
    ProfileUpdateRequest,
    UserDetail,
)
from app.services import role_service, user_service


router = APIRouter(prefix="/users", tags=["Users"])
admin_router = APIRouter(prefix="/admin/users", tags=["Admin - Users"])


@router.patch(
    "/me",
    response_model=SuccessResponse[UserDetail],
    summary="AUTH-05 - Cập nhật hồ sơ cá nhân",
)
async def update_me(
    request: Request,
    payload: ProfileUpdateRequest,
    context: AnyBusinessRoleContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    user_detail = await user_service.update_own_profile(
        session,
        context.user,
        payload,
    )
    return success_response(
        request,
        data=user_detail,
        message="Cập nhật hồ sơ thành công.",
    )


@admin_router.get(
    "",
    response_model=SuccessResponse[PageData[UserDetail]],
    summary="ADM-01 - Tra cứu tài khoản",
)
async def list_users(
    request: Request,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
    q: Annotated[str | None, Query(max_length=100)] = None,
    department_id: Annotated[int | None, Query(gt=0)] = None,
    role_code: RoleCode | None = None,
    is_active: bool | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    data = await user_service.list_admin_users(
        session,
        q=q,
        department_id=department_id,
        role_code=role_code,
        is_active=is_active,
        page=page,
        page_size=page_size,
    )
    return success_response(
        request,
        data=data,
        message="Lấy danh sách tài khoản thành công.",
    )


@admin_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[UserDetail],
    summary="ADM-00 - Tạo tài khoản",
)
async def create_user(
    request: Request,
    payload: AdminUserCreateRequest,
    context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await user_service.create_admin_user(
        session,
        actor=context.user,
        payload=payload,
    )
    return success_response(
        request,
        data=data,
        message="Tạo tài khoản thành công.",
    )


# ACCOUNT_EXPORT_V1
@admin_router.get("/export", summary="Xuất danh sách tài khoản Excel")
async def export_users(
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
    q: Annotated[str | None, Query(max_length=100)] = None,
    department_id: Annotated[int | None, Query(gt=0)] = None,
    role_code: RoleCode | None = None,
    is_active: bool | None = None,
):
    from io import BytesIO
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from fastapi import HTTPException

    records = []
    page = 1
    while True:
        data = await user_service.list_admin_users(
            session, q=q, department_id=department_id, role_code=role_code,
            is_active=is_active, page=page, page_size=100,
        )
        if data.total > 10000 or len(records) + len(data.items) > 10000:
            raise HTTPException(400, "Vui lòng thu hẹp bộ lọc (tối đa 10.000 tài khoản).")
        records.extend(data.items)
        if page >= data.total_pages or not data.items:
            break
        page += 1

    def make_file():
        wb = Workbook()
        ws = wb.active
        ws.title = "Tai khoan"
        ws.append(["ID", "Họ tên", "Email", "Điện thoại", "Phòng ban", "Vai trò", "Trạng thái", "Ngày tạo"])
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="2454D5")
        for u in records:
            values = [u.user_id, u.full_name, str(u.email), u.phone or "",
                      u.department.department_name if u.department else "",
                      ", ".join(r.role_name for r in u.roles),
                      "Hoạt động" if u.is_active else "Đã khóa", u.created_at.isoformat()]
            ws.append(values)
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
        for col, width in zip("ABCDEFGH", [12,32,38,20,30,35,18,32]):
            ws.column_dimensions[col].width = width
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        out = BytesIO()
        wb.save(out)
        wb.close()
        out.seek(0)
        return out

    output = await to_thread.run_sync(make_file)
    return StreamingResponse(output, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=Danh_sach_tai_khoan.xlsx", "Cache-Control": "no-store"})


@admin_router.get("/import/template", summary="Tải mẫu Excel tài khoản")
async def download_user_template(_context: AdminContext):
    output = await to_thread.run_sync(user_import_service.create_excel_template)
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=Mau_nhap_tai_khoan.xlsx"},
    )


@admin_router.post("/import", summary="Kiểm tra hoặc nhập tài khoản Excel")
async def import_users(
    request: Request,
    context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
    preview: bool = Query(True),
):
    try:
        if not (file.filename or "").lower().endswith(".xlsx"):
            raise AppError(400, "INVALID_FILE", "Chỉ hỗ trợ file .xlsx.")
        content = await file.read(user_import_service.MAX_FILE_SIZE + 1)
        try:
            rows = await to_thread.run_sync(user_import_service.parse_excel, content)
        except Exception:
            raise AppError(400, "INVALID_EXCEL", "File Excel không hợp lệ, sai cấu trúc hoặc vượt giới hạn.") from None
    finally:
        await file.close()

    results = []
    for row in rows:
        payload = row.pop("payload")
        if row["valid"]:
            if await user_repository.get_user_by_email(session, str(payload.email)):
                row.update(valid=False, error="Email đã được sử dụng.")
        if row["valid"] and payload.department_id is not None:
            if await user_repository.get_department_by_id(session, payload.department_id) is None:
                row.update(valid=False, error="Không tìm thấy phòng ban.")
        if row["valid"]:
            roles = await role_repository.get_roles_by_ids(session, payload.role_ids)
            if len(roles) != len(payload.role_ids) or any(not role.is_active for role in roles):
                row.update(valid=False, error="Vai trò không tồn tại hoặc đã bị khóa.")
        if row["valid"] and not preview:
            try:
                await user_service.create_admin_user(
                    session, actor=context.user, payload=payload,
                    ip_address=request.client.host if request.client else None,
                )
            except AppError as exc:
                if exc.status_code >= 500:
                    raise
                row.update(valid=False, error=exc.message)
        results.append(row)
    success = sum(row["valid"] for row in results)
    return success_response(request, data={
        "preview": preview, "total": len(results), "success": success,
        "failed": len(results) - success, "results": results,
    }, message="Kiểm tra danh sách hoàn tất." if preview else "Nhập tài khoản hoàn tất.")


@admin_router.get(
    "/{user_id}",
    response_model=SuccessResponse[UserDetail],
    summary="ADM-02 - Xem chi tiết tài khoản",
)
async def get_user(
    request: Request,
    user_id: int,
    _context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await user_service.get_admin_user(session, user_id)
    return success_response(
        request,
        data=data,
        message="Lấy thông tin tài khoản thành công.",
    )


@admin_router.patch(
    "/{user_id}",
    response_model=SuccessResponse[UserDetail],
    summary="ADM-03 - Cập nhật tài khoản",
)
async def update_user(
    request: Request,
    user_id: int,
    payload: AdminUserUpdateRequest,
    context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await user_service.update_admin_user(
        session,
        user_id=user_id,
        actor=context.user,
        payload=payload,
        ip_address=request.client.host if request.client else None,
    )
    return success_response(
        request,
        data=data,
        message="Cập nhật tài khoản thành công.",
    )


@admin_router.put(
    "/{user_id}/roles/{role_id}",
    response_model=SuccessResponse[UserDetail],
    summary="ADM-04 - Gán vai trò",
)
async def assign_user_role(
    request: Request,
    user_id: int,
    role_id: int,
    context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    data = await role_service.assign_role(
        session,
        actor=context.user,
        user_id=user_id,
        role_id=role_id,
    )
    return success_response(
        request,
        data=data,
        message="Gán vai trò thành công.",
    )


@admin_router.delete(
    "/{user_id}/roles/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="ADM-05 - Thu hồi vai trò",
)
async def revoke_user_role(
    request: Request,
    user_id: int,
    role_id: int,
    context: AdminContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    await role_service.remove_role(
        session,
        actor=context.user,
        user_id=user_id,
        role_id=role_id,
        ip_address=request.client.host if request.client else None,
    )


@admin_router.post(
    "/{user_id}/reset-password",
    summary="Admin đặt lại mật khẩu người dùng",
)
async def reset_user_password(
    request: Request,
    user_id: int,
    payload: AdminPasswordResetRequest,
    context: AdminContext,
    session: AsyncSession = Depends(get_db),
):
    await user_service.reset_admin_user_password(
        session,
        user_id=user_id,
        actor=context.user,
        payload=payload,
        ip_address=request.client.host if request.client else None,
    )

    return success_response(
        request,
        data=None,
        message="Đặt lại mật khẩu thành công. Tài khoản cần đăng nhập lại.",
    )

async def reset_user_password(
    request: Request,
    user_id: int,
    payload: AdminPasswordResetRequest,
    context: AdminContext,
    session: AsyncSession = Depends(get_db),
):
    await user_service.reset_admin_user_password(
        session,
        user_id=user_id,
        actor=context.user,
        payload=payload,
        ip_address=request.client.host if request.client else None,
    )

    return success_response(
        request,
        data=None,
        message="Đặt lại mật khẩu thành công. Tài khoản cần đăng nhập lại.",
    )


# SELF_PASSWORD_CHANGE_V1
from pydantic import BaseModel, Field
from sqlalchemy import update
from anyio import to_thread
from app.core.security import hash_password, verify_password
from app.core.errors import AppError
from app.models.user import User
from app.repositories import audit_repository

class OwnPasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)

@router.post("/me/password", summary="Đổi mật khẩu cá nhân")
async def change_own_password(
    request: Request,
    payload: OwnPasswordChange,
    context: AnyBusinessRoleContext,
    session: Annotated[AsyncSession, Depends(get_db)],
):
    user = context.user
    uid, version, digest = user.user_id, user.session_version, user.password_hash
    if not await to_thread.run_sync(verify_password, payload.current_password, digest):
        raise AppError(400, "INVALID_PASSWORD", "Mật khẩu hiện tại không đúng.")
    if not payload.new_password.strip() or payload.new_password != payload.confirm_password:
        raise AppError(400, "INVALID_NEW_PASSWORD", "Mật khẩu mới không hợp lệ hoặc xác nhận không khớp.")
    if await to_thread.run_sync(verify_password, payload.new_password, digest):
        raise AppError(400, "PASSWORD_UNCHANGED", "Mật khẩu mới phải khác mật khẩu hiện tại.")
    new_digest = await to_thread.run_sync(hash_password, payload.new_password)
    result = await session.execute(update(User).where(
        User.user_id == uid, User.session_version == version,
        User.password_hash == digest, User.is_active.is_(True),
    ).values(password_hash=new_digest, must_change_password=False,
             session_version=User.session_version + 1))
    if result.rowcount != 1:
        await session.rollback()
        raise AppError(409, "PASSWORD_CONFLICT", "Tài khoản đã thay đổi. Vui lòng đăng nhập lại.")
    await audit_repository.append_audit(session, actor_user_id=uid,
        action_code="USER_PASSWORD_CHANGED", entity_type="USER", entity_id=uid,
        old_value={"session_version": version}, new_value={"session_version": version+1},
        reason="SELF_PASSWORD_CHANGE", ip_address=request.client.host if request.client else None)
    await session.commit()
    return success_response(request, data={"changed": True}, message="Đổi mật khẩu thành công.")
