"""Pure deterministic Decimal payroll calculation engine (SRS Section 15).

Principles:
- Decimal everywhere (precision 28, ROUND_HALF_UP); zero float arithmetic for money.
- Effective-dated day segmentation for mid-period hires, terminations, and salary changes.
- Configured, verified statutory rules with dependency ordering and progressive brackets.
- Full item-level trace (formula, inputs, rule_version, intermediate, rounded).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP, getcontext
from typing import Any

getcontext().prec = 28

ENGINE_VERSION = "hpms-engine-1.0.0"
INTERMEDIATE_Q = Decimal("0.000001")
USD_Q = Decimal("0.01")
KHR_Q = Decimal("1")


def q_inter(val: Decimal) -> Decimal:
    return val.quantize(INTERMEDIATE_Q, rounding=ROUND_HALF_UP)


def q_currency(val: Decimal, currency: str = "USD") -> Decimal:
    unit = KHR_Q if currency.upper() == "KHR" else USD_Q
    return val.quantize(unit, rounding=ROUND_HALF_UP)


def round_overtime_minutes(
    recorded_minutes: int,
    min_threshold_minutes: int = 30,
    rounding_block_minutes: int = 15,
) -> Decimal:
    """BR-OVT-003: minimum threshold (default 30m), then round down to block (default 15m)."""
    if recorded_minutes < min_threshold_minutes:
        return Decimal("0.00")
    if rounding_block_minutes <= 0:
        return q_currency(Decimal(recorded_minutes) / Decimal(60), "USD")
    blocks = recorded_minutes // rounding_block_minutes
    rounded_mins = blocks * rounding_block_minutes
    return (Decimal(rounded_mins) / Decimal(60)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class SalarySegmentInput:
    version_no: int
    effective_from: date
    effective_to: date | None
    basic_salary: Decimal
    transport_allowance: Decimal = Decimal("0.00")
    meal_allowance_daily: Decimal = Decimal("0.00")
    other_allowance: Decimal = Decimal("0.00")


@dataclass(frozen=True)
class OvertimeEntryInput:
    work_date: date
    category: str
    eligible_hours: Decimal
    multiplier: Decimal | None
    rule_version_ref: str | None


@dataclass(frozen=True)
class StatutoryRuleInput:
    code: str
    name: str
    rule_type: str  # EMPLOYEE_DEDUCTION | EMPLOYER_CONTRIB | TAX
    calc_method: str  # FLAT | BRACKETS | FIXED
    rate_pct: Decimal
    min_base: Decimal | None
    max_base: Decimal | None
    brackets: list[dict[str, Any]] | None
    deduct_codes_from_base: list[str]
    version_ref: str
    status: str  # ACTIVE | DRAFT | RETIRED


@dataclass(frozen=True)
class LoanInstallmentInput:
    loan_no: str
    installment_amount: Decimal
    outstanding_balance: Decimal
    deduction_authorized: bool


@dataclass(frozen=True)
class AdjustmentEntryInput:
    code: str
    label: str
    item_type: str  # EARNING | DEDUCTION
    amount: Decimal
    origin_period_code: str


@dataclass(frozen=True)
class EmployeePeriodInput:
    employee_id: str
    employee_code: str
    period_start: date
    period_end: date
    hire_date: date
    last_working_date: date | None
    currency: str
    proration_method: str  # CALENDAR_DAYS | WORKING_DAYS | THIRTY_DAY | NONE
    monthly_standard_hours: Decimal
    salary_segments: list[SalarySegmentInput]
    days_worked: int = 20
    unpaid_leave_days: Decimal = Decimal("0")
    overtime_entries: list[OvertimeEntryInput] = field(default_factory=list)
    statutory_rules: list[StatutoryRuleInput] = field(default_factory=list)
    loan_installments: list[LoanInstallmentInput] = field(default_factory=list)
    adjustments: list[AdjustmentEntryInput] = field(default_factory=list)
    one_off_earnings: list[tuple[str, str, Decimal]] = field(default_factory=list)
    has_active_bank_account: bool = True
    payment_method: str = "BANK_TRANSFER"
    has_holiday_calendar: bool = True
    scheduled_working_days_in_period: int = 21


@dataclass
class CalculatedItem:
    code: str
    label: str
    label_km: str | None
    item_type: str  # EARNING | DEDUCTION | EMPLOYER_CONTRIB | ADJUSTMENT | INFO
    amount: Decimal
    rule_version_ref: str | None = None
    origin_period_code: str | None = None
    trace: dict[str, Any] = field(default_factory=dict)


@dataclass
class PayrollException:
    code: str
    severity: str  # BLOCKING | WARNING | INFO
    message: str


@dataclass
class EmployeePeriodResult:
    employee_id: str
    currency: str
    gross_pay: Decimal
    total_deductions: Decimal
    net_pay: Decimal
    employer_contributions: Decimal
    items: list[CalculatedItem]
    exceptions: list[PayrollException]
    has_blocking_exception: bool
    engine_version: str = ENGINE_VERSION


def _split_employed_segments(inp: EmployeePeriodInput) -> list[tuple[date, date, SalarySegmentInput]]:
    """Split period into contiguous effective-dated segments bounded by hire/last_working dates."""
    eff_start = max(inp.period_start, inp.hire_date)
    eff_end = min(inp.period_end, inp.last_working_date) if inp.last_working_date else inp.period_end
    if eff_start > eff_end:
        return []

    boundaries: set[date] = {eff_start, eff_end + timedelta(days=1)}
    for seg in inp.salary_segments:
        s = max(seg.effective_from, eff_start)
        e = min(seg.effective_to, eff_end) if seg.effective_to else eff_end
        if s <= e:
            boundaries.add(s)
            boundaries.add(e + timedelta(days=1))

    sorted_dates = sorted(boundaries)
    result: list[tuple[date, date, SalarySegmentInput]] = []
    for i in range(len(sorted_dates) - 1):
        seg_s = sorted_dates[i]
        seg_e = sorted_dates[i + 1] - timedelta(days=1)
        if seg_s > seg_e:
            continue
        matched: SalarySegmentInput | None = None
        for seg in sorted(inp.salary_segments, key=lambda x: (x.effective_from, x.version_no), reverse=True):
            if seg.effective_from <= seg_s and (seg.effective_to is None or seg.effective_to >= seg_e):
                matched = seg
                break
        if matched:
            result.append((seg_s, seg_e, matched))
    return result


def _proration_ratio(
    seg_start: date,
    seg_end: date,
    period_start: date,
    period_end: date,
    method: str,
) -> tuple[Decimal, int, int]:
    seg_days = (seg_end - seg_start).days + 1
    period_days = (period_end - period_start).days + 1
    if method == "NONE":
        return Decimal("1"), seg_days, period_days
    if method == "THIRTY_DAY":
        denom = 30
        return q_inter(Decimal(seg_days) / Decimal(denom)), seg_days, denom
    # Default CALENDAR_DAYS (and WORKING_DAYS fallback when daily schedule grid isn't attached)
    return q_inter(Decimal(seg_days) / Decimal(period_days)), seg_days, period_days


def _topological_sort_rules(rules: list[StatutoryRuleInput]) -> list[StatutoryRuleInput]:
    """Order statutory rules so dependencies (e.g. SSC before TAX) are evaluated first."""
    by_code = {r.code: r for r in rules}
    visited: set[str] = set()
    ordered: list[StatutoryRuleInput] = []

    def visit(code: str, stack: set[str]) -> None:
        if code in visited:
            return
        if code in stack:
            return
        stack.add(code)
        rule = by_code.get(code)
        if rule:
            for dep in rule.deduct_codes_from_base:
                if dep in by_code:
                    visit(dep, stack)
            visited.add(code)
            ordered.append(rule)
        stack.discard(code)

    for r in rules:
        visit(r.code, set())
    return ordered


def calculate_employee_payroll(inp: EmployeePeriodInput) -> EmployeePeriodResult:
    items: list[CalculatedItem] = []
    exceptions: list[PayrollException] = []
    currency = inp.currency.upper()
    period_days = (inp.period_end - inp.period_start).days + 1

    if not inp.has_holiday_calendar:
        exceptions.append(
            PayrollException(
                code="HOLIDAY_CALENDAR_MISSING",
                severity="BLOCKING",
                message="No approved holiday calendar configured for the payroll period year.",
            )
        )

    if inp.payment_method == "BANK_TRANSFER" and not inp.has_active_bank_account:
        exceptions.append(
            PayrollException(
                code="MISSING_BANK_ACCOUNT",
                severity="BLOCKING",
                message="Employee has no active approved bank account for bank transfer.",
            )
        )

    segments = _split_employed_segments(inp)
    if not segments:
        exceptions.append(
            PayrollException(
                code="NO_SALARY_ASSIGNMENT",
                severity="BLOCKING",
                message="No approved salary assignment covers employed days in this period.",
            )
        )
        return EmployeePeriodResult(
            employee_id=inp.employee_id,
            currency=currency,
            gross_pay=Decimal("0.00"),
            total_deductions=Decimal("0.00"),
            net_pay=Decimal("0.00"),
            employer_contributions=Decimal("0.00"),
            items=items,
            exceptions=exceptions,
            has_blocking_exception=True,
        )

    # 1. Segmented Basic Salary & Fixed Allowances
    transport_total = Decimal("0.00")
    other_allow_total = Decimal("0.00")
    latest_basic = segments[-1][2].basic_salary
    latest_meal_daily = segments[-1][2].meal_allowance_daily

    for idx, (s_start, s_end, seg) in enumerate(segments, start=1):
        ratio, seg_days, denom = _proration_ratio(
            s_start, s_end, inp.period_start, inp.period_end, inp.proration_method
        )
        raw_basic = q_inter(seg.basic_salary * Decimal(seg_days) / Decimal(denom)) if inp.proration_method != "NONE" else seg.basic_salary
        amt_basic = q_currency(raw_basic, currency)
        seg_label = (
            f"Basic Salary (Segment {idx}: {s_start.isoformat()} to {s_end.isoformat()})"
            if len(segments) > 1
            else "Basic Salary"
        )
        items.append(
            CalculatedItem(
                code="BASIC",
                label=seg_label,
                label_km="ប្រាក់បៀវត្សមូលដ្ឋាន",
                item_type="EARNING",
                amount=amt_basic,
                rule_version_ref=f"SAL-v{seg.version_no}",
                trace={
                    "formula": "basic_salary * (seg_days / denom)",
                    "basic_salary": str(seg.basic_salary),
                    "seg_days": seg_days,
                    "denom": denom,
                    "proration_method": inp.proration_method,
                    "intermediate": str(raw_basic),
                    "rounded": str(amt_basic),
                },
            )
        )

        if seg.transport_allowance > 0:
            raw_t = q_inter(seg.transport_allowance * Decimal(seg_days) / Decimal(denom))
            transport_total += q_currency(raw_t, currency)
        if seg.other_allowance > 0:
            raw_o = q_inter(seg.other_allowance * Decimal(seg_days) / Decimal(denom))
            other_allow_total += q_currency(raw_o, currency)

    if transport_total > 0:
        items.append(
            CalculatedItem(
                code="TRANSPORT",
                label="Transport Allowance",
                label_km="ប្រាក់ឧបត្ថម្ភធ្វើដំណើរ",
                item_type="EARNING",
                amount=q_currency(transport_total, currency),
                rule_version_ref="COMP-TRANSPORT-v1",
                trace={"proration_method": inp.proration_method, "amount": str(transport_total)},
            )
        )

    if other_allow_total > 0:
        items.append(
            CalculatedItem(
                code="ALLOW_OTHER",
                label="Position & Housing Allowance",
                label_km="ប្រាក់ឧបត្ថម្ភផ្សេងៗ",
                item_type="EARNING",
                amount=q_currency(other_allow_total, currency),
                rule_version_ref="COMP-OTHER-v1",
                trace={"proration_method": inp.proration_method, "amount": str(other_allow_total)},
            )
        )

    # 2. Attendance-based Meal Allowance
    if latest_meal_daily > 0 and inp.days_worked > 0:
        raw_meal = q_inter(latest_meal_daily * Decimal(inp.days_worked))
        amt_meal = q_currency(raw_meal, currency)
        items.append(
            CalculatedItem(
                code="MEAL",
                label="Meal Allowance",
                label_km="ប្រាក់ឧបត្ថម្ភអាហារ",
                item_type="EARNING",
                amount=amt_meal,
                rule_version_ref="COMP-MEAL-v1",
                trace={
                    "formula": "meal_daily * days_worked",
                    "meal_daily": str(latest_meal_daily),
                    "days_worked": inp.days_worked,
                    "rounded": str(amt_meal),
                },
            )
        )

    # 3. Approved Eligible Overtime (BR-OVT-001, BR-OVT-004)
    for ot in inp.overtime_entries:
        if ot.eligible_hours <= 0:
            continue
        if ot.multiplier is None or not ot.rule_version_ref:
            exceptions.append(
                PayrollException(
                    code="RULE_NOT_ACTIVE",
                    severity="BLOCKING",
                    message=f"No active verified overtime rule for category {ot.category}.",
                )
            )
            continue
        # Resolve basic salary in force on ot.work_date
        basic_on_date = latest_basic
        for s_start, s_end, seg in segments:
            if s_start <= ot.work_date <= s_end:
                basic_on_date = seg.basic_salary
                break
        hourly_base = basic_on_date / inp.monthly_standard_hours
        raw_ot = q_inter(hourly_base * ot.multiplier * ot.eligible_hours)
        amt_ot = q_currency(raw_ot, currency)
        items.append(
            CalculatedItem(
                code=f"OT_{ot.category}",
                label=f"Overtime ({ot.category.replace('_', ' ').title()})",
                label_km="ប្រាក់ថែមម៉ោង",
                item_type="EARNING",
                amount=amt_ot,
                rule_version_ref=ot.rule_version_ref,
                trace={
                    "formula": "(basic / monthly_hours) * multiplier * eligible_hours",
                    "basic_on_date": str(basic_on_date),
                    "monthly_standard_hours": str(inp.monthly_standard_hours),
                    "multiplier": str(ot.multiplier),
                    "eligible_hours": str(ot.eligible_hours),
                    "intermediate": str(raw_ot),
                    "rounded": str(amt_ot),
                },
            )
        )

    # 4. One-off earnings (bonuses/commissions)
    for code, label, amount in inp.one_off_earnings:
        amt = q_currency(amount, currency)
        items.append(
            CalculatedItem(
                code=code,
                label=label,
                label_km=label,
                item_type="EARNING",
                amount=amt,
                rule_version_ref="ONE-OFF-v1",
                trace={"amount": str(amt)},
            )
        )

    # 5. Unpaid Leave Reduction (earnings reduction)
    if inp.unpaid_leave_days > 0:
        denom = Decimal(30) if inp.proration_method == "THIRTY_DAY" else Decimal(period_days)
        raw_unpaid = q_inter((latest_basic / denom) * inp.unpaid_leave_days)
        amt_unpaid = -q_currency(raw_unpaid, currency)
        items.append(
            CalculatedItem(
                code="UNPAID_LEAVE",
                label="Unpaid Leave Reduction",
                label_km="ការកាត់ប្រាក់ឈប់សម្រាកគ្មានប្រាក់ឈ្នួល",
                item_type="EARNING",
                amount=amt_unpaid,
                rule_version_ref="LEV-UNPAID-v1",
                trace={
                    "formula": "-(basic / period_days) * unpaid_leave_days",
                    "basic": str(latest_basic),
                    "denom": str(denom),
                    "unpaid_leave_days": str(inp.unpaid_leave_days),
                    "rounded": str(amt_unpaid),
                },
            )
        )

    # 6. Approved Retro / Prior-Period Adjustments (BR-PAY-006, BR-PAY-017)
    for adj in inp.adjustments:
        amt_adj = q_currency(adj.amount, currency)
        items.append(
            CalculatedItem(
                code=adj.code,
                label=f"{adj.label} (Adjustment for {adj.origin_period_code})",
                label_km=f"{adj.label} ({adj.origin_period_code})",
                item_type="EARNING" if adj.item_type == "EARNING" else "DEDUCTION",
                amount=amt_adj,
                rule_version_ref=f"ADJ-{adj.origin_period_code}",
                origin_period_code=adj.origin_period_code,
                trace={"origin_period_code": adj.origin_period_code, "amount": str(amt_adj)},
            )
        )

    # Compute Gross Pay
    gross_pay = sum((it.amount for it in items if it.item_type == "EARNING"), Decimal("0.00"))
    gross_pay = q_currency(gross_pay, currency)

    if gross_pay == Decimal("0.00"):
        exceptions.append(
            PayrollException(
                code="ZERO_PAY",
                severity="WARNING",
                message="Employee has zero gross pay in this payroll period.",
            )
        )

    # 7. Statutory Rules (BR-STA-001: Active & verified only; topological order)
    ordered_rules = _topological_sort_rules(inp.statutory_rules)
    rule_amounts: dict[str, Decimal] = {}

    for rule in ordered_rules:
        if rule.status != "ACTIVE":
            exceptions.append(
                PayrollException(
                    code="RULE_NOT_ACTIVE",
                    severity="BLOCKING",
                    message=f"Statutory rule {rule.code} is in {rule.status} status and cannot be applied.",
                )
            )
            continue

        base = gross_pay
        for dep_code in rule.deduct_codes_from_base:
            base -= rule_amounts.get(dep_code, Decimal("0.00"))
        if base < Decimal("0.00"):
            base = Decimal("0.00")
        if rule.min_base is not None and base < rule.min_base:
            base = rule.min_base
        if rule.max_base is not None and base > rule.max_base:
            base = rule.max_base

        if rule.calc_method == "FLAT":
            raw_amt = q_inter(base * (rule.rate_pct / Decimal("100")))
        elif rule.calc_method == "FIXED":
            raw_amt = q_inter(rule.rate_pct)
        elif rule.calc_method == "BRACKETS" and rule.brackets:
            raw_amt = Decimal("0.000000")
            for br in rule.brackets:
                lower = Decimal(str(br.get("lower", 0)))
                upper_val = br.get("upper")
                upper = Decimal(str(upper_val)) if upper_val is not None else None
                rate = Decimal(str(br.get("rate_pct", 0))) / Decimal("100")
                if base > lower:
                    taxable_slice = (min(base, upper) - lower) if upper is not None else (base - lower)
                    if taxable_slice > 0:
                        raw_amt += q_inter(taxable_slice * rate)
        else:
            raw_amt = Decimal("0.000000")

        amt = q_currency(raw_amt, currency)
        rule_amounts[rule.code] = amt
        item_type = "EMPLOYER_CONTRIB" if rule.rule_type == "EMPLOYER_CONTRIB" else "DEDUCTION"
        items.append(
            CalculatedItem(
                code=rule.code,
                label=rule.name,
                label_km=rule.name,
                item_type=item_type,
                amount=amt,
                rule_version_ref=rule.version_ref,
                trace={
                    "calc_method": rule.calc_method,
                    "base": str(base),
                    "rate_pct": str(rule.rate_pct),
                    "deducted_from_base": rule.deduct_codes_from_base,
                    "intermediate": str(raw_amt),
                    "rounded": str(amt),
                },
            )
        )

    # 8. Employee Loan Installments (BR-LON-001, BR-LON-002)
    for loan in inp.loan_installments:
        if not loan.deduction_authorized:
            exceptions.append(
                PayrollException(
                    code="MISSING_DEDUCTION_AUTHORISATION",
                    severity="WARNING",
                    message=f"Loan {loan.loan_no} skipped: missing recorded deduction authorisation.",
                )
            )
            continue
        if loan.outstanding_balance <= 0:
            continue
        # Cap installment to outstanding balance (BR-LON-002)
        capped = min(loan.installment_amount, loan.outstanding_balance)
        amt_loan = q_currency(capped, currency)
        items.append(
            CalculatedItem(
                code=f"LOAN_{loan.loan_no}",
                label=f"Loan Repayment ({loan.loan_no})",
                label_km=f"ការសងប្រាក់កម្ចី ({loan.loan_no})",
                item_type="DEDUCTION",
                amount=amt_loan,
                rule_version_ref="LON-AUTH-v1",
                trace={
                    "loan_no": loan.loan_no,
                    "scheduled_installment": str(loan.installment_amount),
                    "outstanding_balance": str(loan.outstanding_balance),
                    "applied": str(amt_loan),
                },
            )
        )

    # 9. Totals & BR-PAY-004 / BR-PAY-011 Checks
    total_deductions = q_currency(
        sum((it.amount for it in items if it.item_type == "DEDUCTION"), Decimal("0.00")),
        currency,
    )
    employer_contributions = q_currency(
        sum((it.amount for it in items if it.item_type == "EMPLOYER_CONTRIB"), Decimal("0.00")),
        currency,
    )
    net_pay = q_currency(gross_pay - total_deductions, currency)

    if net_pay < Decimal("0.00"):
        exceptions.append(
            PayrollException(
                code="NEGATIVE_NET_PAY",
                severity="BLOCKING",
                message=f"Calculated net pay ({net_pay} {currency}) is negative; defer deductions with approval.",
            )
        )

    has_blocking = any(ex.severity == "BLOCKING" for ex in exceptions)
    return EmployeePeriodResult(
        employee_id=inp.employee_id,
        currency=currency,
        gross_pay=gross_pay,
        total_deductions=total_deductions,
        net_pay=net_pay,
        employer_contributions=employer_contributions,
        items=items,
        exceptions=exceptions,
        has_blocking_exception=has_blocking,
    )
