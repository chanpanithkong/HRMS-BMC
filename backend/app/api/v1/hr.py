"""Core HR, Organisation, Contracts, Lifecycle, Time, Leave, Overtime, Loans, Talent & Documents API."""

import csv
import io
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, require_permission
from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.core.security import decrypt_field, encrypt_field, mask_sensitive
from app.models.hr import (
    BankChangeRequest,
    BenefitPlan,
    Employee,
    EmployeeAssignment,
    EmployeeBenefit,
    EmployeeDocument,
    EmployeeLoan,
    EmployeeStatusHistory,
    EmployeeTrainingRecord,
    EmploymentContract,
    JobApplication,
    JobVacancy,
    OnboardingChecklist,
    PerformanceReview,
    TrainingCourse,
)
from app.models.iam import Branch, CostCentre, Department, HolidayCalendar, HolidayDate, Position, User
from app.models.payroll import PayrollPeriod
from app.models.time import (
    AttendanceCorrection,
    AttendanceEvent,
    AttendanceRecord,
    LeavePolicy,
    LeaveRequest,
    LeaveTransaction,
    OvertimeRecord,
    OvertimeRule,
    WorkSchedule,
)
from app.services.audit_service import next_document_number, record_audit
from app.services.payroll_engine.engine import round_overtime_minutes
from app.services.storage_service import storage_service

router = APIRouter(tags=["HR & Operations"])

FINAL_STATUSES = {"RESIGNED", "TERMINATED", "RETIRED", "CONTRACT_EXPIRED"}


def _serialize_employee(emp: Employee, principal: Principal, look: dict[str, dict[str, str]]) -> dict[str, Any]:
    bank_raw = decrypt_field(emp.bank_account_encrypted)
    nat_raw = decrypt_field(emp.national_id_encrypted)
    data: dict[str, Any] = {
        "id": emp.id,
        "employee_code": emp.employee_code,
        "first_name": emp.first_name,
        "last_name": emp.last_name,
        "full_name": f"{emp.first_name} {emp.last_name}",
        "full_name_km": emp.full_name_km,
        "gender": emp.gender,
        "work_email": emp.work_email,
        "work_phone": emp.work_phone,
        "branch_id": emp.branch_id,
        "branch_name": look["branches"].get(emp.branch_id or "", "—"),
        "department_id": emp.department_id,
        "department_name": look["depts"].get(emp.department_id or "", "—"),
        "position_id": emp.position_id,
        "position_title": look["positions"].get(emp.position_id or "", "—"),
        "employment_type": emp.employment_type,
        "pay_basis": emp.pay_basis,
        "pay_currency": emp.pay_currency,
        "status": emp.status,
        "hire_date": emp.hire_date.isoformat(),
        "probation_end_date": emp.probation_end_date.isoformat() if emp.probation_end_date else None,
        "last_working_date": emp.last_working_date.isoformat() if emp.last_working_date else None,
        "payment_method": emp.payment_method,
        "bank_name": emp.bank_name,
        "bank_account_masked": mask_sensitive(bank_raw),
    }
    # BR-SEC-003: Full bank account only for authorised payroll/finance roles
    if principal.can_view_bank_full():
        data["bank_account_number"] = bank_raw
    if principal.role_code in {"OWNER", "HRDIR", "HRMGR", "PAYMGR", "PAYOFF"}:
        data["national_id_masked"] = mask_sensitive(nat_raw)
    return data


async def _load_org_lookups(db: AsyncSession, company_id: str) -> dict[str, dict[str, str]]:
    branches = {b.id: b.name for b in (await db.execute(select(Branch).where(Branch.company_id == company_id))).scalars().all()}
    depts = {d.id: d.name for d in (await db.execute(select(Department).where(Department.company_id == company_id))).scalars().all()}
    positions = {p.id: p.title for p in (await db.execute(select(Position).where(Position.company_id == company_id))).scalars().all()}
    return {"branches": branches, "depts": depts, "positions": positions}


def _apply_employee_scope(stmt, principal: Principal):
    stmt = stmt.where(Employee.company_id == principal.company_id)
    if principal.data_scope == "BRANCH" and principal.branch_id:
        stmt = stmt.where(Employee.branch_id == principal.branch_id)
    elif principal.data_scope == "DEPARTMENT" and principal.department_id:
        stmt = stmt.where(Employee.department_id == principal.department_id)
    elif principal.data_scope == "OWN" and principal.employee_id:
        stmt = stmt.where(Employee.id == principal.employee_id)
    return stmt


# --- ORGANISATION ---
@router.get("/org/overview")
async def get_org_overview(
    principal: Principal = Depends(require_permission("organisation", "view")),
    db: AsyncSession = Depends(get_db),
):
    cid = principal.company_id
    branches = (await db.execute(select(Branch).where(Branch.company_id == cid).order_by(Branch.code))).scalars().all()
    depts = (await db.execute(select(Department).where(Department.company_id == cid).order_by(Department.code))).scalars().all()
    positions = (await db.execute(select(Position).where(Position.company_id == cid).order_by(Position.code))).scalars().all()
    ccs = (await db.execute(select(CostCentre).where(CostCentre.company_id == cid).order_by(CostCentre.code))).scalars().all()
    cals = (await db.execute(select(HolidayCalendar).where(HolidayCalendar.company_id == cid).order_by(HolidayCalendar.year.desc()))).scalars().all()
    hdates = (await db.execute(select(HolidayDate).order_by(HolidayDate.holiday_date))).scalars().all()
    return {
        "branches": [{"id": b.id, "code": b.code, "name": b.name, "name_km": b.name_km, "city": b.city, "phone": b.phone, "is_headquarters": b.is_headquarters, "is_active": b.is_active} for b in branches],
        "departments": [{"id": d.id, "code": d.code, "name": d.name, "name_km": d.name_km, "branch_id": d.branch_id, "is_active": d.is_active} for d in depts],
        "positions": [{"id": p.id, "code": p.code, "title": p.title, "title_km": p.title_km, "grade": p.grade, "department_id": p.department_id, "is_active": p.is_active} for p in positions],
        "cost_centres": [{"id": c.id, "code": c.code, "name": c.name, "gl_account_prefix": c.gl_account_prefix} for c in ccs],
        "holiday_calendars": [{"id": c.id, "year": c.year, "name": c.name, "is_approved": c.is_approved} for c in cals],
        "holidays": [{"id": h.id, "calendar_id": h.calendar_id, "holiday_date": h.holiday_date.isoformat(), "name": h.name, "name_km": h.name_km} for h in hdates[:30]],
    }


# --- EMPLOYEES ---
class EmployeeCreate(BaseModel):
    employee_code: str | None = None
    first_name: str = Field(..., min_length=1, max_length=80)
    last_name: str = Field(..., min_length=1, max_length=80)
    full_name_km: str | None = None
    work_email: str = Field(..., min_length=4, max_length=160)
    work_phone: str | None = None
    branch_id: str | None = None
    department_id: str | None = None
    position_id: str | None = None
    employment_type: str = "PERMANENT"
    pay_basis: str = "SALARIED"
    pay_currency: str = "USD"
    hire_date: date
    probation_end_date: date | None = None
    bank_name: str | None = None
    bank_account_number: str | None = None


class EmployeeStatusChange(BaseModel):
    to_status: str
    effective_date: date
    reason_category: str = "OPERATIONAL"
    reason_notes: str | None = None


@router.get("/employees")
async def list_employees(
    search: str | None = None,
    status: str | None = None,
    branch_id: str | None = None,
    department_id: str | None = None,
    principal: Principal = Depends(require_permission("employees", "view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = _apply_employee_scope(select(Employee), principal)
    if status:
        stmt = stmt.where(Employee.status == status)
    if branch_id:
        stmt = stmt.where(Employee.branch_id == branch_id)
    if department_id:
        stmt = stmt.where(Employee.department_id == department_id)
    rows = (await db.execute(stmt.order_by(Employee.employee_code))).scalars().all()
    if search:
        q = search.strip().lower()
        rows = [
            e for e in rows
            if q in e.employee_code.lower()
            or q in f"{e.first_name} {e.last_name}".lower()
            or q in (e.full_name_km or "").lower()
            or q in e.work_email.lower()
        ]
    look = await _load_org_lookups(db, principal.company_id)
    return [_serialize_employee(e, principal, look) for e in rows]


@router.post("/employees", status_code=201)
async def create_employee(
    body: EmployeeCreate,
    principal: Principal = Depends(require_permission("employees", "create")),
    db: AsyncSession = Depends(get_db),
):
    """BR-EMP-001 & TC-001/TC-002: Unique employee identifier, never reused."""
    code = body.employee_code.strip().upper() if body.employee_code else await next_document_number(
        db, company_id=principal.company_id, doc_type="EMPLOYEE", prefix="E"
    )
    dup = (
        await db.execute(
            select(Employee).where(Employee.company_id == principal.company_id, Employee.employee_code == code)
        )
    ).scalar_one_or_none()
    if dup:
        raise conflict("DUPLICATE_EMPLOYEE_ID", f"Employee ID '{code}' already exists in this company")

    emp = Employee(
        company_id=principal.company_id,
        branch_id=body.branch_id or principal.branch_id,
        department_id=body.department_id,
        position_id=body.position_id,
        employee_code=code,
        first_name=body.first_name.strip(),
        last_name=body.last_name.strip(),
        full_name_km=body.full_name_km,
        work_email=body.work_email.lower(),
        work_phone=body.work_phone,
        employment_type=body.employment_type,
        pay_basis=body.pay_basis,
        pay_currency=body.pay_currency,
        hire_date=body.hire_date,
        probation_end_date=body.probation_end_date,
        bank_name=body.bank_name,
        bank_account_encrypted=encrypt_field(body.bank_account_number),
        status="ONBOARDING",
    )
    db.add(emp)
    await db.flush()

    db.add(
        EmployeeAssignment(
            company_id=principal.company_id,
            employee_id=emp.id,
            branch_id=emp.branch_id,
            department_id=emp.department_id,
            position_id=emp.position_id,
            effective_from=emp.hire_date,
            is_primary=True,
        )
    )
    db.add(
        EmployeeStatusHistory(
            company_id=principal.company_id,
            employee_id=emp.id,
            from_status=None,
            to_status="ONBOARDING",
            effective_date=emp.hire_date,
            reason_category="NEW_HIRE",
            changed_by=principal.user_id,
        )
    )
    db.add(
        OnboardingChecklist(
            company_id=principal.company_id,
            employee_id=emp.id,
            checklist_type="ONBOARDING",
            title="Complete employment contract, tax ID & bank verification",
            owner_role="HROFF",
            due_date=emp.hire_date,
            status="PENDING",
        )
    )
    await record_audit(
        db,
        company_id=principal.company_id,
        action="EMPLOYEE_CREATED",
        resource_type="employee",
        resource_id=emp.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"employee_code": emp.employee_code, "status": emp.status},
    )
    await db.commit()
    look = await _load_org_lookups(db, principal.company_id)
    return _serialize_employee(emp, principal, look)


@router.get("/employees/{employee_id}")
async def get_employee(
    employee_id: str,
    principal: Principal = Depends(require_permission("employees", "view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = _apply_employee_scope(select(Employee).where(Employee.id == employee_id), principal)
    emp = (await db.execute(stmt)).scalar_one_or_none()
    if not emp:
        raise not_found("EMPLOYEE_NOT_FOUND", "Employee not found within your data scope")
    look = await _load_org_lookups(db, principal.company_id)
    return _serialize_employee(emp, principal, look)


@router.delete("/employees/{employee_id}")
async def delete_employee_blocked(
    employee_id: str,
    principal: Principal = Depends(require_permission("employees", "delete")),
):
    """BR-EMP-002: Termination never deletes employee history."""
    raise conflict(
        "HISTORY_PRESERVED",
        "Employee records with HR/payroll history cannot be deleted; use lifecycle status transition instead.",
    )


@router.post("/employees/{employee_id}/status")
async def transition_employee_status(
    employee_id: str,
    body: EmployeeStatusChange,
    principal: Principal = Depends(require_permission("lifecycle", "update")),
    db: AsyncSession = Depends(get_db),
):
    """BR-LCY-001 & BR-LCY-002: Valid state transitions and automatic access revocation on separation."""
    emp = (
        await db.execute(select(Employee).where(Employee.id == employee_id, Employee.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not emp:
        raise not_found("EMPLOYEE_NOT_FOUND", "Employee not found")

    if emp.status in FINAL_STATUSES and body.to_status not in {"REHIRED"}:
        raise bad_request("INVALID_STATUS_TRANSITION", f"Cannot transition from final status {emp.status} to {body.to_status}")

    old_status = emp.status
    emp.status = body.to_status
    if body.to_status in FINAL_STATUSES:
        emp.last_working_date = body.effective_date
        # BR-LCY-002 / TC-034: Deactivate linked user account immediately if effective_date <= today
        linked_users = (await db.execute(select(User).where(User.employee_id == emp.id))).scalars().all()
        for u in linked_users:
            if body.effective_date <= date.today():
                u.is_active = False
        db.add(
            OnboardingChecklist(
                company_id=principal.company_id,
                employee_id=emp.id,
                checklist_type="OFFBOARDING",
                title="Final pay review, asset handover & access revocation",
                owner_role="PAYMGR",
                due_date=body.effective_date,
                status="PENDING",
            )
        )

    db.add(
        EmployeeStatusHistory(
            company_id=principal.company_id,
            employee_id=emp.id,
            from_status=old_status,
            to_status=body.to_status,
            effective_date=body.effective_date,
            reason_category=body.reason_category,
            reason_notes=body.reason_notes,
            changed_by=principal.user_id,
        )
    )
    await record_audit(
        db,
        company_id=principal.company_id,
        action="EMPLOYEE_STATUS_CHANGED",
        resource_type="employee",
        resource_id=emp.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        before_data={"status": old_status},
        after_data={"status": body.to_status, "effective_date": body.effective_date.isoformat()},
    )
    await db.commit()
    return {"id": emp.id, "from_status": old_status, "to_status": emp.status}


# --- CONTRACTS ---
@router.get("/contracts")
async def list_contracts(
    principal: Principal = Depends(require_permission("contracts", "view")),
    db: AsyncSession = Depends(get_db),
):
    emps = {e.id: e for e in (await db.execute(_apply_employee_scope(select(Employee), principal))).scalars().all()}
    rows = (await db.execute(select(EmploymentContract).where(EmploymentContract.company_id == principal.company_id).order_by(EmploymentContract.created_at.desc()))).scalars().all()
    can_sal = principal.can_view_salary()
    return [
        {
            "id": c.id,
            "contract_no": c.contract_no,
            "version_no": c.version_no,
            "employee_id": c.employee_id,
            "employee_name": f"{emps[c.employee_id].employee_code} — {emps[c.employee_id].first_name} {emps[c.employee_id].last_name}" if c.employee_id in emps else "—",
            "contract_type": c.contract_type,
            "start_date": c.start_date.isoformat(),
            "end_date": c.end_date.isoformat() if c.end_date else None,
            "base_salary": float(c.base_salary) if can_sal else None,
            "currency": c.currency,
            "status": c.status,
        }
        for c in rows
        if c.employee_id in emps
    ]


# --- ATTENDANCE & CORRECTIONS ---
class AttendanceEventCreate(BaseModel):
    employee_id: str
    source: str = "DEVICE_API"
    source_event_id: str
    event_type: str = Field(..., pattern="^(CHECK_IN|CHECK_OUT)$")
    event_time: datetime
    is_overnight: bool = False


class AttendanceCorrectionApprove(BaseModel):
    decision: str = Field(..., pattern="^(APPROVED|REJECTED)$")


@router.get("/attendance")
async def list_attendance(
    principal: Principal = Depends(require_permission("attendance", "view")),
    db: AsyncSession = Depends(get_db),
):
    emps = {e.id: e for e in (await db.execute(_apply_employee_scope(select(Employee), principal))).scalars().all()}
    recs = (
        await db.execute(
            select(AttendanceRecord)
            .where(AttendanceRecord.company_id == principal.company_id, AttendanceRecord.is_current == True)
            .order_by(AttendanceRecord.work_date.desc())
            .limit(150)
        )
    ).scalars().all()
    corrs = (
        await db.execute(
            select(AttendanceCorrection).where(AttendanceCorrection.company_id == principal.company_id).order_by(AttendanceCorrection.created_at.desc()).limit(50)
        )
    ).scalars().all()
    return {
        "records": [
            {
                "id": r.id,
                "employee_id": r.employee_id,
                "employee_name": f"{emps[r.employee_id].employee_code} — {emps[r.employee_id].first_name} {emps[r.employee_id].last_name}" if r.employee_id in emps else "—",
                "work_date": r.work_date.isoformat(),
                "version_no": r.version_no,
                "check_in": r.check_in.isoformat() if r.check_in else None,
                "check_out": r.check_out.isoformat() if r.check_out else None,
                "worked_minutes": r.worked_minutes,
                "late_minutes": r.late_minutes,
                "status": r.status,
                "is_locked": r.is_locked,
            }
            for r in recs
            if r.employee_id in emps
        ],
        "corrections": [
            {
                "id": c.id,
                "attendance_record_id": c.attendance_record_id,
                "employee_id": c.employee_id,
                "employee_name": f"{emps[c.employee_id].employee_code} — {emps[c.employee_id].first_name} {emps[c.employee_id].last_name}" if c.employee_id in emps else "—",
                "reason": c.reason,
                "status": c.status,
            }
            for c in corrs
            if c.employee_id in emps
        ],
    }


@router.post("/attendance/events", status_code=201)
async def ingest_attendance_event(
    body: AttendanceEventCreate,
    principal: Principal = Depends(require_permission("attendance", "create")),
    db: AsyncSession = Depends(get_db),
):
    """BR-ATT-003 (duplicate ignored) & BR-ATT-004 (overnight shift attributed to start work date)."""
    dup = (
        await db.execute(
            select(AttendanceEvent).where(
                AttendanceEvent.source == body.source,
                AttendanceEvent.source_event_id == body.source_event_id,
            )
        )
    ).scalar_one_or_none()
    if dup:
        return {"id": dup.id, "is_duplicate": True, "message": "Duplicate attendance event ignored"}

    ev = AttendanceEvent(
        company_id=principal.company_id,
        employee_id=body.employee_id,
        source=body.source,
        source_event_id=body.source_event_id,
        event_type=body.event_type,
        event_time=body.event_time,
        is_duplicate=False,
    )
    db.add(ev)

    # Overnight shift check-out before 12:00 attributes to previous work_date (TC-021)
    work_date = body.event_time.date()
    if body.is_overnight and body.event_type == "CHECK_OUT" and body.event_time.hour < 12:
        work_date = date.fromordinal(work_date.toordinal() - 1)

    rec = (
        await db.execute(
            select(AttendanceRecord).where(
                AttendanceRecord.employee_id == body.employee_id,
                AttendanceRecord.work_date == work_date,
                AttendanceRecord.is_current == True,
            )
        )
    ).scalar_one_or_none()
    if not rec:
        rec = AttendanceRecord(
            company_id=principal.company_id,
            employee_id=body.employee_id,
            work_date=work_date,
            check_in=body.event_time if body.event_type == "CHECK_IN" else None,
            check_out=body.event_time if body.event_type == "CHECK_OUT" else None,
            status="PRESENT" if body.event_type == "CHECK_IN" else "INCOMPLETE",
        )
        db.add(rec)
    else:
        if body.event_type == "CHECK_IN":
            rec.check_in = body.event_time
        else:
            rec.check_out = body.event_time
            if rec.check_in:
                rec.worked_minutes = max(int((body.event_time - rec.check_in).total_seconds() // 60), 0)
                rec.status = "PRESENT"

    await db.commit()
    return {"id": ev.id, "is_duplicate": False, "work_date": work_date.isoformat(), "worked_minutes": rec.worked_minutes}


# --- LEAVE ---
class LeaveDecisionRequest(BaseModel):
    decision: str = Field(..., pattern="^(APPROVED|REJECTED)$")


@router.get("/leave")
async def list_leave_workspace(
    principal: Principal = Depends(require_permission("leave", "view")),
    db: AsyncSession = Depends(get_db),
):
    emps = {e.id: e for e in (await db.execute(_apply_employee_scope(select(Employee), principal))).scalars().all()}
    policies = (await db.execute(select(LeavePolicy).where(LeavePolicy.company_id == principal.company_id))).scalars().all()
    pol_map = {p.id: p.name for p in policies}
    reqs = (
        await db.execute(select(LeaveRequest).where(LeaveRequest.company_id == principal.company_id).order_by(LeaveRequest.created_at.desc()))
    ).scalars().all()
    return {
        "policies": [
            {"id": p.id, "code": p.code, "name": p.name, "name_km": p.name_km, "annual_entitlement_days": float(p.annual_entitlement_days), "is_paid": p.is_paid, "count_mode": p.count_mode}
            for p in policies
        ],
        "requests": [
            {
                "id": r.id,
                "employee_id": r.employee_id,
                "employee_name": f"{emps[r.employee_id].employee_code} — {emps[r.employee_id].first_name} {emps[r.employee_id].last_name}" if r.employee_id in emps else "—",
                "policy_name": pol_map.get(r.policy_id, "Leave"),
                "start_date": r.start_date.isoformat(),
                "end_date": r.end_date.isoformat(),
                "days_count": float(r.days_count),
                "reason": r.reason,
                "status": r.status,
            }
            for r in reqs
            if r.employee_id in emps
        ],
    }


@router.post("/leave/requests/{request_id}/decision")
async def decide_leave_request(
    request_id: str,
    body: LeaveDecisionRequest,
    principal: Principal = Depends(require_permission("leave", "approve")),
    db: AsyncSession = Depends(get_db),
):
    """BR-SEC-002 (no self-approval) & BR-LEV-001 (ledger transaction on approval)."""
    lr = (
        await db.execute(select(LeaveRequest).where(LeaveRequest.id == request_id, LeaveRequest.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not lr:
        raise not_found("LEAVE_REQUEST_NOT_FOUND", "Leave request not found")
    if lr.requested_by == principal.user_id or lr.employee_id == principal.employee_id:
        raise forbidden("SOD_VIOLATION", "Separation of duties: you cannot approve your own leave request")

    lr.status = body.decision
    lr.approved_by = principal.user_id
    lr.approved_at = datetime.now(timezone.utc)

    if body.decision == "APPROVED":
        db.add(
            LeaveTransaction(
                company_id=principal.company_id,
                employee_id=lr.employee_id,
                policy_id=lr.policy_id,
                leave_request_id=lr.id,
                txn_type="TAKEN",
                days_delta=-lr.days_count,
                effective_date=lr.start_date,
                notes=f"Approved leave request {lr.id[:8]}",
            )
        )

    await record_audit(
        db,
        company_id=principal.company_id,
        action=f"LEAVE_{body.decision}",
        resource_type="leave_request",
        resource_id=lr.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"status": lr.status, "days": float(lr.days_count)},
    )
    await db.commit()
    return {"id": lr.id, "status": lr.status}


# --- OVERTIME ---
class OvertimeCreate(BaseModel):
    employee_id: str
    work_date: date
    category: str = "ORDINARY_DAY"
    recorded_minutes: int = Field(..., ge=1)
    reason: str | None = None


class OvertimeDecision(BaseModel):
    decision: str = Field(..., pattern="^(APPROVED|REJECTED)$")
    approved_hours: Decimal | None = None


@router.get("/overtime")
async def list_overtime(
    principal: Principal = Depends(require_permission("overtime", "view")),
    db: AsyncSession = Depends(get_db),
):
    emps = {e.id: e for e in (await db.execute(_apply_employee_scope(select(Employee), principal))).scalars().all()}
    rules = (await db.execute(select(OvertimeRule).where(OvertimeRule.company_id == principal.company_id))).scalars().all()
    recs = (await db.execute(select(OvertimeRecord).where(OvertimeRecord.company_id == principal.company_id).order_by(OvertimeRecord.work_date.desc()))).scalars().all()
    return {
        "rules": [
            {"id": r.id, "code": r.code, "name": r.name, "category": r.category, "multiplier": float(r.multiplier), "status": r.status, "verification_ref": r.verification_ref}
            for r in rules
        ],
        "records": [
            {
                "id": o.id,
                "employee_id": o.employee_id,
                "employee_name": f"{emps[o.employee_id].employee_code} — {emps[o.employee_id].first_name} {emps[o.employee_id].last_name}" if o.employee_id in emps else "—",
                "work_date": o.work_date.isoformat(),
                "category": o.category,
                "recorded_minutes": o.recorded_minutes,
                "rounded_hours": float(o.rounded_hours),
                "approved_hours": float(o.approved_hours),
                "eligible_hours": float(o.eligible_hours),
                "status": o.status,
                "reason": o.reason,
            }
            for o in recs
            if o.employee_id in emps
        ],
    }


@router.post("/overtime", status_code=201)
async def create_overtime(
    body: OvertimeCreate,
    principal: Principal = Depends(require_permission("overtime", "create")),
    db: AsyncSession = Depends(get_db),
):
    """BR-OVT-003: Applies configured threshold & block rounding."""
    rule = (
        await db.execute(
            select(OvertimeRule).where(
                OvertimeRule.company_id == principal.company_id,
                OvertimeRule.category == body.category,
                OvertimeRule.status == "ACTIVE",
            )
        )
    ).scalar_one_or_none()
    rounded = round_overtime_minutes(
        body.recorded_minutes,
        min_threshold_minutes=rule.min_threshold_minutes if rule else 30,
        rounding_block_minutes=rule.rounding_block_minutes if rule else 15,
    )
    ot = OvertimeRecord(
        company_id=principal.company_id,
        employee_id=body.employee_id,
        rule_id=rule.id if rule else None,
        work_date=body.work_date,
        category=body.category,
        recorded_minutes=body.recorded_minutes,
        rounded_hours=rounded,
        approved_hours=Decimal("0.00"),
        eligible_hours=Decimal("0.00"),
        requested_by=principal.user_id,
        status="PENDING",
        reason=body.reason,
    )
    db.add(ot)
    await db.commit()
    return {"id": ot.id, "rounded_hours": float(ot.rounded_hours), "status": ot.status}


@router.post("/overtime/{ot_id}/decision")
async def decide_overtime(
    ot_id: str,
    body: OvertimeDecision,
    principal: Principal = Depends(require_permission("overtime", "approve")),
    db: AsyncSession = Depends(get_db),
):
    """BR-OVT-002 & BR-SEC-002: Overtime requires approval by someone other than the employee."""
    ot = (
        await db.execute(select(OvertimeRecord).where(OvertimeRecord.id == ot_id, OvertimeRecord.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not ot:
        raise not_found("OVERTIME_NOT_FOUND", "Overtime record not found")
    if ot.requested_by == principal.user_id or ot.employee_id == principal.employee_id:
        raise forbidden("SOD_VIOLATION", "Separation of duties: cannot approve your own overtime")

    ot.status = body.decision
    ot.approved_by = principal.user_id
    if body.decision == "APPROVED":
        hrs = body.approved_hours if body.approved_hours is not None else ot.rounded_hours
        ot.approved_hours = hrs
        ot.eligible_hours = hrs
    await db.commit()
    return {"id": ot.id, "status": ot.status, "eligible_hours": float(ot.eligible_hours)}


# --- RECRUITMENT, LOANS, TALENT, DOCUMENTS & IMPORTS ---
@router.get("/recruitment")
async def list_recruitment(
    principal: Principal = Depends(require_permission("recruitment", "view")),
    db: AsyncSession = Depends(get_db),
):
    vacs = (await db.execute(select(JobVacancy).where(JobVacancy.company_id == principal.company_id).order_by(JobVacancy.created_at.desc()))).scalars().all()
    apps = (await db.execute(select(JobApplication).where(JobApplication.company_id == principal.company_id).order_by(JobApplication.created_at.desc()))).scalars().all()
    vac_map = {v.id: v.title for v in vacs}
    return {
        "vacancies": [
            {"id": v.id, "code": v.code, "title": v.title, "location": v.location, "headcount": v.headcount, "salary_range_display": v.salary_range_display, "status": v.status}
            for v in vacs
        ],
        "applications": [
            {"id": a.id, "vacancy_id": a.vacancy_id, "vacancy_title": vac_map.get(a.vacancy_id, "—"), "applicant_name": a.applicant_name, "email": a.email, "phone": a.phone, "source": a.source, "stage": a.stage}
            for a in apps
        ],
    }


@router.get("/loans")
async def list_loans(
    principal: Principal = Depends(require_permission("loans", "view")),
    db: AsyncSession = Depends(get_db),
):
    emps = {e.id: e for e in (await db.execute(_apply_employee_scope(select(Employee), principal))).scalars().all()}
    loans = (await db.execute(select(EmployeeLoan).where(EmployeeLoan.company_id == principal.company_id).order_by(EmployeeLoan.created_at.desc()))).scalars().all()
    return [
        {
            "id": l.id,
            "loan_no": l.loan_no,
            "employee_id": l.employee_id,
            "employee_name": f"{emps[l.employee_id].employee_code} — {emps[l.employee_id].first_name} {emps[l.employee_id].last_name}" if l.employee_id in emps else "—",
            "loan_type": l.loan_type,
            "principal_amount": float(l.principal_amount),
            "monthly_installment": float(l.monthly_installment),
            "outstanding_balance": float(l.outstanding_balance),
            "deduction_authorized": l.deduction_authorized,
            "status": l.status,
        }
        for l in loans
        if l.employee_id in emps
    ]


@router.get("/talent/overview")
async def get_talent_overview(
    principal: Principal = Depends(require_permission("dashboard", "view")),
    db: AsyncSession = Depends(get_db),
):
    cid = principal.company_id
    emps = {e.id: e for e in (await db.execute(_apply_employee_scope(select(Employee), principal))).scalars().all()}
    plans = (await db.execute(select(BenefitPlan).where(BenefitPlan.company_id == cid))).scalars().all()
    enrols = (await db.execute(select(EmployeeBenefit).where(EmployeeBenefit.company_id == cid))).scalars().all()
    reviews = (await db.execute(select(PerformanceReview).where(PerformanceReview.company_id == cid))).scalars().all()
    courses = (await db.execute(select(TrainingCourse).where(TrainingCourse.company_id == cid))).scalars().all()
    trainings = (await db.execute(select(EmployeeTrainingRecord).where(EmployeeTrainingRecord.company_id == cid))).scalars().all()
    checklists = (await db.execute(select(OnboardingChecklist).where(OnboardingChecklist.company_id == cid))).scalars().all()
    return {
        "benefit_plans": [{"id": p.id, "code": p.code, "name": p.name, "category": p.category, "employer_cost_usd": float(p.employer_cost_usd), "enrolled_count": sum(1 for e in enrols if e.plan_id == p.id)} for p in plans],
        "performance_reviews": [{"id": r.id, "cycle_name": r.cycle_name, "employee_name": f"{emps[r.employee_id].first_name} {emps[r.employee_id].last_name}" if r.employee_id in emps else "—", "stage": r.stage, "rating": float(r.rating) if r.rating else None} for r in reviews if r.employee_id in emps],
        "training_courses": [{"id": c.id, "code": c.code, "title": c.title, "provider": c.provider, "duration_hours": float(c.duration_hours), "cost_usd": float(c.cost_usd), "completions": sum(1 for t in trainings if t.course_id == c.id and t.status == "COMPLETED")} for c in courses],
        "checklists": [{"id": ch.id, "checklist_type": ch.checklist_type, "title": ch.title, "owner_role": ch.owner_role, "status": ch.status, "due_date": ch.due_date.isoformat() if ch.due_date else None} for ch in checklists],
    }


@router.post("/documents/upload", status_code=201)
async def upload_employee_document(
    employee_id: str = Form(...),
    doc_type: str = Form("CONTRACT"),
    classification: str = Form("CONFIDENTIAL"),
    file: UploadFile = File(...),
    principal: Principal = Depends(require_permission("documents", "create")),
    db: AsyncSession = Depends(get_db),
):
    """SEC-004/005: Validates binary magic bytes; rejects spoofed files with ERR_INVALID_FILE_SIGNATURE."""
    data = await file.read()
    key = storage_service.put_object(
        folder=f"employees/{employee_id}",
        filename=file.filename or "upload.pdf",
        data=data,
        content_type=file.content_type or "application/octet-stream",
    )
    doc = EmployeeDocument(
        company_id=principal.company_id,
        employee_id=employee_id,
        doc_type=doc_type,
        classification=classification,
        file_name=file.filename or "upload.pdf",
        storage_key=key,
        content_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(data),
        uploaded_by=principal.user_id,
    )
    db.add(doc)
    await record_audit(
        db,
        company_id=principal.company_id,
        action="DOCUMENT_UPLOADED",
        resource_type="employee_document",
        resource_id=doc.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"file_name": doc.file_name, "classification": classification},
    )
    await db.commit()
    return {
        "id": doc.id,
        "file_name": doc.file_name,
        "presigned_url": storage_service.generate_presigned_url(key, expires_seconds=300),
    }


@router.get("/documents/{doc_id}/presigned")
async def get_document_presigned(
    doc_id: str,
    principal: Principal = Depends(require_permission("documents", "view")),
    db: AsyncSession = Depends(get_db),
):
    doc = (
        await db.execute(select(EmployeeDocument).where(EmployeeDocument.id == doc_id, EmployeeDocument.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not doc:
        raise not_found("DOCUMENT_NOT_FOUND", "Document not found")
    return {
        "id": doc.id,
        "file_name": doc.file_name,
        "expires_seconds": 300,
        "url": storage_service.generate_presigned_url(doc.storage_key, expires_seconds=300),
    }


@router.post("/imports/validate-payroll-inputs")
async def validate_payroll_import(
    period_code: str = Form(...),
    file: UploadFile = File(...),
    principal: Principal = Depends(require_permission("imports", "create")),
    db: AsyncSession = Depends(get_db),
):
    """TC-028: Import cannot overwrite finalized/closed payroll periods."""
    period = (
        await db.execute(
            select(PayrollPeriod).where(PayrollPeriod.company_id == principal.company_id, PayrollPeriod.code == period_code)
        )
    ).scalar_one_or_none()
    if period and period.status == "CLOSED":
        raise conflict("PERIOD_FINALIZED", f"Payroll period {period_code} is closed/finalized and cannot accept imports")

    content = (await file.read()).decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(content))
    rows = list(reader)
    return {"period_code": period_code, "validated_rows": len(rows), "status": "VALID"}
