from datetime import datetime, timezone
from typing import Any

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import compute_canonical_hash
from app.models.iam import AuditLog, DocumentSequence


async def record_audit(
    db: AsyncSession,
    *,
    company_id: str,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    actor_user_id: str | None = None,
    actor_email: str | None = None,
    actor_role: str | None = None,
    severity: str = "INFO",
    ip_address: str | None = None,
    before_data: dict[str, Any] | None = None,
    after_data: dict[str, Any] | None = None,
) -> AuditLog:
    """Append an immutable, hash-chained audit entry (BR-AUD-001, NFR-PRV-003)."""
    prev_res = await db.execute(
        select(AuditLog.entry_hash)
        .where(AuditLog.company_id == company_id)
        .order_by(desc(AuditLog.created_at), desc(AuditLog.id))
        .limit(1)
    )
    prev_hash = prev_res.scalar_one_or_none() or "GENESIS"
    now = datetime.now(timezone.utc)
    payload = {
        "company_id": company_id,
        "actor_user_id": actor_user_id,
        "action": action,
        "resource_type": resource_type,
        "resource_id": resource_id,
        "severity": severity,
        "before_data": before_data,
        "after_data": after_data,
        "created_at": now.isoformat(),
    }
    entry_hash = compute_canonical_hash(payload, prev_hash=prev_hash)
    log = AuditLog(
        company_id=company_id,
        actor_user_id=actor_user_id,
        actor_email=actor_email,
        actor_role=actor_role,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        severity=severity,
        ip_address=ip_address,
        before_data=before_data,
        after_data=after_data,
        prev_hash=prev_hash,
        entry_hash=entry_hash,
        created_at=now,
    )
    db.add(log)
    await db.flush()
    return log


async def verify_audit_chain(db: AsyncSession, company_id: str) -> dict[str, Any]:
    """Verify hash chain continuity across all audit_logs for a company (TC-020)."""
    res = await db.execute(
        select(AuditLog)
        .where(AuditLog.company_id == company_id)
        .order_by(AuditLog.created_at.asc(), AuditLog.id.asc())
    )
    rows = res.scalars().all()
    expected_prev = "GENESIS"
    broken_ids: list[str] = []
    for row in rows:
        if row.prev_hash != expected_prev:
            broken_ids.append(row.id)
        expected_prev = row.entry_hash
    return {
        "total_entries": len(rows),
        "valid": len(broken_ids) == 0,
        "broken_entry_ids": broken_ids,
    }


async def next_document_number(
    db: AsyncSession,
    *,
    company_id: str,
    doc_type: str,
    prefix: str,
    year: int | None = None,
    width: int = 4,
) -> str:
    """Concurrency-safe sequential document numbering with row lock."""
    yr = year or datetime.now(timezone.utc).year
    stmt = (
        select(DocumentSequence)
        .where(
            DocumentSequence.company_id == company_id,
            DocumentSequence.doc_type == doc_type,
            DocumentSequence.year == yr,
        )
        .with_for_update()
    )
    res = await db.execute(stmt)
    seq = res.scalar_one_or_none()
    if not seq:
        seq = DocumentSequence(
            company_id=company_id,
            doc_type=doc_type,
            prefix=prefix,
            year=yr,
            last_number=0,
        )
        db.add(seq)
        await db.flush()
    seq.last_number += 1
    await db.flush()
    if doc_type == "EMPLOYEE":
        return f"{prefix}-{seq.last_number:05d}"
    return f"{prefix}-{yr}-{seq.last_number:0{width}d}"
