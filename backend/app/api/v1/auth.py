from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_principal
from app.core.exceptions import bad_request, forbidden, unauthorized
from app.core.rbac import STAFF_ROLES
from app.core.security import (
    build_totp_uri,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_totp_secret,
    hash_password,
    verify_password,
    verify_totp_code,
)
from app.models.iam import Branch, Company, ExchangeRate, Role, RolePermission, User, UserSession
from app.services.audit_service import record_audit

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    identifier: str = Field(..., min_length=2)
    password: str = Field(..., min_length=4)
    totp_code: str | None = None
    portal: str | None = None  # "admin" | "web"


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)


class TotpVerifyRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=8)


async def _build_user_payload(db: AsyncSession, user: User) -> dict[str, Any]:
    role = (await db.execute(select(Role).where(Role.id == user.role_id))).scalar_one()
    perms_rows = (await db.execute(select(RolePermission).where(RolePermission.role_id == role.id))).scalars().all()
    permissions = {p.module_code: list(p.actions or []) for p in perms_rows}
    company = (await db.execute(select(Company).where(Company.id == user.company_id))).scalar_one_or_none()
    branches = (
        await db.execute(select(Branch).where(Branch.company_id == user.company_id, Branch.is_active == True))
    ).scalars().all()
    fx = (
        await db.execute(
            select(ExchangeRate)
            .where(ExchangeRate.company_id == user.company_id, ExchangeRate.is_active == True)
            .order_by(ExchangeRate.effective_date.desc())
            .limit(1)
        )
    ).scalar_one_or_none()

    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "locale": user.locale,
        "company_id": user.company_id,
        "company_name": company.name if company else "HPMS",
        "branch_id": user.branch_id,
        "department_id": user.department_id,
        "employee_id": user.employee_id,
        "role_code": role.code,
        "role_name": role.name,
        "data_scope": role.data_scope,
        "is_staff": role.code in STAFF_ROLES,
        "totp_enabled": user.totp_enabled,
        "permissions": permissions,
        "exchange_rate_khr": float(fx.rate) if fx else float(settings.DEFAULT_EXCHANGE_RATE_KHR),
        "branches": [
            {"id": b.id, "code": b.code, "name": b.name, "name_km": b.name_km, "name_zh": b.name_zh}
            for b in branches
        ],
    }


@router.post("/login")
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    ident = body.identifier.strip().lower()
    user = (
        await db.execute(select(User).where(or_(User.email == ident, User.username == ident)))
    ).scalar_one_or_none()

    ip = request.client.host if request.client else "127.0.0.1"
    if not user:
        raise unauthorized("INVALID_CREDENTIALS", "Incorrect username or password")

    if not user.is_active:
        raise unauthorized("ACCOUNT_DEACTIVATED", "Account has been deactivated")

    now = datetime.now(timezone.utc)
    if user.locked_until and user.locked_until > now:
        raise forbidden("ACCOUNT_LOCKED", "Account locked due to repeated failed attempts. Try again later.")

    if not verify_password(body.password, user.password_hash):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= settings.LOCKOUT_MAX_ATTEMPTS:
            user.locked_until = now + timedelta(minutes=settings.LOCKOUT_MINUTES)
        await record_audit(
            db,
            company_id=user.company_id,
            action="LOGIN_FAILED",
            resource_type="user",
            resource_id=user.id,
            actor_user_id=user.id,
            actor_email=user.email,
            severity="WARNING",
            ip_address=ip,
            after_data={"failed_attempts": user.failed_login_attempts},
        )
        await db.commit()
        raise unauthorized("INVALID_CREDENTIALS", "Incorrect username or password")

    role = (await db.execute(select(Role).where(Role.id == user.role_id))).scalar_one()
    if body.portal == "admin" and role.code not in STAFF_ROLES:
        raise forbidden("STAFF_ONLY", "Employee accounts must sign in via the Employee Self-Service Portal")

    if user.totp_enabled:
        if not body.totp_code:
            return {"mfa_required": True, "message": "Enter your 6-digit authenticator code"}
        if not verify_totp_code(user.totp_secret or "", body.totp_code):
            raise unauthorized("INVALID_MFA_CODE", "Invalid 2FA verification code")

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = now

    access_token = create_access_token({"sub": user.id, "cid": user.company_id, "role": role.code})
    refresh_token, jti = create_refresh_token({"sub": user.id, "cid": user.company_id})

    sess = UserSession(
        user_id=user.id,
        refresh_jti=jti,
        ip_address=ip,
        user_agent=(request.headers.get("user-agent") or "")[:250],
        expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(sess)
    await record_audit(
        db,
        company_id=user.company_id,
        action="LOGIN_SUCCESS",
        resource_type="user",
        resource_id=user.id,
        actor_user_id=user.id,
        actor_email=user.email,
        actor_role=role.code,
        ip_address=ip,
    )
    await db.commit()

    return {
        "mfa_required": False,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": await _build_user_payload(db, user),
    }


@router.post("/refresh")
async def refresh_token(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    try:
        payload = decode_token(body.refresh_token)
    except Exception:
        raise unauthorized("INVALID_REFRESH_TOKEN", "Refresh token is invalid or expired")

    if payload.get("type") != "refresh":
        raise unauthorized("INVALID_REFRESH_TOKEN", "Refresh token required")

    jti = payload.get("jti")
    sess = (await db.execute(select(UserSession).where(UserSession.refresh_jti == jti))).scalar_one_or_none()
    if not sess or sess.revoked_at is not None:
        raise unauthorized("SESSION_REVOKED", "Session has been revoked")

    user = (await db.execute(select(User).where(User.id == sess.user_id))).scalar_one_or_none()
    if not user or not user.is_active:
        raise unauthorized("ACCOUNT_DEACTIVATED", "User account inactive")

    role = (await db.execute(select(Role).where(Role.id == user.role_id))).scalar_one()
    # Rotate refresh token
    now = datetime.now(timezone.utc)
    sess.revoked_at = now
    new_access = create_access_token({"sub": user.id, "cid": user.company_id, "role": role.code})
    new_refresh, new_jti = create_refresh_token({"sub": user.id, "cid": user.company_id})
    db.add(
        UserSession(
            user_id=user.id,
            refresh_jti=new_jti,
            ip_address=sess.ip_address,
            user_agent=sess.user_agent,
            expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )
    )
    await db.commit()
    return {"access_token": new_access, "refresh_token": new_refresh, "token_type": "bearer"}


@router.post("/logout")
async def logout(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc)
    sessions = (
        await db.execute(
            select(UserSession).where(UserSession.user_id == principal.user_id, UserSession.revoked_at.is_(None))
        )
    ).scalars().all()
    for s in sessions:
        s.revoked_at = now
    await record_audit(
        db,
        company_id=principal.company_id,
        action="LOGOUT",
        resource_type="user",
        resource_id=principal.user_id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
    )
    await db.commit()
    return {"ok": True}


@router.get("/me")
async def get_me(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    return await _build_user_payload(db, user)


@router.get("/sessions")
async def list_sessions(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(UserSession)
            .where(UserSession.user_id == principal.user_id)
            .order_by(UserSession.created_at.desc())
            .limit(20)
        )
    ).scalars().all()
    return [
        {
            "id": s.id,
            "ip_address": s.ip_address,
            "user_agent": s.user_agent,
            "created_at": s.created_at.isoformat(),
            "expires_at": s.expires_at.isoformat(),
            "revoked_at": s.revoked_at.isoformat() if s.revoked_at else None,
            "is_active": s.revoked_at is None,
        }
        for s in rows
    ]


@router.delete("/sessions/{session_id}")
async def revoke_session(
    session_id: str,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    sess = (
        await db.execute(
            select(UserSession).where(UserSession.id == session_id, UserSession.user_id == principal.user_id)
        )
    ).scalar_one_or_none()
    if sess:
        sess.revoked_at = datetime.now(timezone.utc)
        await db.commit()
    return {"ok": True}


@router.post("/2fa/setup")
async def setup_2fa(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    secret = generate_totp_secret()
    user.totp_secret = secret
    await db.commit()
    return {"secret": secret, "provisioning_uri": build_totp_uri(secret, user.email)}


@router.post("/2fa/enable")
async def enable_2fa(
    body: TotpVerifyRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    if not user.totp_secret or not verify_totp_code(user.totp_secret, body.code):
        raise bad_request("INVALID_MFA_CODE", "Invalid authenticator verification code")
    user.totp_enabled = True
    await record_audit(
        db,
        company_id=principal.company_id,
        action="MFA_ENABLED",
        resource_type="user",
        resource_id=user.id,
        actor_user_id=user.id,
        actor_email=user.email,
        actor_role=principal.role_code,
    )
    await db.commit()
    return {"totp_enabled": True}


@router.post("/2fa/disable")
async def disable_2fa(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    user.totp_enabled = False
    user.totp_secret = None
    await db.commit()
    return {"totp_enabled": False}


@router.post("/password")
async def change_password(
    body: PasswordChangeRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    if not verify_password(body.current_password, user.password_hash):
        raise bad_request("INVALID_PASSWORD", "Current password is incorrect")
    user.password_hash = hash_password(body.new_password)
    await record_audit(
        db,
        company_id=principal.company_id,
        action="PASSWORD_CHANGED",
        resource_type="user",
        resource_id=user.id,
        actor_user_id=user.id,
        actor_email=user.email,
        actor_role=principal.role_code,
    )
    await db.commit()
    return {"ok": True}
