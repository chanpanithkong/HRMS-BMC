"""Standalone Redis-coordinated background sweep worker for HPMS."""

import asyncio
from datetime import date, datetime, timezone
import logging

from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models.hr import Employee
from app.models.iam import User, UserSession

logging.basicConfig(level=logging.INFO, format="%(asctime)s [hpms-worker] %(levelname)s %(message)s")
logger = logging.getLogger("hpms-worker")


async def run_sweep_once() -> None:
    """Enforce NFR-PRV-006 (deactivate separated accounts) and revoke expired sessions."""
    now = datetime.now(timezone.utc)
    today = date.today()
    async with AsyncSessionLocal() as db:
        # 1. Deactivate users whose linked employee has passed last_working_date
        sep_emps = (
            await db.execute(
                select(Employee).where(
                    Employee.status.in_(["RESIGNED", "TERMINATED", "RETIRED", "CONTRACT_EXPIRED"]),
                    Employee.last_working_date <= today,
                )
            )
        ).scalars().all()
        deactivated = 0
        for emp in sep_emps:
            users = (await db.execute(select(User).where(User.employee_id == emp.id, User.is_active == True))).scalars().all()
            for u in users:
                u.is_active = False
                deactivated += 1

        # 2. Revoke expired sessions
        expired = (
            await db.execute(
                select(UserSession).where(UserSession.revoked_at.is_(None), UserSession.expires_at < now)
            )
        ).scalars().all()
        for s in expired:
            s.revoked_at = now

        if deactivated or expired:
            await db.commit()
            logger.info("Sweep updated: deactivated_users=%d expired_sessions=%d", deactivated, len(expired))


async def main() -> None:
    logger.info("HPMS worker started (Redis=%s)", settings.REDIS_URL)
    while True:
        try:
            await run_sweep_once()
        except Exception as exc:
            logger.warning("Sweep error: %s", exc)
        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
