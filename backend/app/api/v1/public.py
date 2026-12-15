"""Zero-PII database-driven public storefront for Careers & Employee Portal (frontend-web)."""

from decimal import Decimal
from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import not_found
from app.models.hr import Employee, JobApplication, JobVacancy
from app.models.iam import Branch, Company, Department

router = APIRouter(prefix="/public", tags=["Public Storefront"])


class PublicApplyRequest(BaseModel):
    applicant_name: str = Field(..., min_length=2, max_length=160)
    email: EmailStr
    phone: str | None = None
    cover_note: str | None = None
    expected_salary_usd: Decimal | None = None


@router.get("/storefront")
async def get_public_storefront(db: AsyncSession = Depends(get_db)):
    company = (await db.execute(select(Company).limit(1))).scalar_one_or_none()
    if not company:
        return {"company": None, "branches": [], "departments": [], "vacancies": [], "stats": {}}

    branches = (
        await db.execute(
            select(Branch).where(Branch.company_id == company.id, Branch.is_active == True).order_by(Branch.is_headquarters.desc(), Branch.name)
        )
    ).scalars().all()
    departments = (
        await db.execute(
            select(Department).where(Department.company_id == company.id, Department.is_active == True).order_by(Department.name)
        )
    ).scalars().all()
    dept_map = {d.id: d.name for d in departments}

    vacancies = (
        await db.execute(
            select(JobVacancy)
            .where(JobVacancy.company_id == company.id, JobVacancy.status == "OPEN")
            .order_by(JobVacancy.headcount.desc(), JobVacancy.created_at.desc())
        )
    ).scalars().all()

    app_counts_rows = (
        await db.execute(
            select(JobApplication.vacancy_id, func.count(JobApplication.id))
            .where(JobApplication.company_id == company.id)
            .group_by(JobApplication.vacancy_id)
        )
    ).all()
    app_counts = {vid: cnt for vid, cnt in app_counts_rows}

    active_emp_count = (
        await db.execute(
            select(func.count(Employee.id)).where(
                Employee.company_id == company.id,
                Employee.status.in_(["ACTIVE", "PROBATION", "ON_LEAVE"]),
            )
        )
    ).scalar() or 0

    return {
        "company": {
            "code": company.code,
            "name": company.name,
            "name_km": company.name_km,
            "name_zh": company.name_zh,
            "phone": company.phone,
            "email": company.email,
            "address": company.address,
            "base_currency": company.base_currency,
            "secondary_currency": company.secondary_currency,
        },
        "stats": {
            "active_employees": active_emp_count,
            "branch_count": len(branches),
            "department_count": len(departments),
            "open_vacancies": len(vacancies),
        },
        "branches": [
            {
                "id": b.id,
                "code": b.code,
                "name": b.name,
                "name_km": b.name_km,
                "name_zh": b.name_zh,
                "city": b.city,
                "address": b.address,
                "phone": b.phone,
                "is_headquarters": b.is_headquarters,
            }
            for b in branches
        ],
        "departments": [
            {"id": d.id, "code": d.code, "name": d.name, "name_km": d.name_km, "name_zh": d.name_zh}
            for d in departments
        ],
        "vacancies": [
            {
                "id": v.id,
                "code": v.code,
                "title": v.title,
                "title_km": v.title_km,
                "department_name": dept_map.get(v.department_id or "", "General"),
                "employment_type": v.employment_type,
                "location": v.location,
                "headcount": v.headcount,
                "salary_range_display": v.salary_range_display,
                "description": v.description,
                "requirements": v.requirements,
                "closing_date": v.closing_date.isoformat() if v.closing_date else None,
                "applicant_count": app_counts.get(v.id, 0),
            }
            for v in vacancies
        ],
    }


@router.post("/vacancies/{vacancy_id}/apply", status_code=201)
async def apply_to_vacancy(
    vacancy_id: str,
    body: PublicApplyRequest,
    db: AsyncSession = Depends(get_db),
):
    vac = (
        await db.execute(select(JobVacancy).where(JobVacancy.id == vacancy_id, JobVacancy.status == "OPEN"))
    ).scalar_one_or_none()
    if not vac:
        raise not_found("VACANCY_NOT_FOUND", "Open vacancy not found")

    app_obj = JobApplication(
        company_id=vac.company_id,
        vacancy_id=vac.id,
        applicant_name=body.applicant_name.strip(),
        email=body.email.lower(),
        phone=body.phone,
        source="CAREERS_PORTAL",
        stage="APPLIED",
        cover_note=body.cover_note,
        expected_salary_usd=body.expected_salary_usd,
    )
    db.add(app_obj)
    await db.commit()
    return {"id": app_obj.id, "vacancy_code": vac.code, "status": "APPLIED"}
