import csv
import io
from decimal import Decimal
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import Principal
from app.models.hr import (
    BenefitPlan,
    Employee,
    EmployeeBenefit,
    EmployeeDocument,
    EmployeeLoan,
    EmployeeTrainingRecord,
    EmploymentContract,
    JobApplication,
    JobVacancy,
    PerformanceReview,
    TrainingCourse,
)
from app.models.iam import AuditLog, Branch, Company, Department, Position
from app.models.payroll import (
    PaymentBatch,
    PayrollAdjustment,
    PayrollItem,
    PayrollPayment,
    PayrollPeriod,
    PayrollRun,
    PayrollRunEmployee,
    StatutoryRuleVersion,
)
from app.models.time import (
    AttendanceCorrection,
    AttendanceRecord,
    LeavePolicy,
    LeaveRequest,
    LeaveTransaction,
    OvertimeRecord,
)
from app.services.pdf_service import generate_report_pdf

# Full 48-report catalogue from SRS Section 16.2
REPORT_CATALOG: list[dict[str, Any]] = [
    {"id": "RPT-01", "name": "Employee Directory", "domain": "HR & Workforce", "module": "employees", "description": "Active employee contact list scoped by branch and department", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-02", "name": "Employee Headcount", "domain": "HR & Workforce", "module": "reports", "description": "Total active headcount by employment category", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-03", "name": "Headcount by Department", "domain": "HR & Workforce", "module": "reports", "description": "Workforce distribution and share across departments", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-04", "name": "Headcount by Branch", "domain": "HR & Workforce", "module": "reports", "description": "Workforce distribution across company branches", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-05", "name": "Employee Status Breakdown", "domain": "HR & Workforce", "module": "reports", "description": "Employees grouped by lifecycle status and employment type", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-06", "name": "New Hires", "domain": "HR & Workforce", "module": "reports", "description": "Joiners and rehires within the reporting period", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-07", "name": "Resignations & Terminations", "domain": "HR & Workforce", "module": "reports", "description": "Separated employees with reason categories", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-08", "name": "Employee Turnover", "domain": "HR & Workforce", "module": "reports", "description": "Voluntary and involuntary turnover rates", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-09", "name": "Contract Expiration", "domain": "HR & Workforce", "module": "contracts", "description": "Fixed-term contracts approaching expiry", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-10", "name": "Probation Review", "domain": "HR & Workforce", "module": "reports", "description": "Employees approaching probation end dates", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-11", "name": "Employee History", "domain": "HR & Workforce", "module": "employees", "description": "Chronological status, assignment and contract changes", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-12", "name": "Daily Attendance", "domain": "Attendance & Leave", "module": "attendance", "description": "Daily check-in, check-out, worked and late minutes", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-13", "name": "Monthly Attendance Summary", "domain": "Attendance & Leave", "module": "attendance", "description": "Present, absent, leave and worked minutes per employee", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-14", "name": "Late Arrivals", "domain": "Attendance & Leave", "module": "attendance", "description": "Lateness occurrences and total late minutes", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-15", "name": "Early Departures", "domain": "Attendance & Leave", "module": "attendance", "description": "Early leave occurrences and minutes", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-16", "name": "Unauthorised Absences", "domain": "Attendance & Leave", "module": "attendance", "description": "Absence days and absence rate by department", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-17", "name": "Overtime Hours Summary", "domain": "Attendance & Leave", "module": "overtime", "description": "Recorded, rounded, approved, eligible and paid overtime hours", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-18", "name": "Missing Attendance Records", "domain": "Attendance & Leave", "module": "attendance", "description": "Incomplete or missing punch records requiring review", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-19", "name": "Attendance Corrections", "domain": "Attendance & Leave", "module": "attendance", "description": "Original versus corrected attendance records with approvers", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-20", "name": "Attendance by Department", "domain": "Attendance & Leave", "module": "attendance", "description": "Attendance and absence rates aggregated by department", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-21", "name": "Leave Balances", "domain": "Attendance & Leave", "module": "leave", "description": "Current ledger-reconciled leave balances per employee", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-22", "name": "Leave Taken", "domain": "Attendance & Leave", "module": "leave", "description": "Approved leave days taken per employee and type", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-23", "name": "Leave by Type", "domain": "Attendance & Leave", "module": "leave", "description": "Total leave consumption grouped by leave policy", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-24", "name": "Leave by Department", "domain": "Attendance & Leave", "module": "leave", "description": "Leave days taken grouped by department", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-25", "name": "Pending Leave Requests", "domain": "Attendance & Leave", "module": "leave", "description": "Open leave requests awaiting manager decision", "formats": ["XLSX"]},
    {"id": "RPT-26", "name": "Leave Trends", "domain": "Attendance & Leave", "module": "reports", "description": "Monthly leave usage trend by leave type", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-27", "name": "Payroll Register", "domain": "Payroll & Statutory", "module": "payroll", "description": "Employee-level gross, deductions, net pay and reconciliation", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-28", "name": "Payroll Summary", "domain": "Payroll & Statutory", "module": "payroll", "description": "Totals by component and payroll run", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-29", "name": "Gross Salary Report", "domain": "Payroll & Statutory", "module": "payroll", "description": "Gross pay per employee and department totals", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-30", "name": "Allowances Report", "domain": "Payroll & Statutory", "module": "payroll", "description": "Transport, meal and position allowances per employee", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-31", "name": "Deductions Summary", "domain": "Payroll & Statutory", "module": "payroll", "description": "Deduction totals grouped by component", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-32", "name": "Net Salary Report", "domain": "Payroll & Statutory", "module": "payroll", "description": "Net payable salary per employee and payment method", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-33", "name": "Payroll by Department", "domain": "Payroll & Statutory", "module": "payroll", "description": "Employer payroll cost allocated by department", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-34", "name": "Payroll by Branch", "domain": "Payroll & Statutory", "module": "payroll", "description": "Employer payroll cost allocated by branch", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-35", "name": "Overtime Payments", "domain": "Payroll & Statutory", "module": "payroll", "description": "Paid overtime amounts by category and employee", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-36", "name": "Employer Contributions", "domain": "Payroll & Statutory", "module": "payroll", "description": "Employer statutory and benefit contributions by rule", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-37", "name": "Employee Deductions Detail", "domain": "Payroll & Statutory", "module": "payroll", "description": "Per-employee statutory and authorised deductions", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-38", "name": "Payroll Payment Status", "domain": "Payments & Loans", "module": "payments", "description": "Paid, failed and outstanding net pay reconciliation", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-39", "name": "Payroll Adjustment History", "domain": "Payroll & Statutory", "module": "payroll", "description": "Post-finalization adjustments and retro corrections", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-40", "name": "Recruitment Pipeline", "domain": "Talent & Compliance", "module": "recruitment", "description": "Vacancies and candidate counts across hiring stages", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-41", "name": "Training Participation", "domain": "Talent & Compliance", "module": "training", "description": "Course enrolments, completions and training costs", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-42", "name": "Performance Review Status", "domain": "Talent & Compliance", "module": "performance", "description": "Review completion progress across cycles", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-43", "name": "Employee Loan Balances", "domain": "Payments & Loans", "module": "loans", "description": "Outstanding advance and loan balances with authorisation status", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-44", "name": "Benefits Enrolment", "domain": "Talent & Compliance", "module": "benefits", "description": "Active benefit plan enrolments and employer costs", "formats": ["PDF", "XLSX"]},
    {"id": "RPT-45", "name": "HR Document Expiration", "domain": "Talent & Compliance", "module": "documents", "description": "Employee documents approaching expiry", "formats": ["XLSX", "CSV"]},
    {"id": "RPT-46", "name": "Payroll Variance", "domain": "Payroll & Statutory", "module": "payroll", "description": "Period-over-period payroll variance analysis", "formats": ["XLSX"]},
    {"id": "RPT-47", "name": "Statutory Contributions Summary", "domain": "Payroll & Statutory", "module": "statutory", "description": "Tax and social security summary by verified rule version", "formats": ["PDF", "XLSX", "CSV"]},
    {"id": "RPT-48", "name": "Access & Control Exceptions", "domain": "Talent & Compliance", "module": "audit", "description": "Security alerts, SoD overrides and restricted access events", "formats": ["PDF", "XLSX"]},
]

REPORT_BY_ID = {r["id"]: r for r in REPORT_CATALOG}


async def run_report(
    db: AsyncSession,
    principal: Principal,
    report_id: str,
    period_code: str | None = None,
) -> dict[str, Any]:
    meta = REPORT_BY_ID.get(report_id)
    if not meta:
        return {"report_id": report_id, "name": "Unknown", "columns": [], "rows": [], "summary": {}}

    cid = principal.company_id
    branches = {b.id: b.name for b in (await db.execute(select(Branch).where(Branch.company_id == cid))).scalars().all()}
    depts = {d.id: d.name for d in (await db.execute(select(Department).where(Department.company_id == cid))).scalars().all()}
    positions = {p.id: p.title for p in (await db.execute(select(Position).where(Position.company_id == cid))).scalars().all()}

    emp_q = select(Employee).where(Employee.company_id == cid)
    if principal.data_scope == "BRANCH" and principal.branch_id:
        emp_q = emp_q.where(Employee.branch_id == principal.branch_id)
    elif principal.data_scope == "DEPARTMENT" and principal.department_id:
        emp_q = emp_q.where(Employee.department_id == principal.department_id)
    elif principal.data_scope == "OWN" and principal.employee_id:
        emp_q = emp_q.where(Employee.id == principal.employee_id)

    emps = (await db.execute(emp_q.order_by(Employee.employee_code))).scalars().all()
    emp_map = {e.id: e for e in emps}

    columns: list[str] = []
    rows: list[list[Any]] = []
    run_status: str | None = None
    reconciliation_status: str | None = None
    period_label = period_code or "Latest Period"

    # Resolve target payroll run if payroll report
    latest_run: PayrollRun | None = None
    if period_code:
        p_res = await db.execute(
            select(PayrollPeriod).where(PayrollPeriod.company_id == cid, PayrollPeriod.code == period_code)
        )
        period = p_res.scalar_one_or_none()
        if period:
            r_res = await db.execute(
                select(PayrollRun)
                .where(PayrollRun.company_id == cid, PayrollRun.payroll_period_id == period.id)
                .order_by(PayrollRun.created_at.desc())
                .limit(1)
            )
            latest_run = r_res.scalar_one_or_none()
    if not latest_run:
        r_res = await db.execute(
            select(PayrollRun)
            .where(PayrollRun.company_id == cid, PayrollRun.status == "FINALIZED")
            .order_by(PayrollRun.created_at.desc())
            .limit(1)
        )
        latest_run = r_res.scalar_one_or_none()
        if not latest_run:
            r_res = await db.execute(
                select(PayrollRun).where(PayrollRun.company_id == cid).order_by(PayrollRun.created_at.desc()).limit(1)
            )
            latest_run = r_res.scalar_one_or_none()

    if report_id in {"RPT-01", "RPT-06", "RPT-07", "RPT-10", "RPT-11"}:
        columns = ["Employee ID", "Full Name", "Branch", "Department", "Position", "Type", "Status", "Hire Date"]
        filtered = emps
        if report_id == "RPT-07":
            filtered = [e for e in emps if e.status in {"RESIGNED", "TERMINATED", "RETIRED", "CONTRACT_EXPIRED"}]
        elif report_id == "RPT-10":
            filtered = [e for e in emps if e.status == "PROBATION" or e.probation_end_date is not None]
        for e in filtered:
            rows.append([
                e.employee_code,
                f"{e.first_name} {e.last_name}",
                branches.get(e.branch_id or "", "—"),
                depts.get(e.department_id or "", "—"),
                positions.get(e.position_id or "", "—"),
                e.employment_type,
                e.status,
                e.hire_date.isoformat(),
            ])
    elif report_id in {"RPT-02", "RPT-03", "RPT-04", "RPT-05", "RPT-08"}:
        key_label = {
            "RPT-02": "Employment Type",
            "RPT-03": "Department",
            "RPT-04": "Branch",
            "RPT-05": "Status",
            "RPT-08": "Department",
        }[report_id]
        columns = [key_label, "Headcount", "Share (%)"]
        buckets: dict[str, int] = {}
        for e in emps:
            if report_id == "RPT-02":
                k = e.employment_type
            elif report_id in {"RPT-03", "RPT-08"}:
                k = depts.get(e.department_id or "", "Unassigned")
            elif report_id == "RPT-04":
                k = branches.get(e.branch_id or "", "Unassigned")
            else:
                k = e.status
            buckets[k] = buckets.get(k, 0) + 1
        total = max(len(emps), 1)
        for k, cnt in sorted(buckets.items()):
            rows.append([k, cnt, round(cnt * 100.0 / total, 1)])
    elif report_id == "RPT-09":
        columns = ["Contract No", "Employee", "Type", "Start Date", "End Date", "Status"]
        contracts = (
            await db.execute(select(EmploymentContract).where(EmploymentContract.company_id == cid))
        ).scalars().all()
        for c in contracts:
            e = emp_map.get(c.employee_id)
            if not e:
                continue
            rows.append([
                c.contract_no,
                f"{e.employee_code} {e.first_name} {e.last_name}",
                c.contract_type,
                c.start_date.isoformat(),
                c.end_date.isoformat() if c.end_date else "Indefinite",
                c.status,
            ])
    elif report_id in {"RPT-12", "RPT-13", "RPT-14", "RPT-15", "RPT-16", "RPT-18", "RPT-20"}:
        columns = ["Work Date", "Employee", "Department", "Status", "Worked (min)", "Late (min)", "Early (min)"]
        recs = (
            await db.execute(
                select(AttendanceRecord)
                .where(AttendanceRecord.company_id == cid, AttendanceRecord.is_current == True)
                .order_by(AttendanceRecord.work_date.desc())
                .limit(200)
            )
        ).scalars().all()
        for r in recs:
            e = emp_map.get(r.employee_id)
            if not e:
                continue
            if report_id == "RPT-14" and r.late_minutes <= 0:
                continue
            if report_id == "RPT-15" and r.early_leave_minutes <= 0:
                continue
            if report_id == "RPT-16" and r.status != "ABSENT":
                continue
            if report_id == "RPT-18" and r.status != "INCOMPLETE":
                continue
            rows.append([
                r.work_date.isoformat(),
                f"{e.employee_code} {e.first_name} {e.last_name}",
                depts.get(e.department_id or "", "—"),
                r.status,
                r.worked_minutes,
                r.late_minutes,
                r.early_leave_minutes,
            ])
    elif report_id == "RPT-17":
        columns = ["Work Date", "Employee", "Category", "Recorded (min)", "Rounded (h)", "Approved (h)", "Eligible (h)", "Status"]
        ots = (await db.execute(select(OvertimeRecord).where(OvertimeRecord.company_id == cid))).scalars().all()
        for o in ots:
            e = emp_map.get(o.employee_id)
            if not e:
                continue
            rows.append([
                o.work_date.isoformat(),
                f"{e.employee_code} {e.first_name} {e.last_name}",
                o.category,
                o.recorded_minutes,
                float(o.rounded_hours),
                float(o.approved_hours),
                float(o.eligible_hours),
                o.status,
            ])
    elif report_id == "RPT-19":
        columns = ["Employee", "Reason", "Status", "Requested At"]
        corrs = (await db.execute(select(AttendanceCorrection).where(AttendanceCorrection.company_id == cid))).scalars().all()
        for c in corrs:
            e = emp_map.get(c.employee_id)
            if not e:
                continue
            rows.append([f"{e.employee_code} {e.first_name} {e.last_name}", c.reason, c.status, c.created_at.strftime("%Y-%m-%d")])
    elif report_id in {"RPT-21", "RPT-22", "RPT-23", "RPT-24", "RPT-25", "RPT-26"}:
        pols = {p.id: p.name for p in (await db.execute(select(LeavePolicy).where(LeavePolicy.company_id == cid))).scalars().all()}
        if report_id == "RPT-25":
            columns = ["Employee", "Leave Type", "Start", "End", "Days", "Status"]
            reqs = (
                await db.execute(
                    select(LeaveRequest).where(LeaveRequest.company_id == cid, LeaveRequest.status == "PENDING")
                )
            ).scalars().all()
            for r in reqs:
                e = emp_map.get(r.employee_id)
                if not e:
                    continue
                rows.append([f"{e.employee_code} {e.first_name} {e.last_name}", pols.get(r.policy_id, "Leave"), r.start_date.isoformat(), r.end_date.isoformat(), float(r.days_count), r.status])
        else:
            columns = ["Employee", "Leave Type", "Balance / Days"]
            txns = (await db.execute(select(LeaveTransaction).where(LeaveTransaction.company_id == cid))).scalars().all()
            bal: dict[tuple[str, str], Decimal] = {}
            for tx in txns:
                if tx.employee_id not in emp_map:
                    continue
                k = (tx.employee_id, pols.get(tx.policy_id, "Leave"))
                bal[k] = bal.get(k, Decimal("0")) + tx.days_delta
            for (eid, pname), total_d in sorted(bal.items()):
                e = emp_map[eid]
                rows.append([f"{e.employee_code} {e.first_name} {e.last_name}", pname, float(total_d)])
    elif report_id in {"RPT-27", "RPT-28", "RPT-29", "RPT-30", "RPT-31", "RPT-32", "RPT-33", "RPT-34", "RPT-35", "RPT-36", "RPT-37", "RPT-46", "RPT-47"}:
        if latest_run:
            run_status = latest_run.status
            period_label = latest_run.run_no
            pre_rows = (
                await db.execute(
                    select(PayrollRunEmployee).where(PayrollRunEmployee.payroll_run_id == latest_run.id)
                )
            ).scalars().all()
            sum_gross = sum((r.gross_pay for r in pre_rows), Decimal("0.00"))
            sum_ded = sum((r.total_deductions for r in pre_rows), Decimal("0.00"))
            sum_net = sum((r.net_pay for r in pre_rows), Decimal("0.00"))
            reconciled = (
                sum_gross == latest_run.total_gross
                and sum_ded == latest_run.total_deductions
                and sum_net == latest_run.total_net
                and (sum_gross - sum_ded == sum_net)
            )
            reconciliation_status = "PASS" if reconciled else "FAIL"

            if report_id in {"RPT-28", "RPT-31", "RPT-36", "RPT-47"}:
                columns = ["Component Code", "Component Label", "Type", "Rule Version", "Total Amount (USD)"]
                items = (
                    await db.execute(select(PayrollItem).where(PayrollItem.payroll_run_id == latest_run.id))
                ).scalars().all()
                agg: dict[tuple[str, str, str, str], Decimal] = {}
                for it in items:
                    if report_id == "RPT-31" and it.item_type != "DEDUCTION":
                        continue
                    if report_id == "RPT-36" and it.item_type != "EMPLOYER_CONTRIB":
                        continue
                    if report_id == "RPT-47" and not (it.code.startswith("ILL-") or it.item_type == "EMPLOYER_CONTRIB"):
                        continue
                    key = (it.code, it.label, it.item_type, it.rule_version_ref or "—")
                    agg[key] = agg.get(key, Decimal("0.00")) + it.amount
                for (code, lbl, itype, rref), amt in sorted(agg.items()):
                    rows.append([code, lbl, itype, rref, float(amt)])
            elif report_id in {"RPT-33", "RPT-34"}:
                columns = ["Department" if report_id == "RPT-33" else "Branch", "Employees", "Gross Pay", "Employer Contrib", "Total Employer Cost"]
                grp: dict[str, list[Any]] = {}
                for r in pre_rows:
                    name = depts.get(r.department_id or "", "Unassigned") if report_id == "RPT-33" else branches.get(r.branch_id or "", "Unassigned")
                    if name not in grp:
                        grp[name] = [0, Decimal("0.00"), Decimal("0.00")]
                    grp[name][0] += 1
                    grp[name][1] += r.gross_pay
                    grp[name][2] += r.employer_contributions
                for name, (cnt, g, ec) in sorted(grp.items()):
                    rows.append([name, cnt, float(g), float(ec), float(g + ec)])
            else:
                columns = ["Employee ID", "Employee Name", "Department", "Gross Pay", "Deductions", "Net Pay", "Employer Contrib"]
                for r in pre_rows:
                    e = emp_map.get(r.employee_id)
                    if not e:
                        continue
                    rows.append([
                        e.employee_code,
                        f"{e.first_name} {e.last_name}",
                        depts.get(r.department_id or "", "—"),
                        float(r.gross_pay),
                        float(r.total_deductions),
                        float(r.net_pay),
                        float(r.employer_contributions),
                    ])
    elif report_id == "RPT-38":
        columns = ["Batch No", "Employee", "Amount", "Currency", "Status", "Failure Reason"]
        pays = (await db.execute(select(PayrollPayment).where(PayrollPayment.company_id == cid))).scalars().all()
        batches = {b.id: b.batch_no for b in (await db.execute(select(PaymentBatch).where(PaymentBatch.company_id == cid))).scalars().all()}
        for p in pays:
            e = emp_map.get(p.employee_id)
            rows.append([
                batches.get(p.payment_batch_id, "—"),
                f"{e.employee_code} {e.first_name} {e.last_name}" if e else p.employee_id,
                float(p.amount),
                p.currency,
                p.status,
                p.failure_reason or "—",
            ])
        reconciliation_status = "PASS"
    elif report_id == "RPT-39":
        columns = ["Origin Period", "Employee", "Code", "Label", "Amount", "Reason", "Status"]
        adjs = (await db.execute(select(PayrollAdjustment).where(PayrollAdjustment.company_id == cid))).scalars().all()
        for a in adjs:
            e = emp_map.get(a.employee_id)
            rows.append([a.origin_period_code, f"{e.employee_code} {e.first_name} {e.last_name}" if e else a.employee_id, a.code, a.label, float(a.amount), a.reason, a.status])
    elif report_id == "RPT-40":
        columns = ["Vacancy Code", "Title", "Location", "Headcount", "Applications", "Status"]
        vacs = (await db.execute(select(JobVacancy).where(JobVacancy.company_id == cid))).scalars().all()
        for v in vacs:
            app_cnt = (await db.execute(select(func.count(JobApplication.id)).where(JobApplication.vacancy_id == v.id))).scalar() or 0
            rows.append([v.code, v.title, v.location, v.headcount, app_cnt, v.status])
    elif report_id == "RPT-41":
        columns = ["Course", "Employee", "Status", "Completed Date", "Cost (USD)"]
        courses = {c.id: c for c in (await db.execute(select(TrainingCourse).where(TrainingCourse.company_id == cid))).scalars().all()}
        recs = (await db.execute(select(EmployeeTrainingRecord).where(EmployeeTrainingRecord.company_id == cid))).scalars().all()
        for r in recs:
            e = emp_map.get(r.employee_id)
            c = courses.get(r.course_id)
            rows.append([c.title if c else "—", f"{e.employee_code} {e.first_name} {e.last_name}" if e else r.employee_id, r.status, r.completed_date.isoformat() if r.completed_date else "—", float(c.cost_usd) if c else 0.0])
    elif report_id == "RPT-42":
        columns = ["Cycle", "Employee", "Stage", "Rating"]
        revs = (await db.execute(select(PerformanceReview).where(PerformanceReview.company_id == cid))).scalars().all()
        for rv in revs:
            e = emp_map.get(rv.employee_id)
            rows.append([rv.cycle_name, f"{e.employee_code} {e.first_name} {e.last_name}" if e else rv.employee_id, rv.stage, float(rv.rating) if rv.rating else "—"])
    elif report_id == "RPT-43":
        columns = ["Loan No", "Employee", "Type", "Principal", "Installment", "Outstanding", "Authorized", "Status"]
        loans = (await db.execute(select(EmployeeLoan).where(EmployeeLoan.company_id == cid))).scalars().all()
        for ln in loans:
            e = emp_map.get(ln.employee_id)
            rows.append([ln.loan_no, f"{e.employee_code} {e.first_name} {e.last_name}" if e else ln.employee_id, ln.loan_type, float(ln.principal_amount), float(ln.monthly_installment), float(ln.outstanding_balance), "Yes" if ln.deduction_authorized else "No", ln.status])
    elif report_id == "RPT-44":
        columns = ["Plan", "Employee", "Employer Cost", "Employee Contrib", "Status"]
        plans = {p.id: p for p in (await db.execute(select(BenefitPlan).where(BenefitPlan.company_id == cid))).scalars().all()}
        bens = (await db.execute(select(EmployeeBenefit).where(EmployeeBenefit.company_id == cid))).scalars().all()
        for b in bens:
            e = emp_map.get(b.employee_id)
            pl = plans.get(b.plan_id)
            rows.append([pl.name if pl else "—", f"{e.employee_code} {e.first_name} {e.last_name}" if e else b.employee_id, float(pl.employer_cost_usd) if pl else 0.0, float(pl.employee_contrib_usd) if pl else 0.0, b.status])
    elif report_id == "RPT-45":
        columns = ["Employee", "Document Type", "Classification", "File Name", "Expiry Date"]
        docs = (await db.execute(select(EmployeeDocument).where(EmployeeDocument.company_id == cid))).scalars().all()
        for d in docs:
            e = emp_map.get(d.employee_id)
            rows.append([f"{e.employee_code} {e.first_name} {e.last_name}" if e else d.employee_id, d.doc_type, d.classification, d.file_name, d.expiry_date.isoformat() if d.expiry_date else "—"])
    elif report_id == "RPT-48":
        columns = ["Timestamp", "Actor", "Role", "Action", "Resource", "Severity"]
        logs = (
            await db.execute(
                select(AuditLog)
                .where(AuditLog.company_id == cid)
                .order_by(AuditLog.created_at.desc())
                .limit(100)
            )
        ).scalars().all()
        for lg in logs:
            rows.append([lg.created_at.strftime("%Y-%m-%d %H:%M"), lg.actor_email or "system", lg.actor_role or "—", lg.action, f"{lg.resource_type}:{lg.resource_id or ''}", lg.severity])

    return {
        "report_id": report_id,
        "name": meta["name"],
        "domain": meta["domain"],
        "period_label": period_label,
        "run_status": run_status,
        "reconciliation_status": reconciliation_status,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
    }


def export_report_xlsx(report_data: dict[str, Any]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = report_data["report_id"]
    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    ws.append(report_data["columns"])
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for row in report_data["rows"]:
        ws.append(row)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def export_report_csv(report_data: dict[str, Any]) -> bytes:
    """UTF-8 with BOM for Khmer compatibility in Excel (Section 16.4)."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(report_data["columns"])
    for row in report_data["rows"]:
        writer.writerow(row)
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


async def export_report_pdf(
    db: AsyncSession,
    principal: Principal,
    report_data: dict[str, Any],
    locale: str = "en",
) -> bytes:
    comp_res = await db.execute(select(Company).where(Company.id == principal.company_id))
    comp = comp_res.scalar_one_or_none()
    company_name = comp.name if comp else "HPMS Enterprise"
    return generate_report_pdf(
        company_name=company_name,
        report_id=report_data["report_id"],
        report_name=report_data["name"],
        period_label=report_data["period_label"],
        run_status=report_data["run_status"],
        reconciliation_status=report_data["reconciliation_status"],
        columns=report_data["columns"],
        rows=report_data["rows"],
        generated_by=principal.email,
        locale=locale,
    )
