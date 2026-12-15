from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    JSON,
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
from app.models.base import RowVersionMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Employee(Base, UUIDPrimaryKeyMixin, TimestampMixin, RowVersionMixin):
    """Core employee master record (BR-EMP-001 unique code, BR-SEC-003 encrypted bank/ID)."""
    __tablename__ = "employees"
    __table_args__ = (UniqueConstraint("company_id", "employee_code", name="uq_employee_company_code"),)

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("branches.id"), nullable=True, index=True)
    department_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("departments.id"), nullable=True, index=True)
    position_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("positions.id"), nullable=True)
    cost_centre_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("cost_centres.id"), nullable=True)
    manager_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("employees.id"), nullable=True)

    employee_code: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    full_name_km: Mapped[str | None] = mapped_column(String(160), nullable=True)
    gender: Mapped[str | None] = mapped_column(String(16), nullable=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    work_email: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    work_phone: Mapped[str | None] = mapped_column(String(48), nullable=True)
    personal_phone: Mapped[str | None] = mapped_column(String(48), nullable=True)
    home_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    emergency_contact: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Restricted encrypted fields (NFR-SEC-010)
    national_id_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    tax_id_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    nssf_no_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    bank_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    bank_account_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    bank_account_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    payment_method: Mapped[str] = mapped_column(String(24), default="BANK_TRANSFER", nullable=False)

    employment_type: Mapped[str] = mapped_column(String(32), default="PERMANENT", nullable=False)
    pay_basis: Mapped[str] = mapped_column(String(24), default="SALARIED", nullable=False)  # SALARIED | HOURLY | DAILY
    pay_currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE", nullable=False, index=True)
    # ONBOARDING | PROBATION | ACTIVE | ON_LEAVE | SUSPENDED | RESIGNED | TERMINATED | RETIRED | CONTRACT_EXPIRED
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    probation_end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_working_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    payroll_hold: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class EmployeeAssignment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "employee_assignments"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("branches.id"), nullable=True)
    department_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("departments.id"), nullable=True)
    position_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("positions.id"), nullable=True)
    cost_centre_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("cost_centres.id"), nullable=True)
    allocation_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("100.00"), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class EmploymentContract(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "employment_contracts"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    contract_no: Mapped[str] = mapped_column(String(48), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    contract_type: Mapped[str] = mapped_column(String(32), default="UDC", nullable=False)  # UDC | FDC | INTERN | CONSULTANT
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    probation_months: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    base_salary: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="ACTIVE", nullable=False)  # DRAFT | ACTIVE | SUPERSEDED | EXPIRED | TERMINATED
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class EmployeeStatusHistory(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "employee_status_history"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    from_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    to_status: Mapped[str] = mapped_column(String(32), nullable=False)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    reason_category: Mapped[str | None] = mapped_column(String(48), nullable=True)
    reason_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    changed_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class BankChangeRequest(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "bank_change_requests"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    requested_by: Mapped[str] = mapped_column(String(36), nullable=False)
    new_bank_name: Mapped[str] = mapped_column(String(120), nullable=False)
    new_account_name: Mapped[str] = mapped_column(String(160), nullable=False)
    new_account_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)  # PENDING | APPROVED | REJECTED
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    near_payment_alert: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class JobVacancy(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "job_vacancies"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("branches.id"), nullable=True)
    department_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("departments.id"), nullable=True)
    position_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("positions.id"), nullable=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    title_km: Mapped[str | None] = mapped_column(String(160), nullable=True)
    employment_type: Mapped[str] = mapped_column(String(32), default="PERMANENT", nullable=False)
    location: Mapped[str] = mapped_column(String(120), default="Phnom Penh", nullable=False)
    headcount: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    salary_range_display: Mapped[str | None] = mapped_column(String(80), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="OPEN", nullable=False)  # DRAFT | APPROVED | OPEN | CLOSED
    closing_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class JobApplication(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "job_applications"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    vacancy_id: Mapped[str] = mapped_column(String(36), ForeignKey("job_vacancies.id"), nullable=False, index=True)
    applicant_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(160), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(48), nullable=True)
    source: Mapped[str] = mapped_column(String(48), default="CAREERS_PORTAL", nullable=False)
    stage: Mapped[str] = mapped_column(String(32), default="APPLIED", nullable=False)
    # APPLIED | SCREENING | INTERVIEW | OFFER | HIRED | REJECTED
    cover_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_salary_usd: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)


class OnboardingChecklist(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "onboarding_checklists"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    checklist_type: Mapped[str] = mapped_column(String(24), default="ONBOARDING", nullable=False)  # ONBOARDING | OFFBOARDING
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    owner_role: Mapped[str] = mapped_column(String(32), default="HROFF", nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)  # PENDING | IN_PROGRESS | COMPLETED
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class EmployeeDocument(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "employee_documents"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    doc_type: Mapped[str] = mapped_column(String(48), nullable=False)
    classification: Mapped[str] = mapped_column(String(24), default="CONFIDENTIAL", nullable=False)
    # PUBLIC | INTERNAL | CONFIDENTIAL | RESTRICTED
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    uploaded_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class BenefitPlan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "benefit_plans"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(48), default="HEALTH_INSURANCE", nullable=False)
    employer_cost_usd: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    employee_contrib_usd: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class EmployeeBenefit(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "employee_benefits"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    plan_id: Mapped[str] = mapped_column(String(36), ForeignKey("benefit_plans.id"), nullable=False)
    enrolled_from: Mapped[date] = mapped_column(Date, nullable=False)
    enrolled_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="ACTIVE", nullable=False)


class PerformanceReview(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "performance_reviews"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    cycle_name: Mapped[str] = mapped_column(String(80), nullable=False)
    reviewer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    rating: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    stage: Mapped[str] = mapped_column(String(24), default="SELF_REVIEW", nullable=False)
    # SELF_REVIEW | MANAGER_REVIEW | CALIBRATION | COMPLETED
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)


class TrainingCourse(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "training_courses"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    provider: Mapped[str | None] = mapped_column(String(120), nullable=True)
    duration_hours: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=Decimal("8.00"), nullable=False)
    cost_usd: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class EmployeeTrainingRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "employee_training_records"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    course_id: Mapped[str] = mapped_column(String(36), ForeignKey("training_courses.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="ENROLLED", nullable=False)  # ENROLLED | COMPLETED | EXPIRED
    completed_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    certificate_expiry: Mapped[date | None] = mapped_column(Date, nullable=True)


class EmployeeLoan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Employee advances & loans (BR-LON-001 deduction authorisation, BR-LON-002 balance integrity)."""
    __tablename__ = "employee_loans"

    company_id: Mapped[str] = mapped_column(String(36), ForeignKey("companies.id"), nullable=False, index=True)
    employee_id: Mapped[str] = mapped_column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    loan_no: Mapped[str] = mapped_column(String(48), nullable=False)
    loan_type: Mapped[str] = mapped_column(String(32), default="SALARY_ADVANCE", nullable=False)
    principal_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    monthly_installment: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    outstanding_balance: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    deduction_authorized: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    authorized_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)
    # PENDING | APPROVED | ACTIVE | PAID_OFF | REJECTED
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class LoanRepayment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "loan_repayments"

    loan_id: Mapped[str] = mapped_column(String(36), ForeignKey("employee_loans.id"), nullable=False, index=True)
    payroll_run_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    repayment_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="PAID", nullable=False)  # PAID | DEFERRED | ADJUSTED
