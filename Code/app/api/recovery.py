"""Email-based password recovery for the Helpdesk portal."""
import asyncio
import hashlib
import logging
import secrets
import smtplib
import ssl
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urlsplit

import jwt
from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, EmailStr, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import AppError
from app.core.security import verify_password
from app.core.security import hash_password
from app.database.redis import redis_client
from app.database.session import get_db
from app.models.user import User
from app.services.operating_settings_service import read_settings
from app.schemas.user import AdminPasswordResetRequest

router = APIRouter()
ROOT = Path(__file__).resolve().parents[2]
AUDIENCE = "helpdesk-password-recovery"
logger = logging.getLogger(__name__)


class MailSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    RESET_PUBLIC_URL: str = ""
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_FROM: str = ""
    SMTP_USER: str = ""
    SMTP_PASSWORD: SecretStr = SecretStr("")


mail = MailSettings()


class Forgot(BaseModel):
    email: EmailStr = Field(max_length=254)


class Reset(AdminPasswordResetRequest):
    token: str = Field(min_length=1, max_length=2048)


def issue(user, minutes=15):
    return jwt.encode({
        "aud": AUDIENCE, "sub": str(user.user_id), "version": user.session_version,
        "email": user.email, "jti": secrets.token_urlsafe(20),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=minutes),
    }, settings.SECRET_KEY.get_secret_value(), algorithm="HS256")


def deliver(address, token, minutes=15):
    message = EmailMessage()
    message["From"] = mail.SMTP_FROM
    message["To"] = address
    message["Subject"] = "Đặt lại mật khẩu Helpdesk"
    link = mail.RESET_PUBLIC_URL.rstrip("/") + "/account/recovery#token=" + token
    message.set_content(f"Mở liên kết sau trong vòng {minutes} phút để đặt mật khẩu mới:\n{link}\n"
                        "Nếu bạn không yêu cầu, bạn có thể bỏ qua email này.")
    try:
        with smtplib.SMTP(mail.SMTP_HOST, mail.SMTP_PORT, timeout=12) as smtp:
            smtp.starttls(context=ssl.create_default_context())
            if mail.SMTP_USER:
                smtp.login(mail.SMTP_USER, mail.SMTP_PASSWORD.get_secret_value())
            smtp.send_message(message)
    except (OSError, smtplib.SMTPException):
        logger.error("Password recovery email delivery failed")


async def allow(key, maximum, seconds):
    # Increment and expire in one operation across all workers.
    script = """
    local n = redis.call('INCR', KEYS[1])
    if n == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end
    return n
    """
    digest = hashlib.sha256(key.encode()).hexdigest()
    return await redis_client.eval(script, 1, "recovery:" + digest, seconds) <= maximum


@router.get("/account/recovery/features", include_in_schema=False)
async def recovery_features(db: AsyncSession = Depends(get_db)):
    from fastapi.responses import JSONResponse
    config = await read_settings(db)
    return JSONResponse({"enabled": config["recovery_enabled"]}, headers={"Cache-Control": "no-store"})


@router.get("/account/recovery", include_in_schema=False)
def recovery_page():
    return FileResponse(ROOT / "templates/recovery.html",
                        headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})


@router.post("/account/recovery/request", status_code=202)
async def request_link(body: Forgot, request: Request, tasks: BackgroundTasks,
                       db: AsyncSession = Depends(get_db)):
    config = await read_settings(db)
    if not config["recovery_enabled"]:
        raise AppError(403, "RECOVERY_DISABLED", "Chức năng khôi phục mật khẩu đã được quản trị viên tắt.")
    minutes = config["recovery_expiry_minutes"]
    origin = urlsplit(mail.RESET_PUBLIC_URL)
    if (origin.scheme != "https" or not origin.hostname or origin.path not in ("", "/")
            or origin.query or origin.fragment or not mail.SMTP_HOST or not mail.SMTP_FROM):
        raise AppError(503, "MAIL_UNAVAILABLE", "Hệ thống chưa cấu hình dịch vụ gửi email.")
    ip = request.client.host if request.client else "local"
    if not await allow("ip:" + ip, 20, 900):
        raise AppError(429, "TOO_MANY_REQUESTS", "Vui lòng thử lại sau 15 phút.")
    address = str(body.email).lower()
    if await allow("address:" + address, 1, 60):
        user = await db.scalar(select(User).where(func.lower(User.email) == address, User.is_active.is_(True)))
        if user:
            tasks.add_task(deliver, user.email, issue(user, minutes), minutes)
    return {"message": "Nếu email thuộc tài khoản đang hoạt động, bạn sẽ nhận được liên kết đặt lại mật khẩu."}


@router.post("/account/recovery/reset")
async def reset_password(body: Reset, db: AsyncSession = Depends(get_db)):
    if not (await read_settings(db))["recovery_enabled"]:
        raise AppError(403, "RECOVERY_DISABLED", "Chức năng khôi phục mật khẩu đã được quản trị viên tắt.")
    invalid = AppError(400, "RESET_INVALID", "Liên kết đã hết hạn hoặc không còn hiệu lực. Hãy yêu cầu liên kết mới.")
    try:
        claims = jwt.decode(body.token, settings.SECRET_KEY.get_secret_value(),
                            algorithms=["HS256"], audience=AUDIENCE,
                            options={"require": ["exp", "sub", "version", "email"]})
        uid = int(claims["sub"])
    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise invalid from None
    conditions = (User.user_id == uid, User.session_version == claims["version"],
                  User.email == claims["email"], User.is_active.is_(True))
    if await db.scalar(select(User.user_id).where(*conditions)) is None:
        raise invalid
    current = await db.get(User, uid)
    if current and current.must_change_password and await asyncio.to_thread(verify_password, body.new_password, current.password_hash):
        raise AppError(422, "PASSWORD_UNCHANGED", "Vui lòng chọn mật khẩu khác mật khẩu tạm.")
    digest = await asyncio.to_thread(hash_password, body.new_password)
    result = await db.execute(update(User).where(*conditions).values(
        must_change_password=False,
        password_hash=digest, session_version=User.session_version + 1))
    if result.rowcount != 1:
        await db.rollback()
        raise invalid
    await db.commit()
    return {"message": "Đã đặt lại mật khẩu. Bạn có thể đăng nhập bằng mật khẩu mới."}
