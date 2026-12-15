from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from fpdf import FPDF

FONT_CANDIDATES = {
    "km": [
        "/usr/share/fonts/truetype/khmeros/KhmerOSsys.ttf",
        "/usr/share/fonts/truetype/khmeros/KhmerOS.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansKhmer-Regular.ttf",
    ],
    "zh": [
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ],
    "en": [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
}

LABELS = {
    "en": {
        "payslip_title": "OFFICIAL EMPLOYEE PAYSLIP",
        "reissued": "REISSUED",
        "employee": "Employee",
        "code": "Employee ID",
        "department": "Department",
        "period": "Payroll Period",
        "earnings": "Earnings",
        "deductions": "Deductions",
        "employer": "Employer Contributions (Not Deducted)",
        "gross": "Gross Pay",
        "total_ded": "Total Deductions",
        "net": "Net Pay",
        "confidential": "CONFIDENTIAL — RESTRICTED EMPLOYEE PAYROLL DOCUMENT",
        "draft_watermark": "DRAFT — NOT FINAL",
    },
    "km": {
        "payslip_title": "បង្កាន់ដៃប្រាក់បៀវត្សបុគ្គលិក / EMPLOYEE PAYSLIP",
        "reissued": "ចេញឡើងវិញ",
        "employee": "បុគ្គលិក",
        "code": "លេខសម្គាល់",
        "department": "នាយកដ្ឋាន",
        "period": "រយៈពេលបើកប្រាក់",
        "earnings": "ប្រាក់ចំណូល",
        "deductions": "ការកាត់ប្រាក់",
        "employer": "វិភាគទាននិយោជក",
        "gross": "ប្រាក់ខែដុល",
        "total_ded": "ការកាត់សរុប",
        "net": "ប្រាក់ខែសុទ្ធ",
        "confidential": "សម្ងាត់ — ឯកសារប្រាក់បៀវត្សបុគ្គលិក",
        "draft_watermark": "សេចក្តីព្រាង — មិនទាន់ផ្លូវការ",
    },
    "zh": {
        "payslip_title": "员工正式工资单 / EMPLOYEE PAYSLIP",
        "reissued": "补发",
        "employee": "员工姓名",
        "code": "员工编号",
        "department": "部门",
        "period": "发薪周期",
        "earnings": "应发项目",
        "deductions": "扣款项目",
        "employer": "雇主缴纳（不扣除）",
        "gross": "应发合计",
        "total_ded": "扣款合计",
        "net": "实发工资",
        "confidential": "机密 — 员工薪酬文件",
        "draft_watermark": "草稿 — 非最终版本",
    },
}


def _setup_font(pdf: FPDF, locale: str) -> str:
    candidates = FONT_CANDIDATES.get(locale, []) + FONT_CANDIDATES["en"]
    for p in candidates:
        if Path(p).exists():
            try:
                pdf.add_font("UniFont", "", p)
                pdf.add_font("UniFont", "B", p)
                return "UniFont"
            except Exception:
                continue
    return "Helvetica"


def _safe_text(text: str, font_name: str) -> str:
    if font_name == "Helvetica":
        return text.encode("latin-1", errors="replace").decode("latin-1")
    return text


def generate_payslip_pdf(
    *,
    company_name: str,
    employee_name: str,
    employee_code: str,
    department_name: str,
    period_code: str,
    payslip_no: str,
    version_no: int,
    is_reissued: bool,
    currency: str,
    gross_pay: Decimal,
    total_deductions: Decimal,
    net_pay: Decimal,
    employer_contrib: Decimal,
    items: list[dict[str, Any]],
    locale: str = "en",
) -> bytes:
    loc = locale if locale in LABELS else "en"
    t = LABELS[loc]
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    font = _setup_font(pdf, loc)

    # Header band
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(0, 0, 210, 32, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font(font, "B", 14)
    pdf.set_xy(14, 9)
    pdf.cell(182, 8, _safe_text(company_name, font), ln=1)
    pdf.set_font(font, "", 10)
    title_line = f"{t['payslip_title']}  |  {payslip_no} (v{version_no})"
    if is_reissued:
        title_line += f"  [{t['reissued']}]"
    pdf.set_x(14)
    pdf.cell(182, 6, _safe_text(title_line, font), ln=1)

    # Employee info block
    pdf.set_text_color(15, 23, 42)
    pdf.set_y(38)
    pdf.set_font(font, "", 10)
    meta = [
        (t["employee"], employee_name, t["period"], period_code),
        (t["code"], employee_code, t["department"], department_name),
    ]
    for k1, v1, k2, v2 in meta:
        pdf.set_x(14)
        pdf.set_font(font, "B", 9)
        pdf.cell(32, 7, _safe_text(f"{k1}:", font))
        pdf.set_font(font, "", 9)
        pdf.cell(60, 7, _safe_text(v1, font))
        pdf.set_font(font, "B", 9)
        pdf.cell(32, 7, _safe_text(f"{k2}:", font))
        pdf.set_font(font, "", 9)
        pdf.cell(58, 7, _safe_text(v2, font), ln=1)

    pdf.ln(4)

    def _render_section(heading: str, section_items: list[dict[str, Any]]) -> None:
        pdf.set_fill_color(241, 245, 249)
        pdf.set_font(font, "B", 10)
        pdf.set_x(14)
        pdf.cell(140, 8, _safe_text(heading, font), border=1, fill=True)
        pdf.cell(42, 8, _safe_text(f"Amount ({currency})", font), border=1, align="R", fill=True, ln=1)
        pdf.set_font(font, "", 9)
        for it in section_items:
            lbl = it.get("label_km") if loc == "km" and it.get("label_km") else it.get("label", "")
            pdf.set_x(14)
            pdf.cell(140, 7, _safe_text(f"{it.get('code', '')} - {lbl}", font), border=1)
            pdf.cell(42, 7, f"{Decimal(str(it.get('amount', 0))):,.2f}", border=1, align="R", ln=1)
        pdf.ln(3)

    earnings = [i for i in items if i.get("item_type") == "EARNING"]
    deductions = [i for i in items if i.get("item_type") == "DEDUCTION"]
    employer = [i for i in items if i.get("item_type") == "EMPLOYER_CONTRIB"]

    _render_section(t["earnings"], earnings)
    _render_section(t["deductions"], deductions)
    if employer:
        _render_section(t["employer"], employer)

    # Summary box
    pdf.set_fill_color(239, 246, 255)
    pdf.set_font(font, "B", 10)
    for label, val in [
        (t["gross"], gross_pay),
        (t["total_ded"], total_deductions),
        (t["net"], net_pay),
    ]:
        pdf.set_x(14)
        pdf.cell(140, 8, _safe_text(label, font), border=1, fill=(label == t["net"]))
        pdf.cell(42, 8, f"{val:,.2f} {currency}", border=1, align="R", fill=(label == t["net"]), ln=1)

    # Footer
    pdf.ln(8)
    pdf.set_font(font, "", 8)
    pdf.set_text_color(100, 116, 139)
    pdf.set_x(14)
    pdf.cell(
        182,
        6,
        _safe_text(
            f"{t['confidential']} | Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            font,
        ),
        align="C",
    )
    return bytes(pdf.output())


def generate_report_pdf(
    *,
    company_name: str,
    report_id: str,
    report_name: str,
    period_label: str,
    run_status: str | None,
    reconciliation_status: str | None,
    columns: list[str],
    rows: list[list[Any]],
    generated_by: str,
    locale: str = "en",
) -> bytes:
    loc = locale if locale in LABELS else "en"
    t = LABELS[loc]
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()
    font = _setup_font(pdf, loc)

    pdf.set_font(font, "B", 13)
    pdf.cell(0, 8, _safe_text(f"{company_name} — {report_id}: {report_name}", font), ln=1)
    pdf.set_font(font, "", 9)
    meta = f"Period: {period_label}  |  Generated by: {generated_by}  |  UTC: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}"
    if run_status:
        meta += f"  |  Status: {run_status}"
    if reconciliation_status:
        meta += f"  |  Reconciliation: {reconciliation_status}"
    pdf.cell(0, 6, _safe_text(meta, font), ln=1)

    if run_status and run_status != "FINALIZED":
        pdf.set_text_color(220, 38, 38)
        pdf.set_font(font, "B", 11)
        pdf.cell(0, 7, _safe_text(f"*** {t['draft_watermark']} ***", font), ln=1)
        pdf.set_text_color(15, 23, 42)

    pdf.ln(3)
    col_count = max(len(columns), 1)
    col_w = min(275.0 / col_count, 55.0)

    pdf.set_fill_color(241, 245, 249)
    pdf.set_font(font, "B", 8)
    for col in columns:
        pdf.cell(col_w, 7, _safe_text(str(col)[:24], font), border=1, fill=True)
    pdf.ln()

    pdf.set_font(font, "", 8)
    for row in rows[:250]:
        for cell in row:
            pdf.cell(col_w, 6, _safe_text(str(cell if cell is not None else "")[:26], font), border=1)
        pdf.ln()

    return bytes(pdf.output())
