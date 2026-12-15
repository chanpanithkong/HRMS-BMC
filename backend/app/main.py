import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.v1 import auth, dashboard, ess, hr, payroll, public, reports, settings as settings_api
from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.exceptions import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/v1/docs",
    openapi_url="/api/v1/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_and_correlation_middleware(request: Request, call_next):
    corr_id = request.headers.get("x-correlation-id") or uuid.uuid4().hex[:12]
    request.state.correlation_id = corr_id
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = corr_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    corr_id = getattr(request.state, "correlation_id", uuid.uuid4().hex[:12])
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
                "correlation_id": corr_id,
            }
        },
    )


@app.get("/health/live")
async def health_live():
    return {"status": "UP", "service": "hpms-backend"}


@app.get("/health/ready")
async def health_ready():
    async with AsyncSessionLocal() as db:
        await db.execute(text("SELECT 1"))
    return {"status": "READY", "database": "UP"}


prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=prefix)
app.include_router(public.router, prefix=prefix)
app.include_router(dashboard.router, prefix=prefix)
app.include_router(ess.router, prefix=prefix)
app.include_router(hr.router, prefix=prefix)
app.include_router(payroll.router, prefix=prefix)
app.include_router(reports.router, prefix=prefix)
app.include_router(settings_api.router, prefix=prefix)
