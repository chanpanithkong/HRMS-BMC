from dataclasses import dataclass
from typing import Any

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, set_rls_context
from app.core.exceptions import forbidden, unauthorized
from app.core.rbac import STAFF_ROLES, has_permission
from app.core.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class Principal:
    user_id: str
    email: str
    full_name: str
    company_id: str
    branch_id: str | None
    department_id: str | None
    employee_id: str | None
    role_code: str
    data_scope: str
    permissions: dict[str, list[str]]
    is_staff: bool

    def can(self, module: str, action: str) -> bool:
        if self.role_code == "OWNER":
            return True
        return has_permission(self.permissions, module, action)

    def can_view_salary(self) -> bool:
        return self.can("salary", "view") or self.can("payroll", "view")

    def can_view_bank_full(self) -> bool:
        return self.role_code in {"OWNER", "PAYMGR", "PAYOFF", "FINOFF"} or self.can("payments", "manage")


async def get_current_principal(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> Principal:
    from app.models.iam import Role, RolePermission, User

    if not creds or not creds.credentials:
        raise unauthorized("TOKEN_MISSING", "Authorization token is required")

    try:
        payload: dict[str, Any] = decode_token(creds.credentials)
    except Exception:
        raise unauthorized("TOKEN_INVALID", "Invalid or expired access token")

    if payload.get("type") != "access":
        raise unauthorized("TOKEN_INVALID", "Access token required")

    user_id = payload.get("sub")
    if not user_id:
        raise unauthorized("TOKEN_INVALID", "Malformed token subject")

    res = await db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise unauthorized("USER_NOT_FOUND", "User account no longer exists")
    if not user.is_active:
        raise unauthorized("ACCOUNT_DEACTIVATED", "User account has been deactivated")

    role_res = await db.execute(select(Role).where(Role.id == user.role_id))
    role = role_res.scalar_one_or_none()
    role_code = role.code if role else "EMPL"
    data_scope = role.data_scope if role else "OWN"

    perm_res = await db.execute(
        select(RolePermission).where(RolePermission.role_id == user.role_id)
    )
    permissions: dict[str, list[str]] = {}
    for rp in perm_res.scalars().all():
        permissions[rp.module_code] = list(rp.actions or [])

    await set_rls_context(db, user.company_id)

    principal = Principal(
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        company_id=user.company_id,
        branch_id=user.branch_id,
        department_id=user.department_id,
        employee_id=user.employee_id,
        role_code=role_code,
        data_scope=data_scope,
        permissions=permissions,
        is_staff=role_code in STAFF_ROLES,
    )
    request.state.principal = principal
    return principal


def require_permission(module: str, action: str = "view"):
    async def _checker(principal: Principal = Depends(get_current_principal)) -> Principal:
        if not principal.can(module, action):
            raise forbidden(
                "PERMISSION_DENIED",
                f"Missing required permission: {module}.{action}",
                details={"module": module, "action": action, "role": principal.role_code},
            )
        return principal

    return _checker


def require_staff(principal: Principal = Depends(get_current_principal)) -> Principal:
    if not principal.is_staff:
        raise forbidden("STAFF_ONLY", "This console is restricted to internal staff accounts")
    return principal
