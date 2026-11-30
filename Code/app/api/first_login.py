import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from pydantic import Field
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import AppError
from app.core.security import hash_password, verify_password
from app.database.session import get_db
from app.models.user import User
from app.repositories import audit_repository
from app.schemas.user import AdminPasswordResetRequest

router = APIRouter()
audience = "helpdesk-first-password"
page = Path(__file__).resolve().parents[2] / "templates/first_login.html"


class FirstPassword(AdminPasswordResetRequest):
    challenge: str = Field(min_length=1, max_length=2048)


def require_first_password(user):
    proof = jwt.encode({
        "sub": str(user.user_id), "aud": audience, "version": user.session_version,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=10),
    }, settings.SECRET_KEY.get_secret_value(), algorithm="HS256")
    return AppError(403, "FIRST_PASSWORD_REQUIRED", "Hãy đổi mật khẩu tạm để tiếp tục.",
                    headers={"X-First-Login": proof, "Cache-Control": "no-store"})


@router.get("/account/first-login", include_in_schema=False)
def first_login_page():
    return FileResponse(page, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})


@router.post("/account/first-login")
async def change_password(body: FirstPassword, session: AsyncSession = Depends(get_db)):
    invalid = AppError(401, "FIRST_LOGIN_EXPIRED", "Phiên đổi mật khẩu đã hết hiệu lực. Vui lòng đăng nhập lại.")
    try:
        claims = jwt.decode(body.challenge, settings.SECRET_KEY.get_secret_value(),
                            algorithms=["HS256"], audience=audience,
                            options={"require": ["exp", "sub", "version"]})
        uid = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise invalid from None
    user = await session.get(User, uid)
    if (not user or not user.is_active or not user.must_change_password
            or user.session_version != claims["version"]):
        raise invalid
    if await asyncio.to_thread(verify_password, body.new_password, user.password_hash):
        raise AppError(422, "PASSWORD_UNCHANGED", "Vui lòng chọn mật khẩu khác mật khẩu tạm.")
    digest = await asyncio.to_thread(hash_password, body.new_password)
    result = await session.execute(update(User).where(
        User.user_id == uid, User.session_version == claims["version"],
        User.password_hash == user.password_hash, User.is_active.is_(True),
        User.must_change_password.is_(True),
    ).values(password_hash=digest, must_change_password=False, session_version=User.session_version + 1))
    if result.rowcount != 1:
        await session.rollback()
        raise invalid
    await audit_repository.append_audit(session, actor_user_id=uid, action_code="FIRST_PASSWORD_CHANGED",
                                       entity_type="USER", entity_id=uid)
    await session.commit()
    return {"message": "Đã đổi mật khẩu. Hãy đăng nhập lại bằng mật khẩu mới."}
