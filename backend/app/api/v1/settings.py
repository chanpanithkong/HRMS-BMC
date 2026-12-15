import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_principal, require_permission
from app.core.exceptions import not_found
from app.core.rbac import ALL_ACTIONS, MODULES
from app.models.hr import Employee
from app.models.iam import (
    AuditLog,
    Branch,
    Company,
    DocumentSequence,
    ExchangeRate,
    Notification,
    Role,
    RolePermission,
    User,
)
from app.models.payroll import PayrollRun
from app.services.audit_service import record_audit, verify_audit_chain
from app.services.storage_service import storage_service

router = APIRouter(tags=["Settings & System"])


class CompanyProfileUpdate(BaseModel):
    name: str | None = None
    name_km: str | None = None
    name_zh: str | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    reduced_sod_mode: bool | None = None
    require_mfa_for_payroll: bool | None = None
    default_proration_method: str | None = None


class RolePermissionsUpdate(BaseModel):
    permissions: dict[str, list[str]]


@router.get("/settings/company")
async def get_company_settings(
    principal: Principal = Depends(require_permission("settings", "view")),
    db: AsyncSession = Depends(get_db),
):
    comp = (await db.execute(select(Company).where(Company.id == principal.company_id))).scalar_one()
    fx_rows = (
        await db.execute(
            select(ExchangeRate).where(ExchangeRate.company_id == comp.id).order_by(ExchangeRate.effective_date.desc()).limit(10)
        )
    ).scalars().all()
    return {
        "company": {
            "id": comp.id,
            "code": comp.code,
            "name": comp.name,
            "name_km": comp.name_km,
            "name_zh": comp.name_zh,
            "registration_no": comp.registration_no,
            "tax_id": comp.tax_id,
            "nssf_id": comp.nssf_id,
            "base_currency": comp.base_currency,
            "secondary_currency": comp.secondary_currency,
            "timezone": comp.timezone,
            "phone": comp.phone,
            "email": comp.email,
            "address": comp.address,
            "reduced_sod_mode": comp.reduced_sod_mode,
            "require_mfa_for_payroll": comp.require_mfa_for_payroll,
            "default_proration_method": comp.default_proration_method,
        },
        "exchange_rates": [
            {
                "id": r.id,
                "base_currency": r.base_currency,
                "quote_currency": r.quote_currency,
                "rate": float(r.rate),
                "effective_date": r.effective_date.isoformat(),
                "source": r.source,
            }
            for r in fx_rows
        ],
    }


@router.put("/settings/company")
async def update_company_settings(
    body: CompanyProfileUpdate,
    principal: Principal = Depends(require_permission("settings", "update")),
    db: AsyncSession = Depends(get_db),
):
    comp = (await db.execute(select(Company).where(Company.id == principal.company_id))).scalar_one()
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(comp, field, val)
    await record_audit(
        db,
        company_id=principal.company_id,
        action="COMPANY_SETTINGS_UPDATED",
        resource_type="company",
        resource_id=comp.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data=body.model_dump(exclude_none=True),
    )
    await db.commit()
    return {"ok": True, "name": comp.name}


@router.get("/settings/users")
async def list_users(
    principal: Principal = Depends(require_permission("users", "view")),
    db: AsyncSession = Depends(get_db),
):
    roles = {r.id: r for r in (await db.execute(select(Role).where(Role.company_id == principal.company_id))).scalars().all()}
    branches = {b.id: b.name for b in (await db.execute(select(Branch).where(Branch.company_id == principal.company_id))).scalars().all()}
    users = (await db.execute(select(User).where(User.company_id == principal.company_id).order_by(User.email))).scalars().all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "username": u.username,
            "full_name": u.full_name,
            "role_id": u.role_id,
            "role_code": roles[u.role_id].code if u.role_id in roles else "—",
            "role_name": roles[u.role_id].name if u.role_id in roles else "—",
            "branch_name": branches.get(u.branch_id or "", "All Branches"),
            "is_active": u.is_active,
            "totp_enabled": u.totp_enabled,
            "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
        }
        for u in users
    ]


@router.get("/settings/rbac/matrix")
async def get_rbac_matrix(
    principal: Principal = Depends(require_permission("users", "view")),
    db: AsyncSession = Depends(get_db),
):
    roles = (await db.execute(select(Role).where(Role.company_id == principal.company_id).order_by(Role.code))).scalars().all()
    perms = (await db.execute(select(RolePermission))).scalars().all()
    user_counts_rows = (
        await db.execute(
            select(User.role_id, func.count(User.id))
            .where(User.company_id == principal.company_id)
            .group_by(User.role_id)
        )
    ).all()
    user_counts = {rid: cnt for rid, cnt in user_counts_rows}

    perm_map: dict[str, dict[str, list[str]]] = {}
    for p in perms:
        perm_map.setdefault(p.role_id, {})[p.module_code] = list(p.actions or [])

    return {
        "modules": MODULES,
        "actions": ALL_ACTIONS,
        "roles": [
            {
                "id": r.id,
                "code": r.code,
                "name": r.name,
                "description": r.description,
                "data_scope": r.data_scope,
                "is_system": r.is_system,
                "user_count": user_counts.get(r.id, 0),
                "permissions": perm_map.get(r.id, {}),
            }
            for r in roles
        ],
    }


@router.put("/settings/rbac/roles/{role_id}")
async def update_role_permissions(
    role_id: str,
    body: RolePermissionsUpdate,
    principal: Principal = Depends(require_permission("users", "manage")),
    db: AsyncSession = Depends(get_db),
):
    role = (
        await db.execute(select(Role).where(Role.id == role_id, Role.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not role:
        raise not_found("ROLE_NOT_FOUND", "Role not found")

    existing = {
        rp.module_code: rp
        for rp in (await db.execute(select(RolePermission).where(RolePermission.role_id == role.id))).scalars().all()
    }
    for mcode, acts in body.permissions.items():
        clean_acts = [a for a in acts if a in ALL_ACTIONS]
        if mcode in existing:
            existing[mcode].actions = clean_acts
        else:
            db.add(RolePermission(role_id=role.id, module_code=mcode, actions=clean_acts))

    await record_audit(
        db,
        company_id=principal.company_id,
        action="RBAC_ROLE_UPDATED",
        resource_type="role",
        resource_id=role.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"role_code": role.code, "modules_updated": len(body.permissions)},
    )
    await db.commit()
    return {"ok": True, "role_code": role.code}


@router.get("/settings/audit-logs")
async def list_audit_logs(
    limit: int = 100,
    principal: Principal = Depends(require_permission("audit", "view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(AuditLog)
            .where(AuditLog.company_id == principal.company_id)
            .order_by(AuditLog.created_at.desc())
            .limit(min(limit, 250))
        )
    ).scalars().all()
    return [
        {
            "id": a.id,
            "created_at": a.created_at.isoformat(),
            "actor_email": a.actor_email,
            "actor_role": a.actor_role,
            "action": a.action,
            "resource_type": a.resource_type,
            "resource_id": a.resource_id,
            "severity": a.severity,
            "ip_address": a.ip_address,
            "entry_hash": a.entry_hash[:16],
        }
        for a in rows
    ]


@router.get("/settings/audit-logs/verify")
async def verify_audit_logs(
    principal: Principal = Depends(require_permission("audit", "view")),
    db: AsyncSession = Depends(get_db),
):
    return await verify_audit_chain(db, principal.company_id)


@router.get("/notifications")
async def list_notifications(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(Notification)
            .where(Notification.user_id == principal.user_id)
            .order_by(Notification.created_at.desc())
            .limit(30)
        )
    ).scalars().all()
    return [
        {
            "id": n.id,
            "category": n.category,
            "severity": n.severity,
            "title": n.title,
            "body": n.body,
            "link": n.link,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
        }
        for n in rows
    ]


@router.post("/notifications/mark-all-read")
async def mark_all_notifications_read(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(Notification).where(Notification.user_id == principal.user_id, Notification.is_read == False)
        )
    ).scalars().all()
    for n in rows:
        n.is_read = True
    await db.commit()
    return {"ok": True, "marked": len(rows)}


@router.get("/system/health")
async def get_system_health(
    principal: Principal = Depends(require_permission("settings", "view")),
    db: AsyncSession = Depends(get_db),
):
    emp_cnt = (await db.execute(select(func.count(Employee.id)))).scalar() or 0
    run_cnt = (await db.execute(select(func.count(PayrollRun.id)))).scalar() or 0
    audit_cnt = (await db.execute(select(func.count(AuditLog.id)))).scalar() or 0
    seqs = (await db.execute(select(DocumentSequence))).scalars().all()

    backup_dir = Path(settings.BACKUP_DIR)
    backup_files = sorted(backup_dir.glob("*.dump.gz"), key=lambda p: p.stat().st_mtime, reverse=True) if backup_dir.exists() else []

    redis_status = "UP"
    try:
        import redis as redis_lib
        r = redis_lib.from_url(settings.REDIS_URL, socket_connect_timeout=1)
        r.ping()
    except Exception:
        redis_status = "LOCAL_FALLBACK"

    return {
        "status": "HEALTHY",
        "counts": {"employees": emp_cnt, "payroll_runs": run_cnt, "audit_logs": audit_cnt},
        "sequences": [{"doc_type": s.doc_type, "prefix": s.prefix, "year": s.year, "last_number": s.last_number} for s in seqs],
        "integrations": {
            "POSTGRES": {"status": "UP"},
            "REDIS": {"status": redis_status},
            "MINIO": storage_service.health_check(),
            "PG_BACKUP": {
                "status": "ACTIVE" if backup_files else "PENDING_FIRST_RUN",
                "backup_count": len(backup_files),
                "latest_backup": backup_files[0].name if backup_files else None,
            },
        },
    }


@router.get("/system/backup/export")
async def export_system_snapshot(
    principal: Principal = Depends(require_permission("settings", "export")),
    db: AsyncSession = Depends(get_db),
):
    chain = await verify_audit_chain(db, principal.company_id)
    payload = {
        "system": "HPMS",
        "company_id": principal.company_id,
        "audit_chain": chain,
        "exported_by": principal.email,
    }
    return Response(
        content=json.dumps(payload, indent=2).encode("utf-8"),
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="hpms-system-snapshot.json"'},
    )
