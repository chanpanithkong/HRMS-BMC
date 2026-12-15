# HPMS — Enterprise HR & Payroll Management System

Full-stack HR & Payroll Management System built from the ISO/IEC/IEEE 29148 Software Requirements Specification (`docs/HR_Payroll_Management_System_SRS.docx`).

## Architecture

- **Backend (`backend/`)**: FastAPI + Async SQLAlchemy 2.0 + PostgreSQL 16 (Row-Level Security & immutability triggers) + Alembic + Redis 7 + MinIO (S3) + pure `Decimal` Payroll Calculation Engine + `fpdf2` multilingual PDFs (`EN / KM / ZH`) + `openpyxl` native Excel exports + 48-report catalog + Double-Entry Payroll Journal.
- **Public Careers & Employee Self-Service Portal (`frontend-web/`)**: Separated Next.js App Router frontend (`:3000` / Nginx `:8090`) with live DB-driven Careers storefront (`GET /api/v1/public/storefront`), candidate application submission, and Employee Self-Service (`/ess`) for clock-in/out, leave requests, official PDF payslips, and bank detail change requests.
- **HR & Payroll Admin Console (`frontend-admin/`)**: Separated Next.js App Router frontend (`:3001` / Nginx `:8091`) with GMS collapsible `AppShell`, Recharts analytics (`TrendChart` + `Donut`), 13-role 3-view RBAC Matrix, Payroll Runs workflow with Separation of Duties (SoD), 48-Report Explorer + Double-Entry Journal, TOTP 2FA, and Hash-Chained Audit Trail.
- **Infrastructure (`docker-compose.yml`, `nginx/`)**: 9-service production stack (`postgres`, `pg_backup` daily compressed `pg_dump` sidecar with 14-day retention, `redis`, `minio`, `backend`, `worker`, `frontend_web`, `frontend_admin`, `nginx`) plus a TLS 1.3 + HSTS blueprint (`nginx/nginx.tls.conf`).

---

## Quick Start (Docker Compose)

1. Review or customize `.env` in the project root.
2. Build and start all services:
   ```bash
   docker compose up -d --build
   ```
3. Verify container health:
   ```bash
   docker compose ps
   ```

### Live Endpoints

| Service | URL |
| --- | --- |
| Public Careers & ESS Portal (`frontend-web`) | http://localhost:8090/ |
| HR & Payroll Admin Console (`frontend-admin`) | http://localhost:8091/login |
| OpenAPI 3.1 Swagger Docs | http://localhost:8091/api/v1/docs |
| Health Readiness Probe | http://localhost:8090/health/ready |
| MinIO Object Storage Console | http://localhost:9101 |

### Seeded Demo Accounts

All seeded accounts use the password **`Admin@1234`**:

| Portal | Email | Role |
| --- | --- | --- |
| Admin Console (`:8091`) | `owner@hpms.local` | Business Owner (`OWNER`) |
| Admin Console (`:8091`) | `hrdir@hpms.local` | HR Director (`HRDIR`) |
| Admin Console (`:8091`) | `hrmgr@hpms.local` | HR Manager (`HRMGR`) |
| Admin Console (`:8091`) | `hroff@hpms.local` | HR Officer (`HROFF`) |
| Admin Console (`:8091`) | `paymgr@hpms.local` | Payroll Manager (`PAYMGR`) |
| Admin Console (`:8091`) | `payoff@hpms.local` | Payroll Officer (`PAYOFF`) |
| Admin Console (`:8091`) | `finoff@hpms.local` | Finance Officer (`FINOFF`) |
| Admin Console (`:8091`) | `deptmgr@hpms.local` | Department Manager (`DEPTMGR`) |
| Admin Console (`:8091`) | `auditor@hpms.local` | Auditor (`AUDITOR`) |
| Admin Console (`:8091`) | `admin@hpms.local` | System Administrator (`SYSADMIN`) |
| Employee Self-Service (`:8090/login`) | `employee@hpms.local` | Employee (`EMPL` — `E-00125 Sok Dara`) |

---

## Local Development & Verification

### Backend Tests & Migrations
```bash
cd backend
python -m alembic history
python -m pytest -v
```

### Frontend Type Checks
```bash
pnpm --dir frontend-web exec tsc --noEmit
pnpm --dir frontend-admin exec tsc --noEmit
```

---

## Key SRS Controls Implemented

- **Payroll Accuracy (`NFR-ACC-001..010`, `BR-PAY-001..017`)**: Pure Python `Decimal` engine (28-digit precision, `ROUND_HALF_UP`), effective-dated day segmentation, mid-period hire/termination proration, verified statutory rule versions (`ILL-SSC-EE`, `ILL-SSC-ER`, `ILL-TAX-01`), negative net pay blocking, and exact verification of SRS Section 15.14 (`E-00125`).
- **Immutability & Separation of Duties (`BR-SEC-002`, `BR-PAY-005`, `BR-AUD-001`)**: PostgreSQL triggers prevent mutation of finalized payroll rows and audit logs; preparer cannot approve or finalize their own payroll runs; statutory rule activation requires a verification reference, passing tests, and second-person approval.
- **Data Protection (`NFR-SEC-001..010`, `BR-SEC-001..005`)**: Argon2id password hashing, TOTP 2FA, Fernet field-level encryption for bank accounts and national IDs, magic-byte file signature validation, and private MinIO storage with short-lived SigV4 presigned URLs.
- **Trilingual Localization (`NFR-LOC-001..007`)**: Full English (`en`), Khmer (`km`), and Simplified Chinese (`zh`) UI with inline SVG flag selector, Khmer-safe typography, dual USD/KHR formatting, and localized A4 PDF payslips and reports.
