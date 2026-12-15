"""Payroll Processing, Statutory Rules, Payslips, Payment Batches & Double-Entry Journal API."""

import csv
import io
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, require_permission
from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.core.security import compute_canonical_hash, decrypt_field
from app.models.hr import Employee, EmployeeLoan
from app.models.iam import Company, Department, HolidayCalendar
from app.models.payroll import (
    EmployeeSalaryAssignment,
    PaymentBatch,
    PayrollAdjustment,
    PayrollComponent,
    PayrollItem,
    PayrollJournalEntry,
    PayrollPayment,
    PayrollPeriod,
    PayrollRun,
    PayrollRunEmployee,
    Payslip,
    StatutoryRuleVersion,
)
from app.models.time import OvertimeRecord, OvertimeRule
from app.services.audit_service import record_audit
from app.services.payroll_engine.engine import (
    AdjustmentEntryInput,
    EmployeePeriodInput,
    LoanInstallmentInput,
    OvertimeEntryInput,
    SalarySegmentInput,
    StatutoryRuleInput,
    calculate_employee_payroll,
)
from app.services.pdf_service import generate_payslip_pdf

router = APIRouter(prefix="/payroll", tags=["Payroll & Payments"])


class CreateRunRequest(BaseModel):
    payroll_period_id: str
    run_type: str = Field("REGULAR", pattern="^(REGULAR|SUPPLEMENTAL|OFF_CYCLE|REVERSAL)$")
    scope_key: str = "ALL"
    notes: str | None = None


class CreateStatutoryRuleRequest(BaseModel):
    code: str
    name: str
    rule_type: str = Field(..., pattern="^(EMPLOYEE_DEDUCTION|EMPLOYER_CONTRIB|TAX)$")
    calc_method: str = Field("FLAT", pattern="^(FLAT|BRACKETS|FIXED)$")
    rate_pct: Decimal = Decimal("0.0000")
    max_base: Decimal | None = None
    brackets_json: list[dict[str, Any]] | None = None
    deduct_codes_from_base: list[str] = Field(default_factory=list)
    effective_from: date
    verification_ref: str | None = None
    test_cases_passed: bool = False


class CreateAdjustmentRequest(BaseModel):
    employee_id: str
    origin_run_id: str | None = None
    target_run_id: str | None = None
    origin_period_code: str
    code: str
    label: str
    item_type: str = Field("EARNING", pattern="^(EARNING|DEDUCTION)$")
    amount: Decimal
    reason: str = Field(..., min_length=3)


class CreatePaymentBatchRequest(BaseModel):
    payroll_run_id: str
    bank_name: str = "ABA Bank Cambodia"


class PaymentStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(PAID|FAILED)$")
    failure_reason: str | None = None


@router.get("/periods")
async def list_periods(
    principal: Principal = Depends(require_permission("payroll", "view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(PayrollPeriod)
            .where(PayrollPeriod.company_id == principal.company_id)
            .order_by(PayrollPeriod.code.desc())
        )
    ).scalars().all()
    return [
        {
            "id": p.id,
            "code": p.code,
            "name": p.name,
            "start_date": p.start_date.isoformat(),
            "end_date": p.end_date.isoformat(),
            "pay_date": p.pay_date.isoformat(),
            "status": p.status,
        }
        for p in rows
    ]


@router.get("/components")
async def list_components(
    principal: Principal = Depends(require_permission("salary", "view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(PayrollComponent).where(PayrollComponent.company_id == principal.company_id).order_by(PayrollComponent.code)
        )
    ).scalars().all()
    return [
        {
            "id": c.id,
            "code": c.code,
            "name": c.name,
            "name_km": c.name_km,
            "component_type": c.component_type,
            "calc_method": c.calc_method,
            "proration_method": c.proration_method,
            "taxable": c.taxable,
            "version_no": c.version_no,
        }
        for c in rows
    ]


# --- STATUTORY RULES (BR-STA-001, BR-STA-002, TC-038) ---
@router.get("/statutory-rules")
async def list_statutory_rules(
    principal: Principal = Depends(require_permission("statutory", "view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(StatutoryRuleVersion)
            .where(StatutoryRuleVersion.company_id == principal.company_id)
            .order_by(StatutoryRuleVersion.code, StatutoryRuleVersion.version_no.desc())
        )
    ).scalars().all()
    return [
        {
            "id": r.id,
            "code": r.code,
            "name": r.name,
            "rule_type": r.rule_type,
            "calc_method": r.calc_method,
            "rate_pct": float(r.rate_pct),
            "max_base": float(r.max_base) if r.max_base else None,
            "brackets_json": r.brackets_json,
            "version_no": r.version_no,
            "effective_from": r.effective_from.isoformat(),
            "verification_ref": r.verification_ref,
            "test_cases_passed": r.test_cases_passed,
            "status": r.status,
        }
        for r in rows
    ]


@router.post("/statutory-rules", status_code=201)
async def create_statutory_rule(
    body: CreateStatutoryRuleRequest,
    principal: Principal = Depends(require_permission("statutory", "create")),
    db: AsyncSession = Depends(get_db),
):
    prev_versions = (
        await db.execute(
            select(StatutoryRuleVersion).where(
                StatutoryRuleVersion.company_id == principal.company_id,
                StatutoryRuleVersion.code == body.code,
            )
        )
    ).scalars().all()
    next_ver = max((v.version_no for v in prev_versions), default=0) + 1
    rule = StatutoryRuleVersion(
        company_id=principal.company_id,
        code=body.code,
        name=body.name,
        rule_type=body.rule_type,
        calc_method=body.calc_method,
        rate_pct=body.rate_pct,
        max_base=body.max_base,
        brackets_json=body.brackets_json,
        deduct_codes_from_base=body.deduct_codes_from_base,
        version_no=next_ver,
        effective_from=body.effective_from,
        verification_ref=body.verification_ref,
        test_cases_passed=body.test_cases_passed,
        status="DRAFT",
        created_by=principal.user_id,
    )
    db.add(rule)
    await db.commit()
    return {"id": rule.id, "code": rule.code, "version_no": rule.version_no, "status": rule.status}


@router.post("/statutory-rules/{rule_id}/activate")
async def activate_statutory_rule(
    rule_id: str,
    principal: Principal = Depends(require_permission("statutory", "approve")),
    db: AsyncSession = Depends(get_db),
):
    """BR-STA-002 & TC-038: Requires verification_ref, passed tests, and second-person approval."""
    rule = (
        await db.execute(
            select(StatutoryRuleVersion).where(
                StatutoryRuleVersion.id == rule_id,
                StatutoryRuleVersion.company_id == principal.company_id,
            )
        )
    ).scalar_one_or_none()
    if not rule:
        raise not_found("RULE_NOT_FOUND", "Statutory rule version not found")
    if not rule.verification_ref or not rule.test_cases_passed:
        raise bad_request(
            "VERIFICATION_REQUIRED",
            "Statutory rule activation requires a verification reference and passing test cases",
        )
    if rule.created_by == principal.user_id:
        raise forbidden("SOD_VIOLATION", "Separation of duties: statutory rule must be activated by a second approver")

    rule.status = "ACTIVE"
    rule.approved_by = principal.user_id
    await record_audit(
        db,
        company_id=principal.company_id,
        action="STATUTORY_RULE_ACTIVATED",
        resource_type="statutory_rule",
        resource_id=rule.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"code": rule.code, "version_no": rule.version_no, "verification_ref": rule.verification_ref},
    )
    await db.commit()
    return {"id": rule.id, "status": rule.status}


# --- PAYROLL RUNS ---
@router.get("/runs")
async def list_payroll_runs(
    principal: Principal = Depends(require_permission("payroll", "view")),
    db: AsyncSession = Depends(get_db),
):
    periods = {
        p.id: p
        for p in (await db.execute(select(PayrollPeriod).where(PayrollPeriod.company_id == principal.company_id))).scalars().all()
    }
    runs = (
        await db.execute(
            select(PayrollRun).where(PayrollRun.company_id == principal.company_id).order_by(PayrollRun.created_at.desc())
        )
    ).scalars().all()
    return [
        {
            "id": r.id,
            "run_no": r.run_no,
            "period_id": r.payroll_period_id,
            "period_code": periods[r.payroll_period_id].code if r.payroll_period_id in periods else "—",
            "period_name": periods[r.payroll_period_id].name if r.payroll_period_id in periods else "—",
            "run_type": r.run_type,
            "scope_key": r.scope_key,
            "currency": r.currency,
            "status": r.status,
            "payment_status": r.payment_status,
            "is_stale": r.is_stale,
            "employee_count": r.employee_count,
            "total_gross": float(r.total_gross),
            "total_deductions": float(r.total_deductions),
            "total_net": float(r.total_net),
            "total_employer_contrib": float(r.total_employer_contrib),
            "results_hash": r.results_hash,
            "finalized_at": r.finalized_at.isoformat() if r.finalized_at else None,
        }
        for r in runs
    ]


@router.post("/runs", status_code=201)
async def create_payroll_run(
    body: CreateRunRequest,
    principal: Principal = Depends(require_permission("payroll", "create")),
    db: AsyncSession = Depends(get_db),
):
    """BR-PAY-008 & TC-012: Only one active regular run per period and scope."""
    period = (
        await db.execute(
            select(PayrollPeriod).where(
                PayrollPeriod.id == body.payroll_period_id,
                PayrollPeriod.company_id == principal.company_id,
            )
        )
    ).scalar_one_or_none()
    if not period:
        raise not_found("PERIOD_NOT_FOUND", "Payroll period not found")

    if body.run_type == "REGULAR":
        dup = (
            await db.execute(
                select(PayrollRun).where(
                    PayrollRun.company_id == principal.company_id,
                    PayrollRun.payroll_period_id == period.id,
                    PayrollRun.scope_key == body.scope_key,
                    PayrollRun.run_type == "REGULAR",
                    PayrollRun.status != "CANCELLED",
                )
            )
        ).scalar_one_or_none()
        if dup:
            raise conflict("DUPLICATE_PAYROLL_RUN", f"A regular payroll run already exists for period {period.code}")

    existing_cnt = len(
        (await db.execute(select(PayrollRun).where(PayrollRun.payroll_period_id == period.id))).scalars().all()
    )
    run = PayrollRun(
        company_id=principal.company_id,
        payroll_period_id=period.id,
        run_no=f"PR-{period.code}-{existing_cnt + 1:03d}",
        run_type=body.run_type,
        scope_key=body.scope_key,
        status="DRAFT",
        payment_status="NOT_READY",
        preparer_id=principal.user_id,
        notes=body.notes,
    )
    db.add(run)
    await record_audit(
        db,
        company_id=principal.company_id,
        action="PAYROLL_RUN_CREATED",
        resource_type="payroll_run",
        resource_id=run.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"run_no": run.run_no, "period": period.code, "run_type": body.run_type},
    )
    await db.commit()
    return {"id": run.id, "run_no": run.run_no, "status": run.status}


@router.get("/runs/{run_id}")
async def get_payroll_run_detail(
    run_id: str,
    principal: Principal = Depends(require_permission("payroll", "view")),
    db: AsyncSession = Depends(get_db),
):
    run = (
        await db.execute(select(PayrollRun).where(PayrollRun.id == run_id, PayrollRun.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not run:
        raise not_found("RUN_NOT_FOUND", "Payroll run not found")

    emps = {e.id: e for e in (await db.execute(select(Employee).where(Employee.company_id == principal.company_id))).scalars().all()}
    depts = {d.id: d.name for d in (await db.execute(select(Department).where(Department.company_id == principal.company_id))).scalars().all()}
    pre_rows = (
        await db.execute(select(PayrollRunEmployee).where(PayrollRunEmployee.payroll_run_id == run.id))
    ).scalars().all()
    items = (await db.execute(select(PayrollItem).where(PayrollItem.payroll_run_id == run.id))).scalars().all()
    items_by_pre: dict[str, list[dict]] = {}
    for it in items:
        items_by_pre.setdefault(it.payroll_run_employee_id, []).append(
            {
                "code": it.code,
                "label": it.label,
                "item_type": it.item_type,
                "amount": float(it.amount),
                "rule_version_ref": it.rule_version_ref,
                "trace": it.trace_json,
            }
        )

    return {
        "id": run.id,
        "run_no": run.run_no,
        "status": run.status,
        "payment_status": run.payment_status,
        "employee_count": run.employee_count,
        "total_gross": float(run.total_gross),
        "total_deductions": float(run.total_deductions),
        "total_net": float(run.total_net),
        "total_employer_contrib": float(run.total_employer_contrib),
        "results_hash": run.results_hash,
        "employees": [
            {
                "id": r.id,
                "employee_id": r.employee_id,
                "employee_code": emps[r.employee_id].employee_code if r.employee_id in emps else "—",
                "employee_name": f"{emps[r.employee_id].first_name} {emps[r.employee_id].last_name}" if r.employee_id in emps else "—",
                "department": depts.get(r.department_id or "", "—"),
                "gross_pay": float(r.gross_pay),
                "total_deductions": float(r.total_deductions),
                "net_pay": float(r.net_pay),
                "employer_contributions": float(r.employer_contributions),
                "has_blocking_exception": r.has_blocking_exception,
                "exceptions": r.exceptions,
                "items": items_by_pre.get(r.id, []),
            }
            for r in pre_rows
        ],
    }


@router.post("/runs/{run_id}/calculate")
async def calculate_payroll_run(
    run_id: str,
    principal: Principal = Depends(require_permission("payroll", "execute")),
    db: AsyncSession = Depends(get_db),
):
    """BR-PAY-005 & BR-PAY-013: Calculate only in DRAFT or CALCULATED; uses pure Decimal engine."""
    run = (
        await db.execute(select(PayrollRun).where(PayrollRun.id == run_id, PayrollRun.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not run:
        raise not_found("RUN_NOT_FOUND", "Payroll run not found")
    if run.status == "FINALIZED":
        raise conflict("RUN_FINALIZED", "Finalized payroll runs are immutable and cannot be recalculated")
    if run.status not in {"DRAFT", "CALCULATED"}:
        raise bad_request("INVALID_RUN_STATE", f"Cannot calculate run in status {run.status}; reject to Calculated first")

    period = (await db.execute(select(PayrollPeriod).where(PayrollPeriod.id == run.payroll_period_id))).scalar_one()
    company = (await db.execute(select(Company).where(Company.id == principal.company_id))).scalar_one()
    hcal = (
        await db.execute(
            select(HolidayCalendar).where(
                HolidayCalendar.company_id == principal.company_id,
                HolidayCalendar.year == period.start_date.year,
                HolidayCalendar.is_approved == True,
            )
        )
    ).scalar_one_or_none()

    # Clear prior draft calculation lines
    await db.execute(delete(PayrollItem).where(PayrollItem.payroll_run_id == run.id))
    await db.execute(delete(PayrollRunEmployee).where(PayrollRunEmployee.payroll_run_id == run.id))
    await db.flush()

    active_rules = (
        await db.execute(
            select(StatutoryRuleVersion).where(
                StatutoryRuleVersion.company_id == principal.company_id,
                StatutoryRuleVersion.status == "ACTIVE",
                StatutoryRuleVersion.effective_from <= period.end_date,
            )
        )
    ).scalars().all()
    stat_inputs = [
        StatutoryRuleInput(
            code=r.code,
            name=r.name,
            rule_type=r.rule_type,
            calc_method=r.calc_method,
            rate_pct=r.rate_pct,
            min_base=r.min_base,
            max_base=r.max_base,
            brackets=r.brackets_json,
            deduct_codes_from_base=list(r.deduct_codes_from_base or []),
            version_ref=f"{r.code}-v{r.version_no}",
            status=r.status,
        )
        for r in active_rules
    ]
    ot_rules = {
        r.category: r
        for r in (
            await db.execute(
                select(OvertimeRule).where(OvertimeRule.company_id == principal.company_id, OvertimeRule.status == "ACTIVE")
            )
        ).scalars().all()
    }

    employees = (
        await db.execute(
            select(Employee).where(
                Employee.company_id == principal.company_id,
                Employee.payroll_hold == False,
                Employee.hire_date <= period.end_date,
            )
        )
    ).scalars().all()

    total_gross = Decimal("0.00")
    total_ded = Decimal("0.00")
    total_net = Decimal("0.00")
    total_ec = Decimal("0.00")
    emp_cnt = 0

    for emp in employees:
        if emp.last_working_date and emp.last_working_date < period.start_date:
            continue
        sal_rows = (
            await db.execute(
                select(EmployeeSalaryAssignment).where(
                    EmployeeSalaryAssignment.employee_id == emp.id,
                    EmployeeSalaryAssignment.status == "APPROVED",
                )
            )
        ).scalars().all()
        segments = [
            SalarySegmentInput(
                version_no=s.version_no,
                effective_from=s.effective_from,
                effective_to=s.effective_to,
                basic_salary=s.basic_salary,
                transport_allowance=s.transport_allowance,
                meal_allowance_daily=s.meal_allowance_daily,
                other_allowance=s.other_allowance,
            )
            for s in sal_rows
        ]
        ots = (
            await db.execute(
                select(OvertimeRecord).where(
                    OvertimeRecord.employee_id == emp.id,
                    OvertimeRecord.status == "APPROVED",
                    OvertimeRecord.work_date >= period.start_date,
                    OvertimeRecord.work_date <= period.end_date,
                )
            )
        ).scalars().all()
        ot_inputs = [
            OvertimeEntryInput(
                work_date=o.work_date,
                category=o.category,
                eligible_hours=o.eligible_hours,
                multiplier=ot_rules[o.category].multiplier if o.category in ot_rules else None,
                rule_version_ref=f"{ot_rules[o.category].code}-v{ot_rules[o.category].version_no}" if o.category in ot_rules else None,
            )
            for o in ots
        ]
        loans = (
            await db.execute(
                select(EmployeeLoan).where(
                    EmployeeLoan.employee_id == emp.id,
                    EmployeeLoan.status == "ACTIVE",
                )
            )
        ).scalars().all()
        loan_inputs = [
            LoanInstallmentInput(
                loan_no=ln.loan_no,
                installment_amount=ln.monthly_installment,
                outstanding_balance=ln.outstanding_balance,
                deduction_authorized=ln.deduction_authorized,
            )
            for ln in loans
        ]
        adjs = (
            await db.execute(
                select(PayrollAdjustment).where(
                    PayrollAdjustment.employee_id == emp.id,
                    PayrollAdjustment.status == "APPROVED",
                    (PayrollAdjustment.target_run_id == run.id) | (PayrollAdjustment.target_run_id.is_(None)),
                )
            )
        ).scalars().all()
        adj_inputs = [
            AdjustmentEntryInput(
                code=a.code,
                label=a.label,
                item_type=a.item_type,
                amount=a.amount,
                origin_period_code=a.origin_period_code,
            )
            for a in adjs
        ]

        res = calculate_employee_payroll(
            EmployeePeriodInput(
                employee_id=emp.id,
                employee_code=emp.employee_code,
                period_start=period.start_date,
                period_end=period.end_date,
                hire_date=emp.hire_date,
                last_working_date=emp.last_working_date,
                currency=emp.pay_currency,
                proration_method=company.default_proration_method,
                monthly_standard_hours=Decimal("208"),
                salary_segments=segments,
                days_worked=20,
                overtime_entries=ot_inputs,
                statutory_rules=stat_inputs,
                loan_installments=loan_inputs,
                adjustments=adj_inputs,
                has_active_bank_account=bool(emp.bank_account_encrypted),
                payment_method=emp.payment_method,
                has_holiday_calendar=(hcal is not None),
            )
        )

        pre = PayrollRunEmployee(
            company_id=principal.company_id,
            payroll_run_id=run.id,
            employee_id=emp.id,
            department_id=emp.department_id,
            branch_id=emp.branch_id,
            gross_pay=res.gross_pay,
            total_deductions=res.total_deductions,
            net_pay=res.net_pay,
            employer_contributions=res.employer_contributions,
            currency=res.currency,
            input_snapshot={"period": period.code, "engine_version": res.engine_version},
            exceptions=[{"code": e.code, "severity": e.severity, "message": e.message} for e in res.exceptions],
            has_blocking_exception=res.has_blocking_exception,
        )
        db.add(pre)
        await db.flush()

        for it in res.items:
            db.add(
                PayrollItem(
                    payroll_run_employee_id=pre.id,
                    payroll_run_id=run.id,
                    employee_id=emp.id,
                    code=it.code,
                    label=it.label,
                    label_km=it.label_km,
                    item_type=it.item_type,
                    amount=it.amount,
                    rule_version_ref=it.rule_version_ref,
                    origin_period_code=it.origin_period_code,
                    trace_json=it.trace,
                )
            )

        emp_cnt += 1
        total_gross += res.gross_pay
        total_ded += res.total_deductions
        total_net += res.net_pay
        total_ec += res.employer_contributions

    run.employee_count = emp_cnt
    run.total_gross = total_gross
    run.total_deductions = total_ded
    run.total_net = total_net
    run.total_employer_contrib = total_ec
    run.status = "CALCULATED"
    run.is_stale = False
    await db.commit()
    return {
        "id": run.id,
        "status": run.status,
        "employee_count": emp_cnt,
        "total_gross": float(total_gross),
        "total_deductions": float(total_ded),
        "total_net": float(total_net),
    }


@router.post("/runs/{run_id}/submit")
async def submit_payroll_run(
    run_id: str,
    principal: Principal = Depends(require_permission("payroll", "update")),
    db: AsyncSession = Depends(get_db),
):
    run = (
        await db.execute(select(PayrollRun).where(PayrollRun.id == run_id, PayrollRun.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not run:
        raise not_found("RUN_NOT_FOUND", "Payroll run not found")
    if run.status != "CALCULATED":
        raise bad_request("INVALID_RUN_STATE", "Only CALCULATED runs can be submitted for approval")
    if run.is_stale:
        raise conflict("RUN_STALE", "Payroll inputs changed after calculation; recalculate before submitting")

    blocking = (
        await db.execute(
            select(PayrollRunEmployee).where(
                PayrollRunEmployee.payroll_run_id == run.id,
                PayrollRunEmployee.has_blocking_exception == True,
            )
        )
    ).scalars().first()
    if blocking:
        raise bad_request("BLOCKING_EXCEPTIONS", "Resolve all blocking payroll exceptions before submitting")

    run.status = "SUBMITTED"
    run.submitter_id = principal.user_id
    await db.commit()
    return {"id": run.id, "status": run.status}


@router.post("/runs/{run_id}/approve")
async def approve_payroll_run(
    run_id: str,
    principal: Principal = Depends(require_permission("payroll", "approve")),
    db: AsyncSession = Depends(get_db),
):
    """BR-SEC-002 & TC-011: Approver cannot be the preparer."""
    run = (
        await db.execute(select(PayrollRun).where(PayrollRun.id == run_id, PayrollRun.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not run:
        raise not_found("RUN_NOT_FOUND", "Payroll run not found")
    if run.status != "SUBMITTED":
        raise bad_request("INVALID_RUN_STATE", "Only SUBMITTED runs can be approved")
    if run.preparer_id == principal.user_id:
        raise forbidden("SOD_VIOLATION", "Separation of duties: preparer cannot approve their own payroll run")

    approvers = list(run.approver_ids or [])
    if principal.user_id not in approvers:
        approvers.append(principal.user_id)
    run.approver_ids = approvers
    run.status = "APPROVED"
    await record_audit(
        db,
        company_id=principal.company_id,
        action="PAYROLL_RUN_APPROVED",
        resource_type="payroll_run",
        resource_id=run.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
    )
    await db.commit()
    return {"id": run.id, "status": run.status, "approver_ids": run.approver_ids}


@router.post("/runs/{run_id}/finalize")
async def finalize_payroll_run(
    run_id: str,
    principal: Principal = Depends(require_permission("payroll", "manage")),
    db: AsyncSession = Depends(get_db),
):
    """BR-PAY-005, BR-PAY-007, BR-PPM-001, TC-013: Finalize only if APPROVED & SoD; lock, hash, generate payslips & balanced journal."""
    run = (
        await db.execute(select(PayrollRun).where(PayrollRun.id == run_id, PayrollRun.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not run:
        raise not_found("RUN_NOT_FOUND", "Payroll run not found")
    if run.status != "APPROVED":
        raise bad_request("APPROVAL_REQUIRED", "Payroll run must be APPROVED before finalization")
    if run.preparer_id == principal.user_id:
        raise forbidden("SOD_VIOLATION", "Separation of duties: finalizer cannot be the preparer")

    period = (await db.execute(select(PayrollPeriod).where(PayrollPeriod.id == run.payroll_period_id))).scalar_one()
    pre_rows = (
        await db.execute(select(PayrollRunEmployee).where(PayrollRunEmployee.payroll_run_id == run.id))
    ).scalars().all()
    emps = {e.id: e for e in (await db.execute(select(Employee).where(Employee.company_id == principal.company_id))).scalars().all()}

    now = datetime.now(timezone.utc)
    run.status = "FINALIZED"
    run.payment_status = "PAYMENT_PENDING"
    run.finalizer_id = principal.user_id
    run.finalized_at = now
    run.results_hash = compute_canonical_hash(
        {
            "run_no": run.run_no,
            "gross": str(run.total_gross),
            "ded": str(run.total_deductions),
            "net": str(run.total_net),
            "count": run.employee_count,
        }
    )

    for pre in pre_rows:
        emp = emps.get(pre.employee_id)
        ecode = emp.employee_code if emp else pre.employee_id[:8]
        db.add(
            Payslip(
                company_id=principal.company_id,
                payroll_run_id=run.id,
                payroll_run_employee_id=pre.id,
                employee_id=pre.employee_id,
                payslip_no=f"PS-{period.code}-{ecode}",
                period_code=period.code,
                version_no=1,
                gross_pay=pre.gross_pay,
                total_deductions=pre.total_deductions,
                net_pay=pre.net_pay,
                currency=pre.currency,
                data_hash=compute_canonical_hash({"run": run.run_no, "emp": ecode, "net": str(pre.net_pay)}),
                published_at=now,
            )
        )

    # Balanced double-entry journal
    db.add_all([
        PayrollJournalEntry(
            company_id=principal.company_id, payroll_run_id=run.id, entry_no=f"JE-{period.code}-01",
            entry_date=period.end_date, account_code="6100", account_name="Salaries & Wages Expense",
            description=f"Gross Payroll {run.run_no}", debit=run.total_gross, credit=Decimal("0.00"),
        ),
        PayrollJournalEntry(
            company_id=principal.company_id, payroll_run_id=run.id, entry_no=f"JE-{period.code}-02",
            entry_date=period.end_date, account_code="6120", account_name="Employer Statutory Expense",
            description=f"Employer Contributions {run.run_no}", debit=run.total_employer_contrib, credit=Decimal("0.00"),
        ),
        PayrollJournalEntry(
            company_id=principal.company_id, payroll_run_id=run.id, entry_no=f"JE-{period.code}-03",
            entry_date=period.end_date, account_code="2110", account_name="Net Salaries Payable",
            description=f"Net Pay Payable {run.run_no}", debit=Decimal("0.00"), credit=run.total_net,
        ),
        PayrollJournalEntry(
            company_id=principal.company_id, payroll_run_id=run.id, entry_no=f"JE-{period.code}-04",
            entry_date=period.end_date, account_code="2120", account_name="Tax & Statutory Payables",
            description=f"Statutory Payables {run.run_no}", debit=Decimal("0.00"), credit=run.total_deductions + run.total_employer_contrib,
        ),
    ])

    await record_audit(
        db,
        company_id=principal.company_id,
        action="PAYROLL_RUN_FINALIZED",
        resource_type="payroll_run",
        resource_id=run.id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"run_no": run.run_no, "results_hash": run.results_hash, "total_net": float(run.total_net)},
    )
    await db.commit()
    return {"id": run.id, "status": run.status, "payment_status": run.payment_status, "results_hash": run.results_hash}


@router.post("/adjustments", status_code=201)
async def create_payroll_adjustment(
    body: CreateAdjustmentRequest,
    principal: Principal = Depends(require_permission("payroll", "create")),
    db: AsyncSession = Depends(get_db),
):
    """BR-PAY-006 & TC-015: Controlled post-finalization correction linked to origin period."""
    adj = PayrollAdjustment(
        company_id=principal.company_id,
        employee_id=body.employee_id,
        origin_run_id=body.origin_run_id,
        target_run_id=body.target_run_id,
        origin_period_code=body.origin_period_code,
        code=body.code,
        label=body.label,
        item_type=body.item_type,
        amount=body.amount,
        reason=body.reason,
        status="APPROVED",
        created_by=principal.user_id,
    )
    db.add(adj)
    await db.commit()
    return {"id": adj.id, "status": adj.status}


# --- PAYSLIPS ---
@router.get("/payslips")
async def list_payslips(
    principal: Principal = Depends(require_permission("payslips", "view")),
    db: AsyncSession = Depends(get_db),
):
    emps = {e.id: e for e in (await db.execute(select(Employee).where(Employee.company_id == principal.company_id))).scalars().all()}
    stmt = select(Payslip).where(Payslip.company_id == principal.company_id)
    if principal.role_code == "EMPL" and principal.employee_id:
        stmt = stmt.where(Payslip.employee_id == principal.employee_id)
    rows = (await db.execute(stmt.order_by(Payslip.period_code.desc(), Payslip.payslip_no).limit(100))).scalars().all()
    return [
        {
            "id": p.id,
            "payslip_no": p.payslip_no,
            "period_code": p.period_code,
            "employee_id": p.employee_id,
            "employee_name": f"{emps[p.employee_id].employee_code} — {emps[p.employee_id].first_name} {emps[p.employee_id].last_name}" if p.employee_id in emps else "—",
            "version_no": p.version_no,
            "is_reissued": p.is_reissued,
            "gross_pay": float(p.gross_pay),
            "total_deductions": float(p.total_deductions),
            "net_pay": float(p.net_pay),
            "currency": p.currency,
        }
        for p in rows
    ]


@router.get("/payslips/{payslip_id}/pdf")
async def download_payslip_pdf(
    payslip_id: str,
    locale: str = Query("en", pattern="^(en|km|zh)$"),
    principal: Principal = Depends(require_permission("payslips", "view")),
    db: AsyncSession = Depends(get_db),
):
    ps = (
        await db.execute(select(Payslip).where(Payslip.id == payslip_id, Payslip.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not ps:
        raise not_found("PAYSLIP_NOT_FOUND", "Payslip not found")
    if principal.role_code == "EMPL" and ps.employee_id != principal.employee_id:
        raise not_found("PAYSLIP_NOT_FOUND", "Payslip not found")

    emp = (await db.execute(select(Employee).where(Employee.id == ps.employee_id))).scalar_one()
    comp = (await db.execute(select(Company).where(Company.id == principal.company_id))).scalar_one()
    dept = (await db.execute(select(Department).where(Department.id == emp.department_id))).scalar_one_or_none() if emp.department_id else None
    items = (
        await db.execute(select(PayrollItem).where(PayrollItem.payroll_run_employee_id == ps.payroll_run_employee_id))
    ).scalars().all()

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


# --- PAYMENT BATCHES & RECONCILIATION (BR-PPM-001..004) ---
@router.get("/payment-batches")
async def list_payment_batches(
    principal: Principal = Depends(require_permission("payments", "view")),
    db: AsyncSession = Depends(get_db),
):
    batches = (
        await db.execute(
            select(PaymentBatch).where(PaymentBatch.company_id == principal.company_id).order_by(PaymentBatch.created_at.desc())
        )
    ).scalars().all()
    return [
        {
            "id": b.id,
            "batch_no": b.batch_no,
            "payroll_run_id": b.payroll_run_id,
            "bank_name": b.bank_name,
            "total_amount": float(b.total_amount),
            "employee_count": b.employee_count,
            "currency": b.currency,
            "status": b.status,
            "file_hash": b.file_hash,
        }
        for b in batches
    ]


@router.post("/payment-batches", status_code=201)
async def create_payment_batch(
    body: CreatePaymentBatchRequest,
    principal: Principal = Depends(require_permission("payments", "create")),
    db: AsyncSession = Depends(get_db),
):
    """BR-PPM-002: Payment batches are created from FINALIZED runs only."""
    run = (
        await db.execute(select(PayrollRun).where(PayrollRun.id == body.payroll_run_id, PayrollRun.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not run:
        raise not_found("RUN_NOT_FOUND", "Payroll run not found")
    if run.status != "FINALIZED":
        raise bad_request("RUN_NOT_FINALIZED", "Payment batches can only be created from FINALIZED payroll runs")

    pre_rows = (
        await db.execute(select(PayrollRunEmployee).where(PayrollRunEmployee.payroll_run_id == run.id))
    ).scalars().all()
    batch_no = f"PB-{run.run_no.replace('PR-', '')}"
    batch = PaymentBatch(
        company_id=principal.company_id,
        payroll_run_id=run.id,
        batch_no=batch_no,
        bank_name=body.bank_name,
        total_amount=run.total_net,
        employee_count=len(pre_rows),
        currency=run.currency,
        status="DRAFT",
        preparer_id=principal.user_id,
    )
    db.add(batch)
    await db.flush()
    for pre in pre_rows:
        db.add(
            PayrollPayment(
                company_id=principal.company_id,
                payment_batch_id=batch.id,
                payroll_run_id=run.id,
                employee_id=pre.employee_id,
                amount=pre.net_pay,
                currency=pre.currency,
                status="PENDING",
            )
        )
    await db.commit()
    return {"id": batch.id, "batch_no": batch.batch_no, "total_amount": float(batch.total_amount), "status": batch.status}


@router.get("/payment-batches/{batch_id}/export-csv")
async def export_payment_batch_csv(
    batch_id: str,
    principal: Principal = Depends(require_permission("payments", "export")),
    db: AsyncSession = Depends(get_db),
):
    batch = (
        await db.execute(select(PaymentBatch).where(PaymentBatch.id == batch_id, PaymentBatch.company_id == principal.company_id))
    ).scalar_one_or_none()
    if not batch:
        raise not_found("BATCH_NOT_FOUND", "Payment batch not found")

    pays = (await db.execute(select(PayrollPayment).where(PayrollPayment.payment_batch_id == batch.id))).scalars().all()
    emps = {e.id: e for e in (await db.execute(select(Employee).where(Employee.company_id == principal.company_id))).scalars().all()}

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Employee Code", "Beneficiary Name", "Bank Name", "Account Number", "Amount", "Currency", "Reference"])
    for p in pays:
        e = emps.get(p.employee_id)
        acct = decrypt_field(e.bank_account_encrypted) if e else ""
        writer.writerow([
            e.employee_code if e else p.employee_id,
            e.bank_account_name or f"{e.first_name} {e.last_name}" if e else "",
            e.bank_name if e else batch.bank_name,
            acct or "",
            f"{p.amount:.2f}",
            p.currency,
            batch.batch_no,
        ])
    csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
    batch.status = "EXPORTED"
    batch.file_hash = compute_canonical_hash(buf.getvalue())
    await db.commit()
    return Response(
        content=csv_bytes,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{batch.batch_no}.csv"'},
    )


# --- DOUBLE-ENTRY PAYROLL JOURNAL ---
@router.get("/journal")
async def get_payroll_journal(
    principal: Principal = Depends(require_permission("payroll", "view")),
    db: AsyncSession = Depends(get_db),
):
    entries = (
        await db.execute(
            select(PayrollJournalEntry)
            .where(PayrollJournalEntry.company_id == principal.company_id)
            .order_by(PayrollJournalEntry.entry_date.desc(), PayrollJournalEntry.entry_no.asc())
            .limit(120)
        )
    ).scalars().all()
    total_debit = sum((e.debit for e in entries), Decimal("0.00"))
    total_credit = sum((e.credit for e in entries), Decimal("0.00"))
    return {
        "balanced": total_debit == total_credit,
        "total_debit": float(total_debit),
        "total_credit": float(total_credit),
        "difference": float(total_debit - total_credit),
        "entries": [
            {
                "id": e.id,
                "entry_no": e.entry_no,
                "entry_date": e.entry_date.isoformat(),
                "account_code": e.account_code,
                "account_name": e.account_name,
                "description": e.description,
                "debit": float(e.debit),
                "credit": float(e.credit),
                "currency": e.currency,
            }
            for e in entries
        ],
    }
