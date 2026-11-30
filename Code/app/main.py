from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.recovery import router as recovery_router
from app.api.first_login import router as first_login_router
from app.api.router import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.database.redis import close_redis
from app.database.session import engine
from app.middleware.request_id import RequestIDMiddleware


BASE_DIR = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await close_redis()
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="REST API cho hệ thống quản lý yêu cầu hỗ trợ và SLA.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(RequestIDMiddleware)
register_exception_handlers(app)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "app" / "static"),
    name="static",
)
templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.include_router(api_router, prefix=settings.API_V1_PREFIX)
app.include_router(first_login_router)
app.include_router(recovery_router)


@app.get("/", include_in_schema=False)
async def home_page():
    return RedirectResponse(url="/portal", status_code=302)



@app.get("/dashboard", include_in_schema=False)
async def dashboard_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"app_name": settings.APP_NAME},
    )
@app.get("/portal", include_in_schema=False)
async def portal_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="portal.html",
        context={"app_name": settings.APP_NAME},
    )

@app.get("/admin", include_in_schema=False)
async def admin_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={"app_name": settings.APP_NAME},
    )
