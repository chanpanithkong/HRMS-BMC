"""SRS baseline schema with immutability triggers and PostgreSQL RLS policies.

Revision ID: 20261215_0001
Revises:
Create Date: 2026-12-15 09:20:00
"""

from alembic import op
from app.core.database import Base
import app.models  # noqa: F401

revision = "20261215_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)

    if bind.dialect.name == "postgresql":
        # BR-AUD-001: Append-only immutable audit_logs trigger
        op.execute(
            """
            CREATE OR REPLACE FUNCTION hpms_block_audit_mutation()
            RETURNS TRIGGER AS $$
            BEGIN
                RAISE EXCEPTION 'AUDIT_LOG_IMMUTABLE: audit_logs records cannot be modified or deleted';
            END;
            $$ LANGUAGE plpgsql;
            """
        )
        op.execute("DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON audit_logs;")
        op.execute(
            """
            CREATE TRIGGER trg_audit_logs_immutable
            BEFORE UPDATE OR DELETE ON audit_logs
            FOR EACH ROW EXECUTE FUNCTION hpms_block_audit_mutation();
            """
        )

        # BR-PAY-005: Finalized payroll results cannot be silently altered or deleted
        op.execute(
            """
            CREATE OR REPLACE FUNCTION hpms_block_finalized_payroll_mutation()
            RETURNS TRIGGER AS $$
            DECLARE
                run_status TEXT;
            BEGIN
                SELECT status INTO run_status FROM payroll_runs WHERE id = OLD.payroll_run_id;
                IF run_status = 'FINALIZED' THEN
                    RAISE EXCEPTION 'RUN_FINALIZED: finalized payroll results are immutable';
                END IF;
                IF TG_OP = 'DELETE' THEN
                    RETURN OLD;
                END IF;
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
            """
        )
        op.execute("DROP TRIGGER IF EXISTS trg_payroll_run_employees_immutable ON payroll_run_employees;")
        op.execute(
            """
            CREATE TRIGGER trg_payroll_run_employees_immutable
            BEFORE UPDATE OR DELETE ON payroll_run_employees
            FOR EACH ROW EXECUTE FUNCTION hpms_block_finalized_payroll_mutation();
            """
        )
        op.execute("DROP TRIGGER IF EXISTS trg_payroll_items_immutable ON payroll_items;")
        op.execute(
            """
            CREATE TRIGGER trg_payroll_items_immutable
            BEFORE UPDATE OR DELETE ON payroll_items
            FOR EACH ROW EXECUTE FUNCTION hpms_block_finalized_payroll_mutation();
            """
        )

        # NFR-SCL-004: Row-Level Security tenant isolation policies
        rls_tables = [
            "branches",
            "departments",
            "employees",
            "payroll_runs",
            "payroll_run_employees",
            "payslips",
            "payment_batches",
        ]
        for tbl in rls_tables:
            op.execute(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY;")
            op.execute(f"DROP POLICY IF EXISTS {tbl}_company_isolation ON {tbl};")
            op.execute(
                f"""
                CREATE POLICY {tbl}_company_isolation ON {tbl}
                USING (
                    current_setting('app.current_company_id', true) IS NULL
                    OR current_setting('app.current_company_id', true) = ''
                    OR company_id = current_setting('app.current_company_id', true)
                );
                """
            )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON audit_logs;")
        op.execute("DROP TRIGGER IF EXISTS trg_payroll_run_employees_immutable ON payroll_run_employees;")
        op.execute("DROP TRIGGER IF EXISTS trg_payroll_items_immutable ON payroll_items;")
        op.execute("DROP FUNCTION IF EXISTS hpms_block_audit_mutation();")
        op.execute("DROP FUNCTION IF EXISTS hpms_block_finalized_payroll_mutation();")
    Base.metadata.drop_all(bind=bind)
