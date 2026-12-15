from decimal import Decimal
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, require_permission
from app.models.hr import Employee, EmployeeLoan, JobVacancy
from app.models.iam import Department
from app.models.payroll import PaymentBatch, PayrollPeriod, PayrollRun, PayrollRunEmployee
from app.models.time import AttendanceCorrection, LeaveRequest, OvertimeRecord

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
async def get_dashboard_summary(
    period: str = Query("YTD", pattern="^(TODAY|7D|MTD|YTD)$"),
    branch_id: str | None = None,
    principal: Principal = Depends(require_permission("dashboard", "view")),
    db: AsyncSession = Depends(get_db),
):
    cid = principal.company_id
    emp_q = select(Employee).where(Employee.company_id == cid)
    if branch_id:
        emp_q = emp_q.where(Employee.branch_id == branch_id)
    elif principal.data_scope == "BRANCH" and principal.branch_id:
        emp_q = emp_q.where(Employee.branch_id == principal.branch_id)
    elif principal.data_scope == "DEPARTMENT" and principal.department_id:
        emp_q = emp_q.where(Employee.department_id == principal.department_id)

    emps = (await db.execute(emp_q)).scalars().all()
    active_emps = [e for e in emps if e.status in {"ACTIVE", "PROBATION", "ON_LEAVE"}]
    probation_count = sum(1 for e in emps if e.status == "PROBATION")

    # Payroll runs trend (last 12 months)
    runs = (
        await db.execute(
            select(PayrollRun)
            .where(PayrollRun.company_id == cid, PayrollRun.status != "CANCELLED")
            .order_by(PayrollRun.run_no.asc())
        )
    ).scalars().all()
    periods = {
        p.id: p
        for p in (await db.execute(select(PayrollPeriod).where(PayrollPeriod.company_id == cid))).scalars().all()
    }

    trend_runs = runs[-12:]
    if period == "MTD":
        trend_runs = runs[-3:]
    elif period == "7D":
        trend_runs = runs[-2:]
    elif period == "TODAY":
        trend_runs = runs[-1:]

    latest_run = runs[-1] if runs else None
    can_payroll = principal.can_view_salary()

    trend_series = [
        {
            "period": periods[r.payroll_period_id].code if r.payroll_period_id in periods else r.run_no,
            "gross": float(r.total_gross) if can_payroll else 0.0,
            "net": float(r.total_net) if can_payroll else 0.0,
            "employer_cost": float(r.total_gross + r.total_employer_contrib) if can_payroll else 0.0,
            "headcount": r.employee_count,
        }
        for r in trend_runs
    ]

    # Department mix for Recharts Donut
    depts = {d.id: d.name for d in (await db.execute(select(Department).where(Department.company_id == cid))).scalars().all()}
    dept_mix: list[dict] = []
    if latest_run and can_payroll:
        pre_rows = (
            await db.execute(select(PayrollRunEmployee).where(PayrollRunEmployee.payroll_run_id == latest_run.id))
        ).scalars().all()
        by_dept: dict[str, Decimal] = {}
        for r in pre_rows:
            dname = depts.get(r.department_id or "", "Other")
            by_dept[dname] = by_dept.get(dname, Decimal("0.00")) + r.gross_pay
        dept_mix = [{"name": k, "value": float(v)} for k, v in sorted(by_dept.items(), key=lambda x: x[1], reverse=True)]
    else:
        by_dept_cnt: dict[str, int] = {}
        for e in active_emps:
            dname = depts.get(e.department_id or "", "Other")
            by_dept_cnt[dname] = by_dept_cnt.get(dname, 0) + 1
        dept_mix = [{"name": k, "value": v} for k, v in sorted(by_dept_cnt.items(), key=lambda x: x[1], reverse=True)]

    pending_leave = (
        await db.execute(select(func.count(LeaveRequest.id)).where(LeaveRequest.company_id == cid, LeaveRequest.status == "PENDING"))
    ).scalar() or 0
    pending_ot = (
        await db.execute(select(func.count(OvertimeRecord.id)).where(OvertimeRecord.company_id == cid, OvertimeRecord.status == "PENDING"))
    ).scalar() or 0
    pending_att = (
        await db.execute(select(func.count(AttendanceCorrection.id)).where(AttendanceCorrection.company_id == cid, AttendanceCorrection.status == "PENDING"))
    ).scalar() or 0
    open_vacancies = (
        await db.execute(select(func.count(JobVacancy.id)).where(JobVacancy.company_id == cid, JobVacancy.status == "OPEN"))
    ).scalar() or 0
    active_loans = (
        await db.execute(select(func.count(EmployeeLoan.id)).where(EmployeeLoan.company_id == cid, EmployeeLoan.status == "ACTIVE"))
    ).scalar() or 0
    pending_batches = (
        await db.execute(select(func.count(PaymentBatch.id)).where(PaymentBatch.company_id == cid, PaymentBatch.status.in_(["DRAFT", "APPROVED"])))
    ).scalar() or 0

    return {
        "period": period,
        "can_view_payroll": can_payroll,
        "kpis": {
            "active_headcount": len(active_emps),
            "probation_count": probation_count,
            "latest_gross_usd": float(latest_run.total_gross) if (latest_run and can_payroll) else None,
            "latest_net_usd": float(latest_run.total_net) if (latest_run and can_payroll) else None,
            "latest_employer_cost_usd": float(latest_run.total_gross + latest_run.total_employer_contrib) if (latest_run and can_payroll) else None,
            "pending_approvals": pending_leave + pending_ot + pending_att,
            "open_vacancies": open_vacancies,
            "active_loans": active_loans,
        },
        "queues": [
            {"label": "Pending Leave Requests", "count": pending_leave, "link": "/leave"},
            {"label": "Pending Overtime Approvals", "count": pending_ot, "link": "/overtime"},
            {"label": "Attendance Corrections", "count": pending_att, "link": "/attendance"},
            {"label": "Payment Batches Awaiting Release", "count": pending_batches, "link": "/payments"},
        ],
        "trend": trend_series,
        "department_mix": dept_mix,
        "recent_runs": [
            {
                "id": r.id,
                "run_no": r.run_no,
                "period_code": periods[r.payroll_period_id].code if r.payroll_period_id in periods else "—",
                "status": r.status,
                "payment_status": r.payment_status,
                "employee_count": r.employee_count,
                "total_gross": float(r.total_gross) if can_payroll else None,
                "total_net": float(r.total_net) if can_payroll else None,
            }
            for r in reversed(runs[-6:])
        ],
    }
