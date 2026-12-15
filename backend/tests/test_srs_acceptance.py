"""End-to-end SRS Acceptance & Payroll Engine Test Suite (TC-001..TC-038, BR-*, SEC-*)."""

from datetime import date, datetime, timezone
from decimal import Decimal

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base, get_db
from app.main import app
from app.services.payroll_engine.engine import (
    EmployeePeriodInput,
    LoanInstallmentInput,
    OvertimeEntryInput,
    SalarySegmentInput,
    StatutoryRuleInput,
    calculate_employee_payroll,
    round_overtime_minutes,
)
from app.services.seed import seed_database


# ---------------------------------------------------------------------------
# 1. PURE PAYROLL ENGINE TESTS (Section 15.14 Worked Example + Edge Cases)
# ---------------------------------------------------------------------------
def test_srs_worked_example_tc010():
    """Exact verification of SRS Section 15.14 Worked Example (Employee E-00125, June 2027)."""
    rules = [
        StatutoryRuleInput(
            code="ILL-SSC-EE",
            name="Social Security Employee",
            rule_type="EMPLOYEE_DEDUCTION",
            calc_method="FLAT",
            rate_pct=Decimal("2"),
            min_base=None,
            max_base=Decimal("1000.00"),
            brackets=None,
            deduct_codes_from_base=[],
            version_ref="ILL-SSC-EE-v1",
            status="ACTIVE",
        ),
        StatutoryRuleInput(
            code="ILL-SSC-ER",
            name="Social Security Employer",
            rule_type="EMPLOYER_CONTRIB",
            calc_method="FLAT",
            rate_pct=Decimal("3"),
            min_base=None,
            max_base=Decimal("1000.00"),
            brackets=None,
            deduct_codes_from_base=[],
            version_ref="ILL-SSC-ER-v1",
            status="ACTIVE",
        ),
        StatutoryRuleInput(
            code="ILL-TAX-01",
            name="Progressive Salary Tax",
            rule_type="TAX",
            calc_method="BRACKETS",
            rate_pct=Decimal("0"),
            min_base=None,
            max_base=None,
            brackets=[
                {"lower": 0, "upper": 500, "rate_pct": 0},
                {"lower": 500, "upper": 1000, "rate_pct": 5},
                {"lower": 1000, "upper": None, "rate_pct": 10},
            ],
            deduct_codes_from_base=["ILL-SSC-EE"],
            version_ref="ILL-TAX-01-v1",
            status="ACTIVE",
        ),
    ]
    inp = EmployeePeriodInput(
        employee_id="emp-125",
        employee_code="E-00125",
        period_start=date(2027, 6, 1),
        period_end=date(2027, 6, 30),
        hire_date=date(2025, 1, 1),
        last_working_date=None,
        currency="USD",
        proration_method="CALENDAR_DAYS",
        monthly_standard_hours=Decimal("208"),
        salary_segments=[
            SalarySegmentInput(
                version_no=1,
                effective_from=date(2025, 1, 1),
                effective_to=date(2027, 6, 15),
                basic_salary=Decimal("600.00"),
                transport_allowance=Decimal("100.00"),
                meal_allowance_daily=Decimal("2.50"),
            ),
            SalarySegmentInput(
                version_no=2,
                effective_from=date(2027, 6, 16),
                effective_to=None,
                basic_salary=Decimal("720.00"),
                transport_allowance=Decimal("100.00"),
                meal_allowance_daily=Decimal("2.50"),
            ),
        ],
        days_worked=20,
        unpaid_leave_days=Decimal("1"),
        overtime_entries=[
            OvertimeEntryInput(
                work_date=date(2027, 6, 24),
                category="ORDINARY_DAY",
                eligible_hours=Decimal("6"),
                multiplier=Decimal("1.5"),
                rule_version_ref="ILL-OT-ORD-v1",
            )
        ],
        statutory_rules=rules,
        loan_installments=[
            LoanInstallmentInput(
                loan_no="LN-001",
                installment_amount=Decimal("50.00"),
                outstanding_balance=Decimal("200.00"),
                deduction_authorized=True,
            )
        ],
    )
    res = calculate_employee_payroll(inp)
    assert res.has_blocking_exception is False
    assert res.gross_pay == Decimal("817.15")
    assert res.total_deductions == Decimal("81.38")
    assert res.net_pay == Decimal("735.77")
    assert res.employer_contributions == Decimal("24.51")
    assert res.gross_pay - res.total_deductions == res.net_pay


def test_proration_joiner_and_leaver_tc008_tc009():
    joiner = calculate_employee_payroll(
        EmployeePeriodInput(
            employee_id="j1",
            employee_code="E-J1",
            period_start=date(2027, 6, 1),
            period_end=date(2027, 6, 30),
            hire_date=date(2027, 6, 11),
            last_working_date=None,
            currency="USD",
            proration_method="CALENDAR_DAYS",
            monthly_standard_hours=Decimal("208"),
            salary_segments=[SalarySegmentInput(1, date(2027, 6, 11), None, Decimal("900.00"))],
            days_worked=0,
        )
    )
    assert joiner.gross_pay == Decimal("600.00")

    leaver = calculate_employee_payroll(
        EmployeePeriodInput(
            employee_id="l1",
            employee_code="E-L1",
            period_start=date(2027, 6, 1),
            period_end=date(2027, 6, 30),
            hire_date=date(2025, 1, 1),
            last_working_date=date(2027, 6, 15),
            currency="USD",
            proration_method="CALENDAR_DAYS",
            monthly_standard_hours=Decimal("208"),
            salary_segments=[SalarySegmentInput(1, date(2025, 1, 1), None, Decimal("900.00"))],
            days_worked=0,
        )
    )
    assert leaver.gross_pay == Decimal("450.00")


def test_overtime_rounding_tc006():
    assert round_overtime_minutes(130, 30, 15) == Decimal("2.00")
    assert round_overtime_minutes(25, 30, 15) == Decimal("0.00")


def test_negative_net_pay_and_unauthorised_loan_tc023_tc024():
    res_neg = calculate_employee_payroll(
        EmployeePeriodInput(
            employee_id="neg",
            employee_code="E-NEG",
            period_start=date(2027, 6, 1),
            period_end=date(2027, 6, 30),
            hire_date=date(2025, 1, 1),
            last_working_date=None,
            currency="USD",
            proration_method="CALENDAR_DAYS",
            monthly_standard_hours=Decimal("208"),
            salary_segments=[SalarySegmentInput(1, date(2025, 1, 1), None, Decimal("200.00"))],
            days_worked=0,
            loan_installments=[
                LoanInstallmentInput("LN-NEG", Decimal("260.00"), Decimal("500.00"), True)
            ],
        )
    )
    assert res_neg.has_blocking_exception is True
    assert any(e.code == "NEGATIVE_NET_PAY" for e in res_neg.exceptions)

    res_unauth = calculate_employee_payroll(
        EmployeePeriodInput(
            employee_id="unauth",
            employee_code="E-UA",
            period_start=date(2027, 6, 1),
            period_end=date(2027, 6, 30),
            hire_date=date(2025, 1, 1),
            last_working_date=None,
            currency="USD",
            proration_method="CALENDAR_DAYS",
            monthly_standard_hours=Decimal("208"),
            salary_segments=[SalarySegmentInput(1, date(2025, 1, 1), None, Decimal("500.00"))],
            days_worked=0,
            loan_installments=[
                LoanInstallmentInput("LN-UA", Decimal("50.00"), Decimal("200.00"), False)
            ],
        )
    )
    assert res_unauth.total_deductions == Decimal("0.00")
    assert any(e.code == "MISSING_DEDUCTION_AUTHORISATION" for e in res_unauth.exceptions)


# ---------------------------------------------------------------------------
# 2. FULL API INTEGRATION TESTS (Auth, RBAC, SoD, Payroll Lifecycle, Audit)
# ---------------------------------------------------------------------------
@pytest_asyncio.fixture
async def client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as s:
        await seed_database(s)

    async def override_get_db():
        async with session_factory() as s:
            yield s

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
    await engine.dispose()


async def _login(client: AsyncClient, email: str) -> str:
    resp = await client.post("/api/v1/auth/login", json={"identifier": email, "password": "Admin@1234"})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.mark.asyncio
async def test_public_storefront_and_application(client: AsyncClient):
    res = await client.get("/api/v1/public/storefront")
    assert res.status_code == 200
    data = res.json()
    assert data["company"]["code"] == "MEG-KH"
    assert len(data["vacancies"]) >= 3
    vac_id = data["vacancies"][0]["id"]
    apply_res = await client.post(
        f"/api/v1/public/vacancies/{vac_id}/apply",
        json={"applicant_name": "Test Candidate", "email": "candidate@example.com"},
    )
    assert apply_res.status_code == 201


@pytest.mark.asyncio
async def test_rbac_duplicate_emp_and_sod_controls(client: AsyncClient):
    hroff_token = await _login(client, "hroff@hpms.local")
    # TC-002: Duplicate employee ID rejected
    dup = await client.post(
        "/api/v1/employees",
        headers={"Authorization": f"Bearer {hroff_token}"},
        json={
            "employee_code": "E-00125",
            "first_name": "Dup",
            "last_name": "User",
            "work_email": "dup@hpms.local",
            "hire_date": "2026-12-01",
        },
    )
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "DUPLICATE_EMPLOYEE_ID"

    # TC-003: HR Officer cannot access payroll runs (403)
    pay_denied = await client.get("/api/v1/payroll/runs", headers={"Authorization": f"Bearer {hroff_token}"})
    assert pay_denied.status_code == 403

    # SEC-004: Spoofed PDF upload rejected with ERR_INVALID_FILE_SIGNATURE
    emps = (await client.get("/api/v1/employees", headers={"Authorization": f"Bearer {hroff_token}"})).json()
    bad_upload = await client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {hroff_token}"},
        data={"employee_id": emps[0]["id"], "doc_type": "CONTRACT"},
        files={"file": ("spoofed.pdf", b"NOT_A_REAL_PDF_HEADER", "application/pdf")},
    )
    assert bad_upload.status_code == 400
    assert bad_upload.json()["error"]["code"] == "ERR_INVALID_FILE_SIGNATURE"


@pytest.mark.asyncio
async def test_full_payroll_lifecycle_sod_and_journal(client: AsyncClient):
    payoff_token = await _login(client, "payoff@hpms.local")
    paymgr_token = await _login(client, "paymgr@hpms.local")
    hrdir_token = await _login(client, "hrdir@hpms.local")

    # Find open Dec 2026 period
    periods = (await client.get("/api/v1/payroll/periods", headers={"Authorization": f"Bearer {payoff_token}"})).json()
    open_p = next(p for p in periods if p["status"] == "OPEN")

    # Create regular run
    run_res = await client.post(
        "/api/v1/payroll/runs",
        headers={"Authorization": f"Bearer {payoff_token}"},
        json={"payroll_period_id": open_p["id"], "run_type": "REGULAR"},
    )
    assert run_res.status_code == 201
    run_id = run_res.json()["id"]

    # TC-012: Duplicate regular run returns 409
    dup_run = await client.post(
        "/api/v1/payroll/runs",
        headers={"Authorization": f"Bearer {payoff_token}"},
        json={"payroll_period_id": open_p["id"], "run_type": "REGULAR"},
    )
    assert dup_run.status_code == 409
    assert dup_run.json()["error"]["code"] == "DUPLICATE_PAYROLL_RUN"

    # Calculate & Submit
    calc = await client.post(f"/api/v1/payroll/runs/{run_id}/calculate", headers={"Authorization": f"Bearer {payoff_token}"})
    assert calc.status_code == 200
    assert calc.json()["total_net"] > 0

    sub = await client.post(f"/api/v1/payroll/runs/{run_id}/submit", headers={"Authorization": f"Bearer {paymgr_token}"})
    assert sub.status_code == 200

    # Approve by HR Director (SoD: != preparer)
    appr = await client.post(f"/api/v1/payroll/runs/{run_id}/approve", headers={"Authorization": f"Bearer {hrdir_token}"})
    assert appr.status_code == 200

    # Finalize by Payroll Manager (SoD: != preparer)
    fin = await client.post(f"/api/v1/payroll/runs/{run_id}/finalize", headers={"Authorization": f"Bearer {paymgr_token}"})
    assert fin.status_code == 200
    assert fin.json()["status"] == "FINALIZED"
    assert fin.json()["payment_status"] == "PAYMENT_PENDING"

    # TC-015: Finalized run cannot be recalculated
    recalc = await client.post(f"/api/v1/payroll/runs/{run_id}/calculate", headers={"Authorization": f"Bearer {payoff_token}"})
    assert recalc.status_code == 409
    assert recalc.json()["error"]["code"] == "RUN_FINALIZED"

    # Double-entry journal is balanced (Debit == Credit)
    journal = (await client.get("/api/v1/payroll/journal", headers={"Authorization": f"Bearer {paymgr_token}"})).json()
    assert journal["balanced"] is True
    assert journal["difference"] == 0.0

    # TC-020: Audit hash chain valid
    auditor_token = await _login(client, "auditor@hpms.local")
    chain = (await client.get("/api/v1/settings/audit-logs/verify", headers={"Authorization": f"Bearer {auditor_token}"})).json()
    assert chain["valid"] is True
    assert chain["total_entries"] >= 3


@pytest.mark.asyncio
async def test_statutory_rule_activation_sod_tc038(client: AsyncClient):
    paymgr_token = await _login(client, "paymgr@hpms.local")
    owner_token = await _login(client, "owner@hpms.local")

    # Draft without verification_ref
    r1 = await client.post(
        "/api/v1/payroll/statutory-rules",
        headers={"Authorization": f"Bearer {paymgr_token}"},
        json={
            "code": "ILL-TEST-01",
            "name": "Test Rule",
            "rule_type": "EMPLOYEE_DEDUCTION",
            "calc_method": "FLAT",
            "rate_pct": "1.5",
            "effective_from": "2027-01-01",
        },
    )
    assert r1.status_code == 201
    rid1 = r1.json()["id"]
    act_fail = await client.post(f"/api/v1/payroll/statutory-rules/{rid1}/activate", headers={"Authorization": f"Bearer {owner_token}"})
    assert act_fail.status_code == 400
    assert act_fail.json()["error"]["code"] == "VERIFICATION_REQUIRED"

    # Draft with verification_ref + passed tests
    r2 = await client.post(
        "/api/v1/payroll/statutory-rules",
        headers={"Authorization": f"Bearer {paymgr_token}"},
        json={
            "code": "ILL-TEST-02",
            "name": "Verified Rule",
            "rule_type": "EMPLOYEE_DEDUCTION",
            "calc_method": "FLAT",
            "rate_pct": "1.5",
            "effective_from": "2027-01-01",
            "verification_ref": "VER-2027-001",
            "test_cases_passed": True,
        },
    )
    rid2 = r2.json()["id"]
    # Same user blocked by SoD
    same_user = await client.post(f"/api/v1/payroll/statutory-rules/{rid2}/activate", headers={"Authorization": f"Bearer {paymgr_token}"})
    assert same_user.status_code == 403
    assert same_user.json()["error"]["code"] == "SOD_VIOLATION"
    # Second approver succeeds
    ok = await client.post(f"/api/v1/payroll/statutory-rules/{rid2}/activate", headers={"Authorization": f"Bearer {owner_token}"})
    assert ok.status_code == 200
    assert ok.json()["status"] == "ACTIVE"
