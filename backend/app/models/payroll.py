from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import RowVersionMixin, TimestampMixin, UUIDPrimaryKeyMixin


class PayrollCalendar(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "payroll_calendars"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    frequency: Mapped[str] = mapped_column(String(24), default="MONTHLY", nullable=False)
    pay_day: Mapped[int] = mapped_column(Integer, default=28, nullable=False)
    cutoff_day: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class PayrollPeriod(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "payroll_periods"
    __table_args__ = (UniqueConstraint("company_id", "calendar_id", "code", name="uq_payroll_period_code"),)

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    calendar_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_calendars.id"), nullable=False)
    code: Mapped[str] = mapped_column(String(16), nullable=False)  # e.g. 2026-12
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    pay_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="OPEN", nullable=False)  # OPEN | LOCKED | CLOSED


class PayrollComponent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "payroll_components"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(120), nullable=True)
    name_zh: Mapped[str | None] = mapped_column(String(120), nullable=True)
    component_type: Mapped[str] = mapped_column(String(24), nullable=False)
    # EARNING | DEDUCTION | EMPLOYER_CONTRIB | INFO
    calc_method: Mapped[str] = mapped_column(String(24), default="FIXED", nullable=False)
    # FIXED | ATTENDANCE_DAILY | FORMULA | ONE_OFF
    proration_method: Mapped[str] = mapped_column(String(24), default="CALENDAR_DAYS", nullable=False)
    # CALENDAR_DAYS | WORKING_DAYS | THIRTY_DAY | NONE
    taxable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    statutory_base_included: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class SalaryStructure(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "salary_structures"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    components_json: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class EmployeeSalaryAssignment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Effective-dated immutable salary history (BR-SAL-001)."""
    __tablename__ = "employee_salary_assignments"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    structure_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("salary_structures.id"), nullable=True)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    basic_salary: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    transport_allowance: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    meal_allowance_daily: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    other_allowance: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="APPROVED", nullable=False)  # DRAFT | PENDING | APPROVED | SUPERSEDED
    requested_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class StatutoryRuleVersion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Verified & versioned statutory rules (BR-STA-001, BR-STA-002)."""
    __tablename__ = "statutory_rule_versions"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # e.g., ILL-SSC-EE, ILL-TAX-01
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    rule_type: Mapped[str] = mapped_column(String(24), nullable=False)  # EMPLOYEE_DEDUCTION | EMPLOYER_CONTRIB | TAX
    calc_method: Mapped[str] = mapped_column(String(24), default="FLAT", nullable=False)  # FLAT | BRACKETS | FIXED
    rate_pct: Mapped[Decimal] = mapped_column(Numeric(8, 4), default=Decimal("0.0000"), nullable=False)
    min_base: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    max_base: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    brackets_json: Mapped[list[dict] | None] = mapped_column(JSON, nullable=True)
    deduct_codes_from_base: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    verification_ref: Mapped[str | None] = mapped_column(String(160), nullable=True)
    test_cases_passed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="DRAFT", nullable=False)  # DRAFT | ACTIVE | RETIRED
    created_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class PayrollRun(Base, UUIDPrimaryKeyMixin, TimestampMixin, RowVersionMixin):
    """Payroll run with duplicate prevention (BR-PAY-008) & separate payment status (BR-PPM-001)."""
    __tablename__ = "payroll_runs"
    __table_args__ = (
        Index(
            "uq_payroll_run_regular_active",
            "company_id",
            "payroll_period_id",
            "scope_key",
            unique=True,
            postgresql_where=text("run_type = 'REGULAR' AND status <> 'CANCELLED'"),
        ),
    )

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    payroll_period_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_periods.id"), nullable=False, index=True)
    run_no: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    run_type: Mapped[str] = mapped_column(String(24), default="REGULAR", nullable=False)
    # REGULAR | SUPPLEMENTAL | OFF_CYCLE | REVERSAL
    scope_key: Mapped[str] = mapped_column(String(64), default="ALL", nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    exchange_rate_khr: Mapped[Decimal] = mapped_column(Numeric(14, 4), default=Decimal("4100.0000"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="DRAFT", nullable=False, index=True)
    # DRAFT | CALCULATED | SUBMITTED | APPROVED | FINALIZED | CANCELLED
    payment_status: Mapped[str] = mapped_column(String(24), default="NOT_READY", nullable=False)
    # NOT_READY | PAYMENT_PENDING | PARTIALLY_PAID | PAID
    is_stale: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    employee_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_gross: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total_net: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total_employer_contrib: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    engine_version: Mapped[str] = mapped_column(String(32), default="hpms-engine-1.0.0", nullable=False)
    results_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    preparer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    submitter_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approver_ids: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    finalizer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    finalized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    origin_run_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class PayrollRunEmployee(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Per-employee payroll result with DB CHECK net_pay = gross_pay - total_deductions (BR-PAY-004)."""
    __tablename__ = "payroll_run_employees"
    __table_args__ = (
        CheckConstraint("net_pay = gross_pay - total_deductions", name="ck_payroll_net_equals_gross_minus_ded"),
        UniqueConstraint("payroll_run_id", "employee_id", name="uq_run_employee"),
    )

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    payroll_run_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    department_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    gross_pay: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    net_pay: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    employer_contributions: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    input_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    exceptions: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    has_blocking_exception: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class PayrollItem(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "payroll_items"

    payroll_run_employee_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("payroll_run_employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    payroll_run_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(48), nullable=False)
    label: Mapped[str] = mapped_column(String(160), nullable=False)
    label_km: Mapped[str | None] = mapped_column(String(160), nullable=True)
    item_type: Mapped[str] = mapped_column(String(24), nullable=False)
    # EARNING | DEDUCTION | EMPLOYER_CONTRIB | ADJUSTMENT | INFO
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    rule_version_ref: Mapped[str | None] = mapped_column(String(64), nullable=True)
    origin_period_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    trace_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class PayrollAdjustment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Controlled corrections for finalized periods (BR-PAY-006, BR-PAY-017)."""
    __tablename__ = "payroll_adjustments"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    origin_run_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("payroll_runs.id"), nullable=True)
    target_run_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("payroll_runs.id"), nullable=True)
    origin_period_code: Mapped[str] = mapped_column(String(16), nullable=False)
    code: Mapped[str] = mapped_column(String(48), nullable=False)
    label: Mapped[str] = mapped_column(String(160), nullable=False)
    item_type: Mapped[str] = mapped_column(String(24), default="EARNING", nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="APPROVED", nullable=False)  # PENDING | APPROVED | APPLIED
    created_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class Payslip(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Versioned employee payslips (BR-PSL-001, BR-PSL-002)."""
    __tablename__ = "payslips"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    payroll_run_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_runs.id"), nullable=False, index=True)
    payroll_run_employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_run_employees.id"), nullable=False)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    payslip_no: Mapped[str] = mapped_column(String(48), nullable=False)
    period_code: Mapped[str] = mapped_column(String(16), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_reissued: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    gross_pay: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    net_pay: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    data_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PaymentBatch(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "payment_batches"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    payroll_run_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_runs.id"), nullable=False, index=True)
    batch_no: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    bank_name: Mapped[str] = mapped_column(String(120), default="ABA Bank Cambodia", nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    employee_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="DRAFT", nullable=False)
    # DRAFT | APPROVED | EXPORTED | RECONCILED
    preparer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approver_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    file_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)


class PayrollPayment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "payroll_payments"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    payment_batch_id: Mapped[str] = mapped_column(String(36), ForeignKey("payment_batches.id", ondelete="CASCADE"), nullable=False, index=True)
    payroll_run_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_runs.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)
    # PENDING | PAID | FAILED | REISSUED
    failure_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
    reissue_of_payment_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PayrollJournalEntry(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Double-entry payroll accounting journal for trial balance equality (Debit == Credit)."""
    __tablename__ = "payroll_journal_entries"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    payroll_run_id: Mapped[str] = mapped_column(String(36), ForeignKey("payroll_runs.id"), nullable=False, index=True)
    entry_no: Mapped[str] = mapped_column(String(48), nullable=False)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    account_code: Mapped[str] = mapped_column(String(32), nullable=False)
    account_name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    debit: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    credit: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
