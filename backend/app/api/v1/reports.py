from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_principal
from app.core.exceptions import forbidden, not_found
from app.services.audit_service import record_audit
from app.services.report_service import (
    REPORT_BY_ID,
    REPORT_CATALOG,
    export_report_csv,
    export_report_pdf,
    export_report_xlsx,
    run_report,
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/catalog")
async def get_report_catalog(principal: Principal = Depends(get_current_principal)):
    visible = [r for r in REPORT_CATALOG if principal.can(r["module"], "view")]
    return {"total": len(visible), "reports": visible}


@router.get("/{report_id}/preview")
async def preview_report(
    report_id: str,
    period_code: str | None = None,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    meta = REPORT_BY_ID.get(report_id)
    if not meta:
        raise not_found("REPORT_NOT_FOUND", f"Report {report_id} not found")
    if not principal.can(meta["module"], "view"):
        raise forbidden("PERMISSION_DENIED", f"Missing permission to view {report_id}")
    return await run_report(db, principal, report_id, period_code=period_code)


@router.get("/{report_id}/export")
async def export_report(
    report_id: str,
    format: str = Query("xlsx", pattern="^(pdf|xlsx|csv)$"),
    locale: str = Query("en", pattern="^(en|km|zh)$"),
    period_code: str | None = None,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    meta = REPORT_BY_ID.get(report_id)
    if not meta:
        raise not_found("REPORT_NOT_FOUND", f"Report {report_id} not found")
    if not principal.can(meta["module"], "view"):
        raise forbidden("PERMISSION_DENIED", f"Missing permission to export {report_id}")

    data = await run_report(db, principal, report_id, period_code=period_code)
    await record_audit(
        db,
        company_id=principal.company_id,
        action="REPORT_EXPORTED",
        resource_type="report",
        resource_id=report_id,
        actor_user_id=principal.user_id,
        actor_email=principal.email,
        actor_role=principal.role_code,
        after_data={"format": format, "locale": locale, "row_count": data["row_count"]},
    )
    await db.commit()

    if format == "xlsx":
        content = export_report_xlsx(data)
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{report_id}.xlsx"'},
        )
    if format == "csv":
        content = export_report_csv(data)
        return Response(
            content=content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{report_id}.csv"'},
        )
    pdf_bytes = await export_report_pdf(db, principal, data, locale=locale)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{report_id}-{locale}.pdf"'},
    )
