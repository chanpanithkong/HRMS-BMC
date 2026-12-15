from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class WorkSchedule(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "work_schedules"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    start_time: Mapped[str] = mapped_column(String(8), default="08:00", nullable=False)
    end_time: Mapped[str] = mapped_column(String(8), default="17:00", nullable=False)
    break_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    is_overnight: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    working_days_mask: Mapped[str] = mapped_column(String(32), default="MON,TUE,WED,THU,FRI", nullable=False)
    monthly_standard_hours: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("208.00"), nullable=False)


class ShiftAssignment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "shift_assignments"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    schedule_id: Mapped[str] = mapped_column(String(36), ForeignKey("work_schedules.id"), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)


class AttendanceEvent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Immutable raw attendance punches (BR-ATT-003 duplicate protection)."""
    __tablename__ = "attendance_events"
    __table_args__ = (UniqueConstraint("source", "source_event_id", name="uq_att_event_source"),)

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(32), default="ESS_WEB", nullable=False)
    source_event_id: Mapped[str] = mapped_column(String(120), nullable=False)
    event_type: Mapped[str] = mapped_column(String(16), nullable=False)  # CHECK_IN | CHECK_OUT
    event_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class AttendanceRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Versioned daily attendance linked to employee & schedule (BR-ATT-001, BR-ATT-004, BR-ATT-006)."""
    __tablename__ = "attendance_records"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    schedule_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("work_schedules.id"), nullable=True)
    work_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    check_in: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    check_out: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    worked_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    late_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    early_leave_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    night_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="PRESENT", nullable=False)
    # PRESENT | LATE | ABSENT | LEAVE | HOLIDAY | REST | INCOMPLETE
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    correction_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class AttendanceCorrection(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "attendance_corrections"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    attendance_record_id: Mapped[str] = mapped_column(String(36), ForeignKey("attendance_records.id"), nullable=False)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    requested_by: Mapped[str] = mapped_column(String(36), nullable=False)
    requested_check_in: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    requested_check_out: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)  # PENDING | APPROVED | REJECTED
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class LeavePolicy(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "leave_policies"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(120), nullable=True)
    annual_entitlement_days: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("18.00"), nullable=False)
    is_paid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    allow_negative_balance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    count_mode: Mapped[str] = mapped_column(String(24), default="WORKING_DAYS", nullable=False)  # WORKING_DAYS | CALENDAR_DAYS
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class LeaveRequest(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "leave_requests"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    policy_id: Mapped[str] = mapped_column(String(36), ForeignKey("leave_policies.id"), nullable=False)
    requested_by: Mapped[str] = mapped_column(String(36), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    days_count: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)
    # PENDING | APPROVED | REJECTED | CANCELLED
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class LeaveTransaction(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Ledger-based leave balance (BR-LEV-001: balance = sum of transactions)."""
    __tablename__ = "leave_transactions"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    policy_id: Mapped[str] = mapped_column(String(36), ForeignKey("leave_policies.id"), nullable=False)
    leave_request_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("leave_requests.id"), nullable=True)
    txn_type: Mapped[str] = mapped_column(String(24), nullable=False)
    # OPENING | ACCRUAL | TAKEN | CANCEL | ADJUSTMENT | ENCASHMENT | EXPIRY
    days_delta: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class OvertimeRule(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Configured & verified overtime multipliers (BR-OVT-004: no hard-coded multipliers)."""
    __tablename__ = "overtime_rules"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="ORDINARY_DAY", nullable=False)
    # ORDINARY_DAY | NIGHT | REST_DAY | PUBLIC_HOLIDAY
    multiplier: Mapped[Decimal] = mapped_column(Numeric(6, 4), nullable=False)
    min_threshold_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    rounding_block_minutes: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    verification_ref: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="ACTIVE", nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)


class OvertimeRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Distinct recorded, approved, eligible & paid overtime hours (BR-OVT-001, BR-OVT-002)."""
    __tablename__ = "overtime_records"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    rule_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("overtime_rules.id"), nullable=True)
    work_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(32), default="ORDINARY_DAY", nullable=False)
    recorded_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rounded_hours: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("0.00"), nullable=False)
    approved_hours: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("0.00"), nullable=False)
    eligible_hours: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("0.00"), nullable=False)
    paid_hours: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("0.00"), nullable=False)
    requested_by: Mapped[str] = mapped_column(String(36), nullable=False)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)  # PENDING | APPROVED | REJECTED
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
