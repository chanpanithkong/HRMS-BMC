"""Employee Self-Service (ESS) endpoints — strictly scoped to own employee record (BR-SEC-004, BR-PSL-001)."""

from datetime import date, datetime, timezone
from decimal import Decimal
import uuid

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_principal
from app.core.exceptions import bad_request, not_found
from app.core.security import decrypt_field, encrypt_field, mask_sensitive
from app.models.hr import BankChangeRequest, Employee, EmploymentContract
from app.models.iam import Branch, Company, Department, Position
from app.models.payroll import PayrollItem, Payslip
from app.models.time import (
    AttendanceCorrection,
    AttendanceEvent,
    AttendanceRecord,
    LeavePolicy,
    LeaveRequest,
    LeaveTransaction,
)
from app.services.audit_service import record_audit
from app.services.pdf_service import generate_payslip_pdf

router = APIRouter(prefix="/ess", tags=["Employee Self-Service"])


class EssLeaveCreate(BaseModel):
    policy_id: str
    start_date: date
    end_date: date
    reason: str = Field(..., min_length=3)


class EssClockRequest(BaseModel):
    event_type: str = Field(..., pattern="^(CHECK_IN|CHECK_OUT)$")


class EssCorrectionCreate(BaseModel):
    attendance_record_id: str
    requested_check_in: datetime | None = None
    requested_check_out: datetime | None = None
    reason: str = Field(..., min_length=3)


class EssBankChangeCreate(BaseModel):
    new_bank_name: str = Field(..., min_length=2)
    new_account_name: str = Field(..., min_length=2)
    new_account_number: str = Field(..., min_length=6)


async def _require_employee(db: AsyncSession, principal: Principal) -> Employee:
    if not principal.employee_id:
        raise not_found("EMPLOYEE_NOT_LINKED", "No employee profile linked to this account")
    emp = (await db.execute(select(Employee).where(Employee.id == principal.employee_id))).scalar_one_or_none()
    if not emp:
        raise not_found("EMPLOYEE_NOT_FOUND", "Employee record not found")
    return emp


@router.get("/dashboard")
async def ess_dashboard(principal: Principal = Depends(get_current_principal), db: AsyncSession = Depends(get_db)):
    emp = await _require_employee(db, principal)
    dept = (await db.execute(select(Department).where(Department.id == emp.department_id))).scalar_one_or_none() if emp.department_id else None
    branch = (await db.execute(select(Branch).where(Branch.id == emp.branch_id))).scalar_one_or_none() if emp.branch_id else None
    pos = (await db.execute(select(Position).where(Position.id == emp.position_id))).scalar_one_or_none() if emp.position_id else None

    policies = (await db.execute(select(LeavePolicy).where(LeavePolicy.company_id == emp.company_id, LeavePolicy.is_active == True))).scalars().all()
    txns = (await db.execute(select(LeaveTransaction).where(LeaveTransaction.employee_id == emp.id))).scalars().all()
    balances = []
    for p in policies:
        bal = sum((t.days_delta for t in txns if t.policy_id == p.id), Decimal("0.00"))
        balances.append({"policy_id": p.id, "code": p.code, "name": p.name, "name_km": p.name_km, "balance_days": float(bal), "is_paid": p.is_paid})

    payslips = (
        await db.execute(select(Payslip).where(Payslip.employee_id == emp.id).order_by(Payslip.period_code.desc()).limit(6))
    ).scalars().all()
    leave_reqs = (
        await db.execute(select(LeaveRequest).where(LeaveRequest.employee_id == emp.id).order_by(LeaveRequest.created_at.desc()).limit(10))
    ).scalars().all()
    att_recs = (
        await db.execute(
            select(AttendanceRecord)
            .where(AttendanceRecord.employee_id == emp.id, AttendanceRecord.is_current == True)
            .order_by(AttendanceRecord.work_date.desc())
            .limit(10)
        )
    ).scalars().all()
    contracts = (
        await db.execute(select(EmploymentContract).where(EmploymentContract.employee_id == emp.id).order_by(EmploymentContract.version_no.desc()))
    ).scalars().all()

    return {
        "employee": {
            "id": emp.id,
            "employee_code": emp.employee_code,
            "full_name": f"{emp.first_name} {emp.last_name}",
            "full_name_km": emp.full_name_km,
            "work_email": emp.work_email,
            "work_phone": emp.work_phone,
            "department": dept.name if dept else "—",
            "branch": branch.name if branch else "—",
            "position": pos.title if pos else "—",
            "status": emp.status,
            "hire_date": emp.hire_date.isoformat(),
            "bank_name": emp.bank_name,
            "bank_account_masked": mask_sensitive(decrypt_field(emp.bank_account_encrypted)),
        },
        "leave_balances": balances,
        "recent_payslips": [
            {
                "id": ps.id,
                "payslip_no": ps.payslip_no,
                "period_code": ps.period_code,
                "version_no": ps.version_no,
                "is_reissued": ps.is_reissued,
                "gross_pay": float(ps.gross_pay),
                "total_deductions": float(ps.total_deductions),
                "net_pay": float(ps.net_pay),
                "currency": ps.currency,
            }
            for ps in payslips
        ],
        "leave_requests": [
            {
                "id": lr.id,
                "policy_id": lr.policy_id,
                "start_date": lr.start_date.isoformat(),
                "end_date": lr.end_date.isoformat(),
                "days_count": float(lr.days_count),
                "reason": lr.reason,
                "status": lr.status,
            }
            for lr in leave_reqs
        ],
        "attendance": [
            {
                "id": ar.id,
                "work_date": ar.work_date.isoformat(),
                "check_in": ar.check_in.isoformat() if ar.check_in else None,
                "check_out": ar.check_out.isoformat() if ar.check_out else None,
                "worked_minutes": ar.worked_minutes,
                "late_minutes": ar.late_minutes,
                "status": ar.status,
            }
            for ar in att_recs
        ],
        "contracts": [
            {
                "id": c.id,
                "contract_no": c.contract_no,
                "contract_type": c.contract_type,
                "start_date": c.start_date.isoformat(),
                "end_date": c.end_date.isoformat() if c.end_date else None,
                "status": c.status,
            }
            for c in contracts
        ],
    }


@router.post("/attendance/clock", status_code=201)
async def ess_clock(
    body: EssClockRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    emp = await _require_employee(db, principal)
    now = datetime.now(timezone.utc)
    today = now.date()

    ev = AttendanceEvent(
        company_id=emp.company_id,
        employee_id=emp.id,
        source="ESS_WEB",
        source_event_id=f"ESS-{emp.id}-{uuid.uuid4().hex[:10]}",
        event_type=body.event_type,
        event_time=now,
    )
    db.add(ev)

    rec = (
        await db.execute(
            select(AttendanceRecord).where(
                AttendanceRecord.employee_id == emp.id,
                AttendanceRecord.work_date == today,
                AttendanceRecord.is_current == True,
            )
        )
    ).scalar_one_or_none()
    if not rec:
        rec = AttendanceRecord(
            company_id=emp.company_id,
            employee_id=emp.id,
            work_date=today,
            check_in=now if body.event_type == "CHECK_IN" else None,
            check_out=now if body.event_type == "CHECK_OUT" else None,
            status="PRESENT" if body.event_type == "CHECK_IN" else "INCOMPLETE",
        )
        db.add(rec)
    else:
        if body.event_type == "CHECK_IN" and not rec.check_in:
            rec.check_in = now
        elif body.event_type == "CHECK_OUT":
            rec.check_out = now
            if rec.check_in:
                rec.worked_minutes = max(int((now - rec.check_in).total_seconds() // 60), 0)
                rec.status = "PRESENT"

    await db.commit()
    return {"ok": True, "work_date": today.isoformat(), "event_type": body.event_type, "timestamp": now.isoformat()}


@router.post("/leave-requests", status_code=201)
async def ess_create_leave(
    body: EssLeaveCreate,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    emp = await _require_employee(db, principal)
    if body.end_date < body.start_date:
        raise bad_request("INVALID_DATE_RANGE", "End date cannot precede start date")
    policy = (await db.execute(select(LeavePolicy).where(LeavePolicy.id == body.policy_id))).scalar_one_or_none()
    if not policy:
        raise not_found("POLICY_NOT_FOUND", "Leave policy not found")

    # Calculate duration excluding weekends for WORKING_DAYS
    days = 0
    cur = body.start_date
    while cur <= body.end_date:
        if policy.count_mode == "CALENDAR_DAYS" or cur.weekday() < 5:
            days += 1
        cur = date.fromordinal(cur.toordinal() + 1)
    days_dec = Decimal(days)

    if not policy.allow_negative_balance:
        txns = (
            await db.execute(
                select(LeaveTransaction).where(LeaveTransaction.employee_id == emp.id, LeaveTransaction.policy_id == policy.id)
            )
        ).scalars().all()
        bal = sum((t.days_delta for t in txns), Decimal("0.00"))
        if days_dec > bal:
            raise bad_request("INSUFFICIENT_LEAVE_BALANCE", f"Requested {days_dec} days exceeds available balance ({bal} days)")

    lr = LeaveRequest(
        company_id=emp.company_id,
        employee_id=emp.id,
        policy_id=policy.id,
        requested_by=principal.user_id,
        start_date=body.start_date,
        end_date=body.end_date,
        days_count=days_dec,
        reason=body.reason,
        status="PENDING",
    )
    db.add(lr)
    await db.commit()
    return {"id": lr.id, "days_count": float(lr.days_count), "status": lr.status}


@router.post("/bank-change-requests", status_code=201)
async def ess_request_bank_change(
    body: EssBankChangeCreate,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    """BR-SEC-003 & TC-037: Bank details change requires second-person approval."""
    emp = await _require_employee(db, principal)
    req = BankChangeRequest(
        company_id=emp.company_id,
        employee_id=emp.id,
        requested_by=principal.user_id,
        new_bank_name=body.new_bank_name.strip(),
        new_account_name=body.new_account_name.strip(),
        new_account_encrypted=encrypt_field(body.new_account_number.strip()) or "",
        status="PENDING",
        near_payment_alert=(date.today().day >= 23),
    )
    db.add(req)
    await record_audit(
        db,
        company_id=emp.company_id,
        action="BANK_CHANGE_REQUESTED",
        resource_type="employee",
        resource_id=emp.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        severity="WARNING" if req.near_payment_alert else "INFO",
        after_data={"new_bank_name": req.new_bank_name, "near_payment_alert": req.near_payment_alert},
    )
    await db.commit()
    return {"id": req.id, "status": req.status, "near_payment_alert": req.near_payment_alert}


@router.get("/payslips/{payslip_id}/pdf")
async def ess_download_payslip_pdf(
    payslip_id: str,
    locale: str = Query("en", pattern="^(en|km|zh)$"),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    """BR-PSL-001 & TC-016: Employees may only download their own payslips; 404 on others."""
    emp = await _require_employee(db, principal)
    ps = (
        await db.execute(select(Payslip).where(Payslip.id == payslip_id, Payslip.employee_id == emp.id))
    ).scalar_one_or_none()
    if not ps:
        raise not_found("PAYSLIP_NOT_FOUND", "Payslip not found")

    comp = (await db.execute(select(Company).where(Company.id == emp.company_id))).scalar_one()
    dept = (await db.execute(select(Department).where(Department.id == emp.department_id))).scalar_one_or_none() if emp.department_id else None
    items = (
        await db.execute(select(PayrollItem).where(PayrollItem.payroll_run_employee_id == ps.payroll_run_employee_id))
    ).scalars().all()

    await record_audit(
        db,
        company_id=emp.company_id,
        action="RESTRICTED_PAYSLIP_DOWNLOAD",
        resource_type="payslip",
        resource_id=ps.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
    )
    await db.commit()

    pdf_bytes = generate_payslip_pdf(
        company_name=comp.name,
        employee_name=f"{emp.first_name} {emp.last_name}",
        employee_code=emp.employee_code,
        department_name=dept.name if dept else "—",
        period_code=ps.period_code,
        payslip_no=ps.payslip_no,
        version_no=ps.version_no,
        is_reissued=ps.is_reissued,
        currency=ps.currency,
        gross_pay=ps.gross_pay,
        total_deductions=ps.total_deductions,
        net_pay=ps.net_pay,
        employer_contrib=sum((i.amount for i in items if i.item_type == "EMPLOYER_CONTRIB"), Decimal("0.00")),
        items=[{"code": i.code, "label": i.label, "label_km": i.label_km, "item_type": i.item_type, "amount": i.amount} for i in items],
        locale=locale,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{ps.payslip_no}-{locale}.pdf"'},
    )
