"""Idempotent database seeder for HPMS (12 months of realistic HR & Payroll data)."""

import asyncio
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.rbac import DEFAULT_RBAC_MATRIX, ROLE_DEFINITIONS
from app.core.security import compute_canonical_hash, encrypt_field, hash_password
from app.models.hr import (
    BenefitPlan,
    Employee,
    EmployeeAssignment,
    EmployeeBenefit,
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
from app.models.iam import (
    Branch,
    Company,
    CostCentre,
    Department,
    DocumentSequence,
    ExchangeRate,
    HolidayCalendar,
    HolidayDate,
    Notification,
    Position,
    Role,
    RolePermission,
    User,
)
from app.models.payroll import (
    EmployeeSalaryAssignment,
    PaymentBatch,
    PayrollCalendar,
    PayrollComponent,
    PayrollItem,
    PayrollJournalEntry,
    PayrollPayment,
    PayrollPeriod,
    PayrollRun,
    PayrollRunEmployee,
    Payslip,
    SalaryStructure,
    StatutoryRuleVersion,
)
from app.models.time import (
    AttendanceRecord,
    LeavePolicy,
    LeaveRequest,
    LeaveTransaction,
    OvertimeRecord,
    OvertimeRule,
    ShiftAssignment,
    WorkSchedule,
)
from app.services.audit_service import record_audit
from app.services.payroll_engine.engine import (
    EmployeePeriodInput,
    LoanInstallmentInput,
    SalarySegmentInput,
    StatutoryRuleInput,
    calculate_employee_payroll,
)


async def seed_database(db: AsyncSession) -> None:
    existing = (await db.execute(select(Company).where(Company.code == "MEG-KH"))).scalar_one_or_none()
    if existing:
        return

    # 1. Company
    company = Company(
        code="MEG-KH",
        name="Mekong Enterprise Group Co., Ltd.",
        name_km="ក្រុមហ៊ុន មេគង្គ អ៊ិនធើប្រាយ គ្រុប",
        name_zh="湄公河企业集团有限公司",
        registration_no="Co. 2026/00841 KH",
        tax_id="K001-902600841",
        nssf_id="NSSF-PP-00841",
        base_currency="USD",
        secondary_currency="KHR",
        timezone="Asia/Phnom_Penh",
        phone="+855 23 884 900",
        email="hr@mekongenterprise.com.kh",
        address="No. 168 Preah Norodom Blvd, Khan Chamkar Mon, Phnom Penh, Cambodia",
        reduced_sod_mode=False,
        default_proration_method="CALENDAR_DAYS",
    )
    db.add(company)
    await db.flush()

    # 2. Branches
    br_pp = Branch(
        company_id=company.id,
        code="PP-HQ",
        name="Phnom Penh Headquarters",
        name_km="ការិយាល័យកណ្តាល ភ្នំពេញ",
        name_zh="金边总部",
        city="Phnom Penh",
        address="168 Preah Norodom Blvd, Phnom Penh",
        phone="+855 23 884 900",
        is_headquarters=True,
    )
    br_sr = Branch(
        company_id=company.id,
        code="SR-01",
        name="Siem Reap Regional Branch",
        name_km="សាខាខេត្តសៀមរាប",
        name_zh="暹粒分公司",
        city="Siem Reap",
        address="National Road 6, Krong Siem Reap",
        phone="+855 63 964 210",
    )
    br_shv = Branch(
        company_id=company.id,
        code="SHV-02",
        name="Sihanoukville Port Branch",
        name_km="សាខាខេត្តព្រះសីហនុ",
        name_zh="西哈努克港分公司",
        city="Preah Sihanouk",
        address="Ekareach Street, Sihanoukville",
        phone="+855 34 933 820",
    )
    db.add_all([br_pp, br_sr, br_shv])
    await db.flush()

    # 3. Departments
    dept_defs = [
        ("D-EXEC", "Executive Office", "ការិយាល័យប្រតិបត្តិ", "总裁办", br_pp.id),
        ("D-HR", "Human Resources", "នាយកដ្ឋានធនធានមនុស្ស", "人力资源部", br_pp.id),
        ("D-FIN", "Finance & Payroll", "នាយកដ្ឋានហិរញ្ញវត្ថុ និងប្រាក់បៀវត្ស", "财务与薪酬部", br_pp.id),
        ("D-ENG", "Engineering & IT", "នាយកដ្ឋានវិស្វកម្ម និងព័ត៌មានវិទ្យា", "工程与信息技术部", br_pp.id),
        ("D-SALES", "Commercial & Sales", "នាយកដ្ឋានលក់ និងទីផ្សារ", "商业与销售部", br_sr.id),
        ("D-OPS", "Operations & Logistics", "នាយកដ្ឋានប្រតិបត្តិការ", "运营与物流部", br_shv.id),
    ]
    depts: dict[str, Department] = {}
    for code, name, name_km, name_zh, bid in dept_defs:
        d = Department(company_id=company.id, branch_id=bid, code=code, name=name, name_km=name_km, name_zh=name_zh)
        db.add(d)
        depts[code] = d
    await db.flush()

    # 4. Cost Centres
    cc_defs = [
        ("CC-100", "Corporate Overhead", "6100"),
        ("CC-200", "Technology & Product", "6200"),
        ("CC-300", "Commercial & Sales", "6300"),
        ("CC-400", "Branch Operations", "6400"),
    ]
    ccs: dict[str, CostCentre] = {}
    for code, name, gl in cc_defs:
        cc = CostCentre(company_id=company.id, code=code, name=name, gl_account_prefix=gl)
        db.add(cc)
        ccs[code] = cc
    await db.flush()

    # 5. Positions
    pos_defs = [
        ("P-CEO", "Managing Director", "នាយកគ្រប់គ្រង", "G10", Decimal("3500"), Decimal("5000"), "D-EXEC"),
        ("P-HRDIR", "HR Director", "នាយកធនធានមនុស្ស", "G9", Decimal("2200"), Decimal("3200"), "D-HR"),
        ("P-HRMGR", "HR Manager", "ប្រធានគ្រប់គ្រងធនធានមនុស្ស", "G7", Decimal("1400"), Decimal("2000"), "D-HR"),
        ("P-HROFF", "HR Officer", "មន្ត្រីធនធានមនុស្ស", "G5", Decimal("650"), Decimal("1000"), "D-HR"),
        ("P-PAYMGR", "Payroll Manager", "ប្រធានគ្រប់គ្រងប្រាក់បៀវត្ស", "G7", Decimal("1500"), Decimal("2200"), "D-FIN"),
        ("P-PAYOFF", "Payroll Officer", "មន្ត្រីប្រាក់បៀវត្ស", "G5", Decimal("750"), Decimal("1100"), "D-FIN"),
        ("P-FINOFF", "Finance Officer", "មន្ត្រីហិរញ្ញវត្ថុ", "G6", Decimal("900"), Decimal("1400"), "D-FIN"),
        ("P-SWE", "Senior Software Engineer", "វិស្វករកម្មវិធីជាន់ខ្ពស់", "G7", Decimal("1400"), Decimal("2400"), "D-ENG"),
        ("P-SALES", "Sales Representative", "បុគ្គលិកលក់", "G5", Decimal("600"), Decimal("1000"), "D-SALES"),
        ("P-OPS", "Operations Supervisor", "អ្នកគ្រប់គ្រងប្រតិបត្តិការ", "G6", Decimal("800"), Decimal("1300"), "D-OPS"),
    ]
    positions: dict[str, Position] = {}
    for code, title, title_km, grade, mn, mx, dcode in pos_defs:
        p = Position(
            company_id=company.id,
            department_id=depts[dcode].id,
            code=code,
            title=title,
            title_km=title_km,
            grade=grade,
            min_salary_usd=mn,
            max_salary_usd=mx,
        )
        db.add(p)
        positions[code] = p
    await db.flush()

    # 6. Roles & Default RBAC Matrix
    roles: dict[str, Role] = {}
    for rdef in ROLE_DEFINITIONS:
        r = Role(
            company_id=company.id,
            code=rdef["code"],
            name=rdef["name"],
            description=rdef["description"],
            data_scope=rdef["scope"],
            is_system=True,
        )
        db.add(r)
        roles[rdef["code"]] = r
    await db.flush()

    for rcode, mod_map in DEFAULT_RBAC_MATRIX.items():
        role_obj = roles[rcode]
        for mcode, acts in mod_map.items():
            db.add(RolePermission(role_id=role_obj.id, module_code=mcode, actions=acts))
    await db.flush()

    # 7. Exchange Rate & Holiday Calendar
    db.add(
        ExchangeRate(
            company_id=company.id,
            base_currency="USD",
            quote_currency="KHR",
            rate=Decimal("4100.0000"),
            effective_date=date(2026, 1, 1),
            source="National Bank of Cambodia Reference",
        )
    )
    for yr in (2026, 2027):
        hcal = HolidayCalendar(company_id=company.id, year=yr, name=f"Cambodia Public Holidays {yr}", is_approved=True)
        db.add(hcal)
        await db.flush()
        holidays = [
            (date(yr, 1, 1), "International New Year", "ទិវាចូលឆ្នាំសកល"),
            (date(yr, 1, 7), "Victory Over Genocide Day", "ទិវាជ័យជម្នះលើរបបប្រល័យពូជសាសន៍"),
            (date(yr, 3, 8), "International Women's Day", "ទិវាអន្តរជាតិនារី"),
            (date(yr, 4, 14), "Khmer New Year Day 1", "ពិធីបុណ្យចូលឆ្នាំថ្មី ប្រពៃណីជាតិ"),
            (date(yr, 4, 15), "Khmer New Year Day 2", "ពិធីបុណ្យចូលឆ្នាំថ្មី ប្រពៃណីជាតិ"),
            (date(yr, 4, 16), "Khmer New Year Day 3", "ពិធីបុណ្យចូលឆ្នាំថ្មី ប្រពៃណីជាតិ"),
            (date(yr, 5, 1), "International Labour Day", "ទិវាពលកម្មអន្តរជាតិ"),
            (date(yr, 5, 14), "King's Birthday", "ព្រះរាជពិធីបុណ្យចម្រើនព្រះជន្ម"),
            (date(yr, 9, 24), "Constitutional Day", "ទិវាប្រកាសរដ្ឋធម្មនុញ្ញ"),
            (date(yr, 11, 9), "Independence Day", "ទិវាបុណ្យឯករាជ្យជាតិ"),
        ]
        for hdate, hname, hkm in holidays:
            db.add(HolidayDate(calendar_id=hcal.id, holiday_date=hdate, name=hname, name_km=hkm))

    # 8. Work Schedules, Leave Policies, Overtime Rules
    ws_std = WorkSchedule(
        company_id=company.id,
        code="SCH-STD",
        name="Standard Office Shift (08:00-17:00)",
        start_time="08:00",
        end_time="17:00",
        break_minutes=60,
        monthly_standard_hours=Decimal("208.00"),
    )
    ws_night = WorkSchedule(
        company_id=company.id,
        code="SCH-NIGHT",
        name="Overnight Operations Shift (22:00-06:00)",
        start_time="22:00",
        end_time="06:00",
        break_minutes=0,
        is_overnight=True,
        monthly_standard_hours=Decimal("208.00"),
    )
    db.add_all([ws_std, ws_night])
    await db.flush()

    lp_annual = LeavePolicy(
        company_id=company.id,
        code="AL",
        name="Annual Leave",
        name_km="ការឈប់សម្រាកប្រចាំឆ្នាំ",
        annual_entitlement_days=Decimal("18.00"),
        is_paid=True,
        allow_negative_balance=False,
        count_mode="WORKING_DAYS",
    )
    lp_sick = LeavePolicy(
        company_id=company.id,
        code="SL",
        name="Sick Leave",
        name_km="ការឈប់សម្រាកឈឺ",
        annual_entitlement_days=Decimal("12.00"),
        is_paid=True,
        allow_negative_balance=False,
        count_mode="WORKING_DAYS",
    )
    lp_unpaid = LeavePolicy(
        company_id=company.id,
        code="UL",
        name="Unpaid Leave",
        name_km="ការឈប់សម្រាកគ្មានប្រាក់ឈ្នួល",
        annual_entitlement_days=Decimal("30.00"),
        is_paid=False,
        allow_negative_balance=True,
        count_mode="WORKING_DAYS",
    )
    db.add_all([lp_annual, lp_sick, lp_unpaid])
    await db.flush()

    ot_ord = OvertimeRule(
        company_id=company.id,
        code="ILL-OT-ORD",
        name="Ordinary Day Overtime (Verified Illustrative)",
        category="ORDINARY_DAY",
        multiplier=Decimal("1.5000"),
        min_threshold_minutes=30,
        rounding_block_minutes=15,
        verification_ref="VER-2026-OT-001",
        status="ACTIVE",
        effective_from=date(2026, 1, 1),
    )
    ot_hol = OvertimeRule(
        company_id=company.id,
        code="ILL-OT-HOL",
        name="Public Holiday Overtime (Verified Illustrative)",
        category="PUBLIC_HOLIDAY",
        multiplier=Decimal("2.0000"),
        min_threshold_minutes=30,
        rounding_block_minutes=15,
        verification_ref="VER-2026-OT-002",
        status="ACTIVE",
        effective_from=date(2026, 1, 1),
    )
    db.add_all([ot_ord, ot_hol])
    await db.flush()

    # 9. Employees (16 realistic staff including SRS E-00125 Sok Dara)
    emp_specs = [
        ("E-00101", "Vannak", "Chhea", "ជា វណ្ណៈ", "M", "owner@hpms.local", br_pp.id, "D-EXEC", "P-CEO", "CC-100", Decimal("4200"), Decimal("200"), Decimal("5.00"), "OWNER"),
        ("E-00102", "Sophea", "Mean", "មាន សុភា", "F", "hrdir@hpms.local", br_pp.id, "D-HR", "P-HRDIR", "CC-100", Decimal("2600"), Decimal("150"), Decimal("4.00"), "HRDIR"),
        ("E-00103", "Bopha", "Keo", "កែវ បុប្ផា", "F", "hrmgr@hpms.local", br_pp.id, "D-HR", "P-HRMGR", "CC-100", Decimal("1750"), Decimal("100"), Decimal("3.00"), "HRMGR"),
        ("E-00104", "Rithy", "Pich", "ពេជ្រ រិទ្ធី", "M", "hroff@hpms.local", br_pp.id, "D-HR", "P-HROFF", "CC-100", Decimal("820"), Decimal("60"), Decimal("2.50"), "HROFF"),
        ("E-00105", "Sreymom", "Nhem", "ញ៉ែម ស្រីមុំ", "F", "paymgr@hpms.local", br_pp.id, "D-FIN", "P-PAYMGR", "CC-100", Decimal("1850"), Decimal("100"), Decimal("3.00"), "PAYMGR"),
        ("E-00106", "Davin", "Heng", "ហេង ដាវីន", "M", "payoff@hpms.local", br_pp.id, "D-FIN", "P-PAYOFF", "CC-100", Decimal("920"), Decimal("60"), Decimal("2.50"), "PAYOFF"),
        ("E-00107", "Channary", "Lim", "លីម ចាន់ណារី", "F", "finoff@hpms.local", br_pp.id, "D-FIN", "P-FINOFF", "CC-100", Decimal("1200"), Decimal("80"), Decimal("3.00"), "FINOFF"),
        ("E-00108", "Piseth", "Tep", "ទេព ពិសិដ្ឋ", "M", "deptmgr@hpms.local", br_sr.id, "D-SALES", "P-SALES", "CC-300", Decimal("1350"), Decimal("120"), Decimal("3.00"), "DEPTMGR"),
        ("E-00109", "Sovann", "Kong", "គង់ សុវណ្ណ", "M", "admin@hpms.local", br_pp.id, "D-ENG", "P-SWE", "CC-200", Decimal("1900"), Decimal("100"), Decimal("3.00"), "SYSADMIN"),
        ("E-00110", "Malin", "Seng", "សេង ម៉ាលីន", "F", "auditor@hpms.local", br_pp.id, "D-FIN", "P-FINOFF", "CC-100", Decimal("1300"), Decimal("80"), Decimal("3.00"), "AUDITOR"),
        ("E-00125", "Dara", "Sok", "សុខ តារា", "M", "employee@hpms.local", br_sr.id, "D-SALES", "P-SALES", "CC-300", Decimal("720"), Decimal("100"), Decimal("2.50"), "EMPL"),
        ("E-00126", "Kanha", "Prak", "ប្រាក់ កញ្ញា", "F", "kanha.prak@mekongenterprise.com.kh", br_pp.id, "D-ENG", "P-SWE", "CC-200", Decimal("1650"), Decimal("100"), Decimal("3.00"), None),
        ("E-00127", "Vireak", "Ouk", "អ៊ុក វិរៈ", "M", "vireak.ouk@mekongenterprise.com.kh", br_shv.id, "D-OPS", "P-OPS", "CC-400", Decimal("1050"), Decimal("80"), Decimal("2.50"), None),
        ("E-00128", "Sreyneang", "Chou", "ជូ ស្រីនាង", "F", "sreyneang.chou@mekongenterprise.com.kh", br_sr.id, "D-SALES", "P-SALES", "CC-300", Decimal("680"), Decimal("75"), Decimal("2.50"), None),
        ("E-00129", "Kosal", "Meas", "មាស កុសល", "M", "kosal.meas@mekongenterprise.com.kh", br_shv.id, "D-OPS", "P-OPS", "CC-400", Decimal("950"), Decimal("80"), Decimal("2.50"), None),
        ("E-00130", "Nary", "Yim", "យឹម ណារី", "F", "nary.yim@mekongenterprise.com.kh", br_pp.id, "D-ENG", "P-SWE", "CC-200", Decimal("1500"), Decimal("90"), Decimal("3.00"), None),
    ]

    pw_hash = hash_password("Admin@1234")
    employees: list[Employee] = []
    users_by_role: dict[str, User] = {}

    for idx, (code, fn, ln, km, gender, email, bid, dcode, pcode, cccode, basic, trans, meal, rcode) in enumerate(emp_specs, start=1):
        emp = Employee(
            company_id=company.id,
            branch_id=bid,
            department_id=depts[dcode].id,
            position_id=positions[pcode].id,
            cost_centre_id=ccs[cccode].id,
            employee_code=code,
            first_name=fn,
            last_name=ln,
            full_name_km=km,
            gender=gender,
            date_of_birth=date(1990 + (idx % 10), (idx % 12) + 1, 10),
            work_email=email,
            work_phone=f"+855 12 {300 + idx:03d} {400 + idx:03d}",
            national_id_encrypted=encrypt_field(f"0102938{idx:04d}"),
            tax_id_encrypted=encrypt_field(f"TIN-KH-{10000 + idx}"),
            nssf_no_encrypted=encrypt_field(f"NSSF-{20000 + idx}"),
            bank_name="ABA Bank Cambodia",
            bank_account_name=f"{fn} {ln}",
            bank_account_encrypted=encrypt_field(f"00123456{idx:04d}"),
            payment_method="BANK_TRANSFER",
            employment_type="PERMANENT",
            pay_basis="SALARIED",
            pay_currency="USD",
            status="PROBATION" if code == "E-00130" else "ACTIVE",
            hire_date=date(2025, 1, 15) if idx <= 12 else date(2026, 2, 1),
            probation_end_date=date(2027, 1, 31) if code == "E-00130" else None,
        )
        db.add(emp)
        await db.flush()
        employees.append(emp)

        db.add(
            EmployeeAssignment(
                company_id=company.id,
                employee_id=emp.id,
                branch_id=bid,
                department_id=depts[dcode].id,
                position_id=positions[pcode].id,
                cost_centre_id=ccs[cccode].id,
                effective_from=emp.hire_date,
                is_primary=True,
            )
        )
        db.add(
            EmploymentContract(
                company_id=company.id,
                employee_id=emp.id,
                contract_no=f"CTR-2026-{idx:04d}",
                version_no=1,
                contract_type="UDC" if idx % 3 != 0 else "FDC",
                start_date=emp.hire_date,
                end_date=date(2027, 6, 30) if idx % 3 == 0 else None,
                base_salary=basic,
                currency="USD",
                status="ACTIVE",
            )
        )
        db.add(
            EmployeeSalaryAssignment(
                company_id=company.id,
                employee_id=emp.id,
                version_no=1,
                effective_from=date(2025, 1, 1),
                basic_salary=basic,
                transport_allowance=trans,
                meal_allowance_daily=meal,
                currency="USD",
                status="APPROVED",
                reason="Initial approved compensation package",
            )
        )
        db.add(
            EmployeeStatusHistory(
                company_id=company.id,
                employee_id=emp.id,
                from_status=None,
                to_status=emp.status,
                effective_date=emp.hire_date,
                reason_category="NEW_HIRE",
            )
        )
        db.add(
            ShiftAssignment(
                company_id=company.id,
                employee_id=emp.id,
                schedule_id=ws_std.id,
                effective_from=emp.hire_date,
            )
        )
        # Opening leave balances
        db.add(
            LeaveTransaction(
                company_id=company.id,
                employee_id=emp.id,
                policy_id=lp_annual.id,
                txn_type="OPENING",
                days_delta=Decimal("18.00"),
                effective_date=date(2026, 1, 1),
                notes="2026 Annual Leave Entitlement",
            )
        )
        db.add(
            LeaveTransaction(
                company_id=company.id,
                employee_id=emp.id,
                policy_id=lp_sick.id,
                txn_type="OPENING",
                days_delta=Decimal("12.00"),
                effective_date=date(2026, 1, 1),
                notes="2026 Sick Leave Entitlement",
            )
        )

        if rcode:
            u = User(
                company_id=company.id,
                branch_id=bid,
                department_id=depts[dcode].id,
                employee_id=emp.id,
                role_id=roles[rcode].id,
                email=email,
                username=email.split("@")[0],
                full_name=f"{fn} {ln}",
                password_hash=pw_hash,
                is_active=True,
            )
            db.add(u)
            await db.flush()
            users_by_role[rcode] = u

    # Document sequence for employees
    db.add(DocumentSequence(company_id=company.id, doc_type="EMPLOYEE", prefix="E", year=2026, last_number=130))

    # 10. Payroll Components, Salary Structures & Verified Statutory Rules (Section 15.14)
    comp_defs = [
        ("BASIC", "Basic Salary", "ប្រាក់បៀវត្សមូលដ្ឋាន", "基本工资", "EARNING", "FIXED", "CALENDAR_DAYS"),
        ("TRANSPORT", "Transport Allowance", "ប្រាក់ឧបត្ថម្ភធ្វើដំណើរ", "交通补贴", "EARNING", "FIXED", "CALENDAR_DAYS"),
        ("MEAL", "Meal Allowance", "ប្រាក់ឧបត្ថម្ភអាហារ", "餐费补贴", "EARNING", "ATTENDANCE_DAILY", "NONE"),
        ("OT_ORDINARY_DAY", "Overtime Pay", "ប្រាក់ថែមម៉ោង", "加班费", "EARNING", "FORMULA", "NONE"),
        ("ILL-SSC-EE", "Social Security (Employee)", "វិភាគទានសន្តិសុខសង្គម (បុគ្គលិក)", "社保个人缴纳", "DEDUCTION", "FORMULA", "NONE"),
        ("ILL-TAX-01", "Salary Withholding Tax", "ពន្ធលើប្រាក់បៀវត្ស", "个人所得税", "DEDUCTION", "FORMULA", "NONE"),
        ("ILL-SSC-ER", "Social Security (Employer)", "វិភាគទានសន្តិសុខសង្គម (និយោជក)", "社保雇主缴纳", "EMPLOYER_CONTRIB", "FORMULA", "NONE"),
    ]
    for code, name, km, zh, ctype, cmeth, pmeth in comp_defs:
        db.add(
            PayrollComponent(
                company_id=company.id,
                code=code,
                name=name,
                name_km=km,
                name_zh=zh,
                component_type=ctype,
                calc_method=cmeth,
                proration_method=pmeth,
            )
        )

    db.add(
        SalaryStructure(
            company_id=company.id,
            code="STR-CORP-USD",
            name="Standard Corporate USD Structure",
            currency="USD",
            components_json=[{"code": "BASIC"}, {"code": "TRANSPORT"}, {"code": "MEAL"}],
        )
    )

    # Verified illustrative statutory rules matching SRS Section 15.14
    rule_ssc_ee = StatutoryRuleVersion(
        company_id=company.id,
        code="ILL-SSC-EE",
        name="Social Security — Employee (Verified Illustrative)",
        rule_type="EMPLOYEE_DEDUCTION",
        calc_method="FLAT",
        rate_pct=Decimal("2.0000"),
        max_base=Decimal("1000.00"),
        deduct_codes_from_base=[],
        version_no=1,
        effective_from=date(2026, 1, 1),
        verification_ref="VER-2026-SSC-EE-01",
        test_cases_passed=True,
        status="ACTIVE",
        created_by=users_by_role["PAYMGR"].id,
        approved_by=users_by_role["OWNER"].id,
    )
    rule_ssc_er = StatutoryRuleVersion(
        company_id=company.id,
        code="ILL-SSC-ER",
        name="Social Security — Employer (Verified Illustrative)",
        rule_type="EMPLOYER_CONTRIB",
        calc_method="FLAT",
        rate_pct=Decimal("3.0000"),
        max_base=Decimal("1000.00"),
        deduct_codes_from_base=[],
        version_no=1,
        effective_from=date(2026, 1, 1),
        verification_ref="VER-2026-SSC-ER-01",
        test_cases_passed=True,
        status="ACTIVE",
        created_by=users_by_role["PAYMGR"].id,
        approved_by=users_by_role["OWNER"].id,
    )
    rule_tax = StatutoryRuleVersion(
        company_id=company.id,
        code="ILL-TAX-01",
        name="Progressive Salary Tax (Verified Illustrative)",
        rule_type="TAX",
        calc_method="BRACKETS",
        rate_pct=Decimal("0.0000"),
        brackets_json=[
            {"lower": 0, "upper": 500, "rate_pct": 0},
            {"lower": 500, "upper": 1000, "rate_pct": 5},
            {"lower": 1000, "upper": None, "rate_pct": 10},
        ],
        deduct_codes_from_base=["ILL-SSC-EE"],
        version_no=1,
        effective_from=date(2026, 1, 1),
        verification_ref="VER-2026-TAX-01",
        test_cases_passed=True,
        status="ACTIVE",
        created_by=users_by_role["PAYMGR"].id,
        approved_by=users_by_role["OWNER"].id,
    )
    db.add_all([rule_ssc_ee, rule_ssc_er, rule_tax])
    await db.flush()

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
        for r in (rule_ssc_ee, rule_ssc_er, rule_tax)
    ]

    # 11. Payroll Calendar + 12 Months of Finalized Payroll Runs (Jan–Nov 2026) + Open Dec 2026
    pcal = PayrollCalendar(company_id=company.id, code="MONTHLY", name="Monthly Salaried Payroll", frequency="MONTHLY", pay_day=28, cutoff_day=25)
    db.add(pcal)
    await db.flush()

    salary_map = {
        row.employee_id: row
        for row in (await db.execute(select(EmployeeSalaryAssignment).where(EmployeeSalaryAssignment.company_id == company.id))).scalars().all()
    }

    for m in range(1, 13):
        p_start = date(2026, m, 1)
        p_end = (date(2026, m + 1, 1) - timedelta(days=1)) if m < 12 else date(2026, 12, 31)
        p_code = f"2026-{m:02d}"
        is_finalized_month = m <= 11
        period = PayrollPeriod(
            company_id=company.id,
            calendar_id=pcal.id,
            code=p_code,
            name=p_start.strftime("%B %Y"),
            start_date=p_start,
            end_date=p_end,
            pay_date=date(2026, m, 28),
            status="CLOSED" if is_finalized_month else "OPEN",
        )
        db.add(period)
        await db.flush()

        if is_finalized_month:
            run = PayrollRun(
                company_id=company.id,
                payroll_period_id=period.id,
                run_no=f"PR-{p_code}-001",
                run_type="REGULAR",
                scope_key="ALL",
                currency="USD",
                exchange_rate_khr=Decimal("4100.0000"),
                status="FINALIZED",
                payment_status="PAID" if m <= 10 else "PAYMENT_PENDING",
                preparer_id=users_by_role["PAYOFF"].id,
                submitter_id=users_by_role["PAYMGR"].id,
                approver_ids=[users_by_role["HRDIR"].id, users_by_role["FINOFF"].id],
                finalizer_id=users_by_role["PAYMGR"].id,
                finalized_at=datetime(2026, m, 26, 10, 0, tzinfo=timezone.utc),
            )
            db.add(run)
            await db.flush()

            run_gross = Decimal("0.00")
            run_ded = Decimal("0.00")
            run_net = Decimal("0.00")
            run_ec = Decimal("0.00")

            for emp in employees:
                if emp.hire_date > p_end:
                    continue
                sa = salary_map[emp.id]
                res = calculate_employee_payroll(
                    EmployeePeriodInput(
                        employee_id=emp.id,
                        employee_code=emp.employee_code,
                        period_start=p_start,
                        period_end=p_end,
                        hire_date=emp.hire_date,
                        last_working_date=emp.last_working_date,
                        currency="USD",
                        proration_method="CALENDAR_DAYS",
                        monthly_standard_hours=Decimal("208"),
                        salary_segments=[
                            SalarySegmentInput(
                                version_no=sa.version_no,
                                effective_from=sa.effective_from,
                                effective_to=sa.effective_to,
                                basic_salary=sa.basic_salary,
                                transport_allowance=sa.transport_allowance,
                                meal_allowance_daily=sa.meal_allowance_daily,
                            )
                        ],
                        days_worked=20 + (m % 2),
                        statutory_rules=stat_inputs,
                    )
                )
                pre = PayrollRunEmployee(
                    company_id=company.id,
                    payroll_run_id=run.id,
                    employee_id=emp.id,
                    department_id=emp.department_id,
                    branch_id=emp.branch_id,
                    gross_pay=res.gross_pay,
                    total_deductions=res.total_deductions,
                    net_pay=res.net_pay,
                    employer_contributions=res.employer_contributions,
                    currency="USD",
                    input_snapshot={"period": p_code, "basic": str(sa.basic_salary)},
                    exceptions=[],
                    has_blocking_exception=False,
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
                            trace_json=it.trace,
                        )
                    )

                db.add(
                    Payslip(
                        company_id=company.id,
                        payroll_run_id=run.id,
                        payroll_run_employee_id=pre.id,
                        employee_id=emp.id,
                        payslip_no=f"PS-{p_code}-{emp.employee_code}",
                        period_code=p_code,
                        version_no=1,
                        gross_pay=res.gross_pay,
                        total_deductions=res.total_deductions,
                        net_pay=res.net_pay,
                        currency="USD",
                        data_hash=compute_canonical_hash({"run": run.run_no, "emp": emp.employee_code, "net": str(res.net_pay)}),
                        published_at=datetime(2026, m, 27, 9, 0, tzinfo=timezone.utc),
                    )
                )

                run_gross += res.gross_pay
                run_ded += res.total_deductions
                run_net += res.net_pay
                run_ec += res.employer_contributions

            run.employee_count = len([e for e in employees if e.hire_date <= p_end])
            run.total_gross = run_gross
            run.total_deductions = run_ded
            run.total_net = run_net
            run.total_employer_contrib = run_ec
            run.results_hash = compute_canonical_hash({"run": run.run_no, "gross": str(run_gross), "net": str(run_net)})

            # Double-entry balanced payroll journal (Debit == Credit)
            db.add_all([
                PayrollJournalEntry(
                    company_id=company.id, payroll_run_id=run.id, entry_no=f"JE-{p_code}-01",
                    entry_date=p_end, account_code="6100", account_name="Salaries & Wages Expense",
                    description=f"Monthly Gross Payroll {p_code}", debit=run_gross, credit=Decimal("0.00"),
                ),
                PayrollJournalEntry(
                    company_id=company.id, payroll_run_id=run.id, entry_no=f"JE-{p_code}-02",
                    entry_date=p_end, account_code="6120", account_name="Employer Social Security Expense",
                    description=f"Employer Statutory Contributions {p_code}", debit=run_ec, credit=Decimal("0.00"),
                ),
                PayrollJournalEntry(
                    company_id=company.id, payroll_run_id=run.id, entry_no=f"JE-{p_code}-03",
                    entry_date=p_end, account_code="2110", account_name="Net Salaries Payable",
                    description=f"Net Pay Liability {p_code}", debit=Decimal("0.00"), credit=run_net,
                ),
                PayrollJournalEntry(
                    company_id=company.id, payroll_run_id=run.id, entry_no=f"JE-{p_code}-04",
                    entry_date=p_end, account_code="2120", account_name="Tax & Statutory Payables",
                    description=f"Employee & Employer Statutory Payables {p_code}", debit=Decimal("0.00"), credit=run_ded + run_ec,
                ),
            ])

            if m == 11:
                batch = PaymentBatch(
                    company_id=company.id,
                    payroll_run_id=run.id,
                    batch_no="PB-2026-11-001",
                    bank_name="ABA Bank Cambodia",
                    total_amount=run_net,
                    employee_count=run.employee_count,
                    status="APPROVED",
                    preparer_id=users_by_role["PAYOFF"].id,
                    approver_id=users_by_role["FINOFF"].id,
                )
                db.add(batch)
                await db.flush()
                pre_list = (await db.execute(select(PayrollRunEmployee).where(PayrollRunEmployee.payroll_run_id == run.id))).scalars().all()
                for pre in pre_list:
                    db.add(
                        PayrollPayment(
                            company_id=company.id,
                            payment_batch_id=batch.id,
                            payroll_run_id=run.id,
                            employee_id=pre.employee_id,
                            amount=pre.net_pay,
                            status="PENDING",
                        )
                    )

    # 12. Sample Attendance, Leave Requests, Overtime, Loans, Benefits, Performance, Training, Recruitment Vacancies
    sok_dara = next(e for e in employees if e.employee_code == "E-00125")
    for day_offset in range(1, 11):
        wdate = date(2026, 12, day_offset)
        if wdate.weekday() >= 5:
            continue
        for emp in employees[:8]:
            is_late = (emp.employee_code == "E-00125" and day_offset == 3)
            db.add(
                AttendanceRecord(
                    company_id=company.id,
                    employee_id=emp.id,
                    schedule_id=ws_std.id,
                    work_date=wdate,
                    check_in=datetime(2026, 12, day_offset, 8, 18 if is_late else 0, tzinfo=timezone.utc),
                    check_out=datetime(2026, 12, day_offset, 17, 5, tzinfo=timezone.utc),
                    worked_minutes=467 if is_late else 485,
                    late_minutes=18 if is_late else 0,
                    status="LATE" if is_late else "PRESENT",
                )
            )

    db.add(
        LeaveRequest(
            company_id=company.id,
            employee_id=sok_dara.id,
            policy_id=lp_annual.id,
            requested_by=users_by_role["EMPL"].id,
            start_date=date(2026, 12, 22),
            end_date=date(2026, 12, 24),
            days_count=Decimal("3.00"),
            reason="Family visit to Kampot province",
            status="PENDING",
        )
    )
    db.add(
        OvertimeRecord(
            company_id=company.id,
            employee_id=sok_dara.id,
            rule_id=ot_ord.id,
            work_date=date(2026, 12, 10),
            category="ORDINARY_DAY",
            recorded_minutes=130,
            rounded_hours=Decimal("2.00"),
            approved_hours=Decimal("2.00"),
            eligible_hours=Decimal("2.00"),
            requested_by=users_by_role["EMPL"].id,
            approved_by=users_by_role["DEPTMGR"].id,
            status="APPROVED",
            reason="Month-end client proposal delivery",
        )
    )
    db.add(
        EmployeeLoan(
            company_id=company.id,
            employee_id=sok_dara.id,
            loan_no="LN-2026-0001",
            loan_type="SALARY_ADVANCE",
            principal_amount=Decimal("300.00"),
            monthly_installment=Decimal("50.00"),
            outstanding_balance=Decimal("200.00"),
            deduction_authorized=True,
            authorized_by=users_by_role["PAYMGR"].id,
            status="ACTIVE",
            start_date=date(2026, 10, 1),
            notes="Approved housing deposit advance",
        )
    )
    bp = BenefitPlan(
        company_id=company.id,
        code="BEN-HEALTH-PLUS",
        name="Forte Group Health Insurance Plus",
        category="HEALTH_INSURANCE",
        employer_cost_usd=Decimal("35.00"),
        employee_contrib_usd=Decimal("0.00"),
    )
    db.add(bp)
    await db.flush()
    for emp in employees[:10]:
        db.add(EmployeeBenefit(company_id=company.id, employee_id=emp.id, plan_id=bp.id, enrolled_from=date(2026, 1, 1)))

    db.add(
        PerformanceReview(
            company_id=company.id,
            employee_id=sok_dara.id,
            cycle_name="FY2026 Annual Performance Review",
            reviewer_id=users_by_role["DEPTMGR"].id,
            rating=Decimal("4.30"),
            stage="MANAGER_REVIEW",
            summary="Exceeded regional sales quota by 18% with strong customer retention.",
        )
    )
    tc = TrainingCourse(
        company_id=company.id,
        code="TRN-COMP-01",
        name="Cambodia Labour Law & Workplace Compliance",
        title="Cambodia Labour Law & Workplace Compliance",
        provider="Phnom Penh HR Institute",
        duration_hours=Decimal("8.00"),
        cost_usd=Decimal("120.00"),
        is_mandatory=True,
    ) if False else TrainingCourse(
        company_id=company.id,
        code="TRN-COMP-01",
        title="Cambodia Labour Law & Workplace Compliance",
        provider="Phnom Penh HR Institute",
        duration_hours=Decimal("8.00"),
        cost_usd=Decimal("120.00"),
        is_mandatory=True,
    )
    db.add(tc)
    await db.flush()
    db.add(
        EmployeeTrainingRecord(
            company_id=company.id,
            employee_id=sok_dara.id,
            course_id=tc.id,
            status="COMPLETED",
            completed_date=date(2026, 8, 15),
        )
    )

    # Open Recruitment Vacancies (powers live database-driven Public Careers Storefront!)
    v1 = JobVacancy(
        company_id=company.id,
        branch_id=br_pp.id,
        department_id=depts["D-ENG"].id,
        position_id=positions["P-SWE"].id,
        code="VAC-2026-01",
        title="Senior Full-Stack Engineer (Next.js & FastAPI)",
        title_km="វិស្វករកម្មវិធីជាន់ខ្ពស់ Full-Stack",
        employment_type="PERMANENT",
        location="Phnom Penh HQ",
        headcount=2,
        salary_range_display="$1,600 – $2,400 / month",
        description="Lead architecture and delivery of enterprise HR, fintech, and internal platforms.",
        requirements="4+ years with Python/FastAPI, TypeScript/Next.js, PostgreSQL, and Docker.",
        status="OPEN",
        closing_date=date(2027, 2, 28),
    )
    v2 = JobVacancy(
        company_id=company.id,
        branch_id=br_pp.id,
        department_id=depts["D-FIN"].id,
        position_id=positions["P-PAYOFF"].id,
        code="VAC-2026-02",
        title="Payroll & Statutory Compliance Specialist",
        title_km="អ្នកឯកទេសប្រាក់បៀវត្ស និងអនុលោមភាព",
        employment_type="PERMANENT",
        location="Phnom Penh HQ",
        headcount=1,
        salary_range_display="$900 – $1,300 / month",
        description="Manage monthly payroll runs, NSSF & ToS reconciliations, and bank payment batches.",
        requirements="3+ years Cambodia payroll administration, Excel, and HRIS experience.",
        status="OPEN",
        closing_date=date(2027, 1, 31),
    )
    v3 = JobVacancy(
        company_id=company.id,
        branch_id=br_sr.id,
        department_id=depts["D-SALES"].id,
        position_id=positions["P-SALES"].id,
        code="VAC-2026-03",
        title="Regional Account Executive — Siem Reap",
        title_km="ប្រធានផ្នែកលក់ប្រចាំខេត្តសៀមរាប",
        employment_type="PERMANENT",
        location="Siem Reap Branch",
        headcount=2,
        salary_range_display="$700 – $1,100 + Commission",
        description="Grow enterprise B2B accounts across Siem Reap and northern provinces.",
        requirements="B2B sales track record, fluent Khmer and English.",
        status="OPEN",
        closing_date=date(2027, 3, 15),
    )
    db.add_all([v1, v2, v3])
    await db.flush()

    db.add(
        JobApplication(
            company_id=company.id,
            vacancy_id=v1.id,
            applicant_name="Ratanak Phan",
            email="ratanak.phan@example.com",
            phone="+855 89 551 200",
            stage="INTERVIEW",
            expected_salary_usd=Decimal("2100.00"),
        )
    )
    db.add(
        OnboardingChecklist(
            company_id=company.id,
            employee_id=employees[-1].id,
            checklist_type="ONBOARDING",
            title="Issue workstation, badge & NSSF registration",
            owner_role="HROFF",
            due_date=date(2026, 12, 20),
            status="IN_PROGRESS",
        )
    )

    # Notifications for Admin/Owner/HR
    for rcode in ("OWNER", "HRDIR", "PAYMGR", "SYSADMIN"):
        db.add(
            Notification(
                company_id=company.id,
                user_id=users_by_role[rcode].id,
                category="PAYROLL",
                severity="INFO",
                title="November 2026 Payroll Finalized & Ready for Payment",
                body="Payroll run PR-2026-11-001 has been finalized with 0 reconciliation discrepancies. Payment batch PB-2026-11-001 is approved for bank export.",
                link="/payroll",
            )
        )

    await record_audit(
        db,
        company_id=company.id,
        action="SYSTEM_SEED_INITIALIZED",
        resource_type="company",
        resource_id=company.id,
        actor_email="system@hpms.local",
        actor_role="SYSADMIN",
        after_data={"employees": len(employees), "payroll_runs_seeded": 11},
    )
    await db.commit()


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed_database(session)
        print("HPMS seed completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())
