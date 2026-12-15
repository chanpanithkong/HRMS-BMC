SOFTWARE REQUIREMENTS SPECIFICATION

Human Resource and Payroll Management System

Prepared for the Human Resource and Payroll Management System Development Project

| Document title | Human Resource and Payroll Management System - Software Requirements Specification |
| --- | --- |
| Document version | 1.0 |
| Document status | Draft for Review |
| Prepared for | Human Resource and Payroll Management System Development Project |
| Prepared by | Business Analysis and System Design Team |
| Date | 27 October 2026 |

This document is a draft for review and approval. Assumptions, proposed targets, illustrative values and items requiring verification against current official Cambodian sources are labelled throughout. No legal, tax or regulatory compliance is claimed, and the document does not describe implemented or tested software.

# Document Control and Version History

| Item | Detail |
| --- | --- |
| Document title | Human Resource and Payroll Management System - Software Requirements Specification |
| Document identifier | HRMS-SRS-001 |
| Document version | 1.0 |
| Document status | Draft for Review — not approved |
| Prepared for | Human Resource and Payroll Management System Development Project |
| Prepared by | Business Analysis and System Design Team |
| Date | 27 October 2026 |
| Classification | Confidential — Project Use |

Version history

| Version | Date | Author | Description |
| --- | --- | --- | --- |
| 1.0 | 27 October 2026 | Business Analysis and System Design Team | First complete draft for HR, payroll, finance, technical and testing review |

Version 1.0 is a draft. It becomes the approved baseline only after the approvals below are recorded, the open decisions in Section 21.5 are resolved or accepted as defaults, and the legal and regulatory items in Section 21.4 have been verified by qualified professionals.

Approval (pending)

| Role | Name | Decision | Signature | Date |
| --- | --- | --- | --- | --- |
| Business Owner (Sponsor) |  |  |  |  |
| HR Director |  |  |  |  |
| Payroll Manager |  |  |  |  |
| Finance representative |  |  |  |  |
| System Administrator / IT |  |  |  |  |
| Development Lead |  |  |  |  |

Document structure. Chapter 1 of the required structure (Cover Page) is the title page and Chapter 2 is this section; the remaining required chapters are numbered 1 to 23 below, followed by the appendices.

| Required chapter | Section in this document |
| --- | --- |
| 3. Executive Summary | 1 |
| 4. Introduction | 2 |
| 5. Business Objectives and Scope | 3 |
| 6. Stakeholders and User Roles | 4 |
| 7. Business Process Overview | 5 |
| 8. Functional Requirements | 6 |
| 9. Non-Functional Requirements | 7 |
| 10. Business Rules | 8 |
| 11. Business Workflows | 9 |
| 12. Use Cases | 10 |
| 13. Database Design | 11 |
| 14. System Architecture | 12 |
| 15. API Specification | 13 |
| 16. User Interface Requirements | 14 |
| 17. Payroll Calculation Design | 15 |
| 18. Reporting Requirements | 16 |
| 19. Security and Privacy | 17 |
| 20. Testing Strategy | 18 |
| 21. Acceptance Criteria | 19 |
| 22. Implementation Roadmap | 20 |
| 23. Risks and Assumptions | 21 |
| 24. Requirements Traceability Matrix | 22 |
| 25. Glossary | 23 |
| 26. Appendices | Appendices A–D |

Deliverables map

| Deliverable | Location |
| --- | --- |
| 1. Complete SRS | Whole document |
| 2. Functional requirements catalogue | Section 6 and Appendix A |
| 3. Non-functional requirements catalogue | Section 7 and Appendix B |
| 4. Business rules catalogue | Section 8 |
| 5. Use-case catalogue | Section 10 |
| 6. Business workflow diagrams | Sections 5 and 9 |
| 7. PostgreSQL database design | Section 11 |
| 8. Database ER diagram | Section 11.3 |
| 9. System architecture diagram | Section 12.3 |
| 10. REST API specification | Section 13 |
| 11. UI and navigation specification | Section 14 |
| 12. Payroll calculation engine specification | Section 15 |
| 13. Testing plan and test cases | Section 18 |
| 14. Acceptance criteria | Section 19 |
| 15. Requirements traceability matrix | Section 22 |
| 16. Implementation roadmap | Section 20 |
| 17. Risk register | Section 21.1 |
| 18. Unresolved business and payroll policy decisions | Section 21.5 (and legal verification items in 21.4) |

Statement categories

| Category | Label | Meaning |
| --- | --- | --- |
| Confirmed requirement | C | Scope item stated in the project brief; detailed behaviour still subject to review |
| Proposed requirement | P | Added by the analysis team for completeness, control or integrity; requires acceptance |
| Business assumption | A-nn | Provisional fact used for design (Section 21.2) |
| Recommendation | Recommended | Technology or practice advice |
| Decision requiring stakeholder approval | D-nn | Open decision with recommended default, alternatives and consequences (Section 21.5) |
| Legal or regulatory item requiring professional verification | V-nn | Cambodian labour, tax, social security, data-protection or banking matter to be confirmed by a qualified professional or authority (Section 21.4) |
| Illustrative | Illustrative | Example values (salaries, hours, rates) — not real, not legal values |
| Fictitious rule | ILL-… | Invented statutory rule used only to show calculation mechanics; never to be used in production |
| Proposed target | Proposed target | Quality target not yet agreed or measured |

# 1. Executive Summary

Organisations in Cambodia — SMEs, corporates, schools, financial institutions, retailers and multi-branch service businesses — often run HR and payroll with spreadsheets, paper leave forms and separate attendance devices. The results are familiar: employee data scattered across files, salary changes without history, leave balances that cannot be explained, overtime paid without approval, payroll recalculated by hand when something changes, payslips sent by email attachments, and no reliable record of who approved what.

The Human Resource and Payroll Management System (HRMS) is a web application (Next.js, FastAPI, PostgreSQL) that brings employee records, organisation, recruitment, onboarding and offboarding, contracts, lifecycle, attendance, shifts, leave, overtime, a configurable payroll engine, statutory rules, payslips, payroll payments, advances and loans, benefits, performance, training, self-service, documents, notifications, dashboards, reports and data import into one controlled system for one or more branches.

Core design principles

- Payroll is calculated and controlled in the backend. Calculations use decimal arithmetic, versioned formulas and effective-dated inputs; every result is traceable to its inputs and rule versions and can be reproduced (Section 15).

- Finalized means final. Finalized payroll cannot be edited or deleted; corrections are adjustments, supplemental or reversal runs. Payment status is tracked separately from finalization.

- No invented law. Tax, social security, overtime, leave and other statutory values are configuration, activated only with a verification reference and second-person approval (Section 6.16, Section 21.4). The system ships with no Cambodian rates or entitlements.

- Confidential by default. Field-level classification, scoped manager access, stricter permissions for salary and bank data, encrypted sensitive fields, access logging and data minimisation.

- History is never lost. Effective-dated assignments, contract versions, salary history, versioned attendance corrections, leave transactions and an append-only audit trail.

- Local fit. English and Khmer interfaces and documents (Khmer Unicode PDFs), USD and KHR, configurable holiday calendars and payroll calendars.

Scope at a glance. 28 functional modules with 342 uniquely identified requirements (80 Given-When-Then acceptance tests, the rest with planned tests); 84 non-functional requirements with assumptions; 70 business rules including all 25 mandatory rules; 20 workflows with Mermaid flowcharts; 22 use cases; a PostgreSQL design with ER diagrams and representative DDL; a dedicated payroll calculation engine design with a worked example; a modular-monolith architecture; a REST API catalogue; 32 screens (22 specified in detail); 48 reports; 38 test cases; 20 overall acceptance criteria; a six-phase roadmap with MVP; risk register, legal verification list and decision log.

Recommended MVP (Section 20.7): one company with multiple branches; users and roles; organisation; employee records and documents; contracts and lifecycle; attendance (manual, self-service and file import), schedules and shifts; leave; overtime approval; monthly payroll with configurable components and verified statutory rules; approvals and finalization; bilingual payslips; payment batches with bank file export (CSV) and status tracking; adjustments; self-service; core reports and audit trail. Deferred: recruitment, performance, training, benefits, loans (unless needed for payroll go-live), direct device and bank API integrations, accounting integration and multi-company enhancements.

Key decisions needed include payroll frequency (D-03), proration method (D-13), payroll currency and exchange-rate source (D-15), overtime and leave policies (D-06, D-07), attendance device integration (D-05), bank payment method (D-09), and whether recruitment and performance are in the MVP (D-12). Before go-live, a qualified Cambodian tax and payroll professional must confirm the statutory rules (V-01 to V-03, V-11) and an employment lawyer the labour-law items (V-04 to V-09).

# 2. Introduction

## 2.1 Purpose

This SRS specifies the business, functional, non-functional, data, payroll calculation, integration, interface, security, testing and delivery requirements of the HRMS, in enough detail for a development team to design, build and test it and for HR, payroll and finance stakeholders to confirm it. It does not describe implemented or tested software, and it does not state Cambodian legal requirements.

## 2.2 Intended Audience

| Audience | Use |
| --- | --- |
| Business owners and HR directors | Confirm scope, policies, controls and decisions |
| HR and payroll staff | Validate workflows, leave and payroll rules, reports |
| Accountants and finance | Validate payroll totals, payments, reconciliation and accounting export |
| Legal, tax and payroll advisers | Verify statutory items listed in Section 21.4 |
| Software architects and developers | Implement modules, rules, APIs, data model and payroll engine |
| Database designers | Implement schema, constraints, history and protection of finalized data |
| UI/UX designers | Design screens and self-service |
| Testers | Derive and execute test cases, especially payroll cases |
| Project managers | Plan phases, dependencies and risks |

## 2.3 Product Scope

In scope: authentication and users; company and organisation; employee management; recruitment (optional); onboarding and offboarding; contracts; lifecycle; attendance; schedules and shifts; leave; overtime; payroll configuration; salary structures; payroll processing; calculation rules; statutory rules engine; payslips; payroll payments; advances and loans (optional); benefits (optional); performance (optional); training; employee self-service; documents; notifications; dashboards; reports; import and export.

Out of scope for release 1: general-ledger accounting (journal export only); expense claims and travel; time-tracking for projects or client billing; e-filing directly to government portals (summaries only, V-11); direct API integration with each bank (files first, DP-03); native mobile apps (responsive web instead); storage or processing of biometric templates; job board posting integrations.

## 2.4 Definitions and Conventions

- Identifiers: FR-[MODULE]-nnn, NFR-[CAT]-nnn, BR-[AREA]-nnn, workflows WF-nn, use cases UC-nn, screens SCR-nn, reports RPT-nn, test cases TC-nnn, overall acceptance criteria AC-nn, module acceptance tests AT-[MODULE]-nn (planned tests 1nn), objectives BO-nn, risks RK-nn, assumptions A-nn, verification items V-nn, decisions D-nn, dependencies DP-nn.

- Module codes: AUTH, ORG, EMP, REC, ONB, CON, LCY, ATT, SHF, LEV, OVT, PCF, SAL, PAY, CAL, STA, PSL, PPM, LON, BEN, PRF, TRN, ESS, DOC, NTF, DSH, RPT, IMP.

- Priorities: Must Have, Should Have, Could Have.

- Payroll terms: payroll period = the date range for which pay is calculated; payroll run = one calculation and approval cycle for a period and scope; finalized = approved and locked; paid = settled to the employee. Gross pay, total deductions, employer contributions and net pay are defined in Section 15.

- Money: amounts in examples use USD and KHR and are illustrative. Statutory rules in examples are fictitious (prefix ILL-).

## 2.5 References

| Ref | Source | Use |
| --- | --- | --- |
| R1 | ISO/IEC/IEEE 29148:2018 | Requirements structure |
| R2 | OWASP ASVS 4.x, OWASP Top 10 | Security reference (no certification claimed) |
| R3 | Unicode Standard — Khmer block | Khmer text |
| R4 | ISO 4217 | Currency codes (USD, KHR) |
| R5 | Cambodian Labour Law and implementing regulations; tax on salary and fringe benefit regulations; National Social Security Fund regulations; personal data protection requirements; bank file specifications | To be identified and verified by qualified professionals (Section 21.4). Not used as a source of values in this SRS |

# 3. Business Objectives and Scope

## 3.1 Business Objectives

| ID | Objective | Indicative measure (to be agreed) |
| --- | --- | --- |
| BO-01 | Maintain centralised employee records | One record per employee; 0 duplicate IDs; history retained |
| BO-02 | Manage organisational structures | Effective-dated hierarchy; every employee assigned to branch, department, position, cost centre |
| BO-03 | Track recruitment and onboarding | Requisition-to-hire traceability; onboarding checklists completed on time |
| BO-04 | Manage employment contracts | 100 % active employees with an approved contract version; expiry reminders |
| BO-05 | Record attendance, working hours, shifts and schedules | Daily records for all scheduled employees; overnight shifts attributed correctly |
| BO-06 | Monitor attendance and leave balances | Exceptions visible to managers within 1 day |
| BO-07 | Process leave requests | Requests decided within agreed time; balances explainable by transactions |
| BO-08 | Calculate salaries, wages, allowances, bonuses, deductions and overtime | Results match validated test cases; 0 manual recalculations outside the system |
| BO-09 | Generate payroll summaries and payslips; track approvals and payments | Payslips available on release date; payment status known for every employee |
| BO-10 | Improve payroll accuracy and accountability | Approvals recorded; finalized payroll immutable; reconciliation with 0 unexplained differences |
| BO-11 | Control advances and loans | Every deduction authorised; balances reconcile |
| BO-12 | Administer benefits | Enrolments and employer costs reported |
| BO-13 | Manage performance and training | Review cycles completed; training records current |
| BO-14 | Reduce manual administrative work | Share of leave and attendance requests submitted via self-service (target to be agreed) |
| BO-15 | Support multiple branches, departments and employee categories | Branch-scoped access and reports; category-based policies |
| BO-16 | Manage employee documents and history | Mandatory documents present; expiry tracked |
| BO-17 | Maintain confidential employee information | 0 unauthorised salary or document access in tests and audits |
| BO-18 | Generate HR and payroll reports | Defined reports with reconciliation checks; statutory summaries for filing preparation |

## 3.2 Module Scope and Release Classification

| # | Module | Code | Classification | Phase | MVP |
| --- | --- | --- | --- | --- | --- |
| 1 | Authentication and User Management | AUTH | Must | 1 | Yes |
| 2 | Company and Organization Management | ORG | Must | 1 | Yes |
| 3 | Employee Management | EMP | Must | 1 | Yes |
| 4 | Recruitment and Applicant Tracking | REC | Could — optional | 5 | No (D-12) |
| 5 | Onboarding and Offboarding | ONB | Should | 5 (separation recording in 1) | Separation and final pay review only |
| 6 | Employment Contracts | CON | Must | 1 | Yes |
| 7 | Employee Status and Lifecycle | LCY | Must | 1 | Yes |
| 8 | Attendance Management | ATT | Must | 2 | Manual, self-service, file import |
| 9 | Work Schedules and Shift Management | SHF | Must | 2 | Standard and shift schedules |
| 10 | Leave Management | LEV | Must | 2 | Yes |
| 11 | Overtime Management | OVT | Must | 2–3 | Yes |
| 12 | Payroll Configuration | PCF | Must | 3 | Monthly frequency |
| 13 | Salary Structure Management | SAL | Must | 3 | Yes |
| 14 | Payroll Processing | PAY | Must | 3 | Yes |
| 15 | Payroll Calculation Rules | CAL | Must | 3 | Yes |
| 16 | Payroll Tax and Statutory Contributions | STA | Must | 3 | Yes, with verified rules only |
| 17 | Payslip Generation | PSL | Must | 3 | Yes |
| 18 | Payroll Payment Management | PPM | Must | 4 | Batches, CSV export, status import |
| 19 | Employee Advances and Loans | LON | Could — optional | 5 | No, unless needed at go-live (D-12) |
| 20 | Benefits Management | BEN | Could — optional | 5 | No |
| 21 | Performance Management | PRF | Could — optional | 5 | No (D-12) |
| 22 | Training and Development | TRN | Could | 5 | No |
| 23 | Employee Self-Service Portal | ESS | Must | 2–3 | Yes |
| 24 | HR Documents and File Management | DOC | Must | 1 | Yes |
| 25 | Notifications and Reminders | NTF | Should | 2–4 | In-app; email optional |
| 26 | HR Dashboard | DSH | Should | 4 | Basic per role |
| 27 | Reports | RPT | Must | 2–4 | Core |
| 28 | Import and Export | IMP | Must | 1–4 | Employees, structure, opening leave, attendance |

## 3.3 Organisation Types and Configuration Emphasis

| Organisation type | Core modules | Typical configuration emphasis |
| --- | --- | --- |
| Small and medium business | Core HR, attendance, leave, monthly payroll, ESS | Reduced-SoD mode with flagged self-approvals (D-17); simple approval chains |
| Corporate organisation | All core plus performance, training | Multi-level approvals; cost centres; accounting export |
| Educational institution | Core plus contracts, schedules | Academic-year contracts; part-time and hourly teaching staff; term-based schedules |
| Financial institution | Core plus strict security | Mandatory MFA; access reviews; strict document classification; audit exports |
| Retail and service business | Core plus shifts, overtime | Rotating and night shifts; device attendance; hourly and casual workers |
| Multi-department / multi-branch | Core plus branch scoping | Branch holiday calendars; branch-scoped HR officers; consolidated reports |
| Diverse employee categories | Core | Category-based leave, overtime and payroll eligibility |

# 4. Stakeholders and User Roles

## 4.1 Roles

| Code | Role | Responsibilities | Key restrictions |
| --- | --- | --- | --- |
| SYSADMIN | System Administrator | Users, roles, technical settings, integrations, backups | No salary or payroll data access by default; cannot grant self permissions |
| OWNER | Business Owner | Oversight of all data; approvals above thresholds; statutory rule activation approval | — |
| HRDIR | HR Director | HR strategy, organisation, approvals, access approvals, payroll approval (if configured) | Salary view per configuration |
| HRMGR | HR Manager | HR operations, policies, contracts, approvals of HR changes | Salary view if granted |
| HROFF | HR Officer | Employee records, documents, onboarding, leave administration, attendance corrections entry | No salary view or payroll actions by default |
| PAYMGR | Payroll Manager | Payroll configuration, review, submission, finalization, payment batch approval | Cannot approve runs they prepared |
| PAYOFF | Payroll Officer | Payroll preparation, calculation, exceptions, payslips, payment recording | Cannot approve or finalize |
| DEPTMGR | Department Manager | Department staff, schedules, approvals of leave, attendance and overtime | Own departments; no salary unless granted |
| LINEMGR | Line Manager | Direct reports’ approvals and schedules | Direct and indirect reports only |
| FINOFF | Finance Officer | Payment release and reconciliation, accounting export, payroll approval (if configured) | No HR record editing |
| EMPL | Employee | Self-service | Own records only |
| AUDITOR | Auditor | Read-only access including audit logs and payroll (as granted) | No changes; access time-limited |
| READONLY | Read-only User | View permitted non-restricted data | No changes; no salary |

Custom roles can be created from the permission catalogue by authorised administrators, subject to BR-SEC-005.

## 4.2 Permission Model

A permission is <module>.<resource>.<action>, e.g., payroll.run.finalize, employee.salary.view. Grants are limited by data scope — company, branch, department (including sub-units), reporting line (direct, all levels), own records — and optionally by limits (e.g., approval amount thresholds). Restricted permissions (employee.salary.view, employee.bank.view, payroll.*.approve, payroll.run.finalize, statutory.rule.activate, document.restricted.view, audit.log.view, data.export.personal) require approval to grant and appear in the access review. Every check is enforced by the backend (FR-AUTH-013).

## 4.3 Role–Permission Matrix (proposed default)

Legend: ● allowed · ○ limited (own scope, own records, request only, or when configured) · — not allowed.

| Permission | SYSADMIN | OWNER | HRDIR | HRMGR | HROFF | PAYMGR | PAYOFF | DEPTMGR | LINEMGR | FINOFF | EMPL | AUDITOR | READONLY |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| View employee records | ○ basic | ● | ● | ● | ● | ○ payroll fields | ○ payroll fields | ○ dept | ○ reports | ○ basic | ○ own | ● | ○ directory |
| Create employees | — | ○ | ● | ● | ● | — | — | — | — | — | — | — | — |
| Edit employee records | — | ○ | ● | ● | ● | — | — | — | — | — | ○ own contact | — | — |
| Manage contracts | — | ○ approve | ● | ● | ○ prepare | — | — | — | — | — | ○ view own | ○ view | — |
| View salary information | — | ● | ○ config | ○ config | — | ● | ● | ○ if granted | — | ○ totals | ○ own | ○ granted | — |
| Modify salary components | — | ○ approve | ○ approve | ○ request | — | ● | ○ prepare | — | — | — | — | — | — |
| Record attendance | — | — | ○ | ● | ● | — | — | ○ team | ○ team | — | ○ own | — | — |
| Approve attendance corrections | — | — | ○ | ● | — | — | — | ● dept | ● reports | — | — | — | — |
| Request leave | — | ○ own | ○ own | ○ own | ○ own | ○ own | ○ own | ○ own | ○ own | ○ own | ● own | — | — |
| Approve leave | — | ○ | ● | ● | ○ HR step | — | — | ● dept | ● reports | — | — | — | — |
| Calculate payroll | — | — | — | — | — | ● | ● | — | — | — | — | — | — |
| Review payroll | — | ● | ○ | — | — | ● | ○ | — | — | ○ | — | ○ view | — |
| Approve payroll | — | ● | ○ config | — | — | ○ not own | — | — | — | ○ config | — | — | — |
| Finalize payroll | — | ○ | — | — | — | ● not own prep. | — | — | — | — | — | — | — |
| Record salary payments | — | — | — | — | — | ○ approve batch | ● | — | — | ● | — | — | — |
| View payslips | — | ● | ○ config | — | — | ● | ● | — | — | — | ○ own | ○ granted | — |
| Manage statutory deductions | — | ○ approve | ○ approve | — | — | ● draft | — | — | — | ○ approve | — | — | — |
| View confidential documents | — | ● | ● | ● | ○ type | ○ payroll docs | ○ payroll docs | — | — | — | ○ own shared | ○ granted | — |
| Export HR data | ○ technical | ● | ● | ● | ○ | ○ payroll | ○ payroll | ○ dept | — | ○ payments | ○ own | ● | — |
| View audit logs | ○ technical | ● | ○ HR | — | — | ○ payroll | — | — | — | — | — | ● | — |
| Manage system settings | ● technical | ● | ○ HR | ○ HR policies | — | ○ payroll | — | — | — | — | — | — | — |

Final permissions require approval (D-17 covers small-organisation variations).

## 4.4 Separation of Duties

| Activity | Initiator | Approver / executor | Rule |
| --- | --- | --- | --- |
| Payroll run preparation and calculation | Payroll Officer | Review and submission: Payroll Manager (≠ preparer) | BR-SEC-002 |
| Payroll approval | — | HR Director, Finance or Owner per configuration (≠ preparer, ≠ submitter where two levels) | BR-PAY-007 |
| Payroll finalization | — | Payroll Manager who did not prepare the run | BR-SEC-002 |
| Payment batch | Payroll Officer | Payroll Manager or Finance (≠ preparer); release by Finance | BR-PPM-002 |
| Salary change | HR Officer / Manager | HR Manager or HR Director; Owner above threshold (≠ requester) | BR-SAL-001 |
| Bank details change | Employee or HR Officer | HR Manager or Payroll Manager (≠ requester) | BR-SEC-003 |
| Statutory rule version | Payroll Manager | Second approver (HR Director, Finance or Owner) after verification | BR-STA-002 |
| Payroll configuration version | Payroll Manager | Second authorised user | BR-PAY-002 |
| Leave, overtime, attendance correction | Employee | Manager in reporting line (≠ employee) | BR-SEC-002 |
| Role grant with restricted permissions | System Administrator | HR Director or Owner | BR-SEC-005 |

In reduced-SoD mode (small organisations, D-17), a single authorised person may perform two steps, but each such case is recorded and listed in the control exceptions report (RPT-48) for the Owner’s review.

# 5. Business Process Overview

## 5.1 System Context

Figure 1. System Context

## 5.2 Hire-to-Retire Process

Figure 2. Hire-to-Retire Process

## 5.3 Employee Lifecycle

Figure 3. Employee Lifecycle

Status consequences for login, attendance, leave, payroll eligibility and benefits are defined in Section 6.7. A former employee may be rehired as a new employment period (FR-EMP-015).

## 5.4 Time-to-Pay Process

Figure 4. Time-to-Pay Process

## 5.5 Monthly Payroll Calendar (illustrative)

| Day (relative) | Activity | Owner |
| --- | --- | --- |
| Period end − 5 | Reminder: approve leave, overtime and attendance corrections | System → managers |
| Period end + 1 | Attendance cut-off; inputs locked after manager approval | Managers, HR |
| Period end + 2 | Payroll run created and calculated; exceptions resolved | Payroll Officer |
| Period end + 3 | Review and submission | Payroll Manager |
| Period end + 4 | Approval | Approver(s) |
| Period end + 4 | Finalization, payslip generation, payment batch | Payroll Manager, Payroll Officer |
| Payment date | Bank transfer submitted; payslips released | Finance, System |
| Payment date + 2 | Payment status imported; failures handled; reconciliation; period closed | Payroll Officer, Finance |

Actual dates are configured in the payroll calendar; legal payment deadlines must be confirmed (V-09).

## 5.6 Module Map

Figure 5. Module Map

# 6. Functional Requirements

## 6.0 Structure, Conventions and Summary

Each module subsection has two parts. (1) Module profile — business purpose, actors, preconditions, main workflow, alternative and exception workflows, validation rules, business rules, expected results, and links to use cases, database entities, API groups, screens and acceptance criteria. These elements apply to every requirement of the module unless a requirement states otherwise, which avoids repeating identical preconditions and workflows for each requirement. (2) Requirements table — for each requirement: ID, name, description including the expected result, primary actor, priority, source (C = confirmed scope from the project brief; P = proposed by the analysis team), specific business rules and acceptance test.

Acceptance tests numbered below 100 are specified in Given-When-Then form in Section 19.2. Tests numbered 101 and above are planned tests derived directly from the requirement text (the expected result is the pass condition) and will be detailed in the test plan. Critical payroll, confidentiality and integrity tests are specified as test cases TC-nnn in Section 18.

Primary actor codes (Section 4.1): SYSADMIN, OWNER, HRDIR, HRMGR, HROFF, PAYMGR, PAYOFF, DEPTMGR, LINEMGR, FINOFF, EMPL (employee), AUDITOR, READONLY; System = automated behaviour; All = any authenticated user for their own data.

| Section | Module | Name | Must | Should | Could | Confirmed (C) | Proposed (P) | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6.1 | AUTH | Authentication and User Management | 11 | 3 | 0 | 12 | 2 | 14 |
| 6.2 | ORG | Company and Organization Management | 10 | 3 | 0 | 12 | 1 | 13 |
| 6.3 | EMP | Employee Management | 10 | 5 | 0 | 12 | 3 | 15 |
| 6.4 | REC | Recruitment and Applicant Tracking | 0 | 0 | 14 | 14 | 0 | 14 |
| 6.5 | ONB | Onboarding and Offboarding | 8 | 5 | 0 | 12 | 1 | 13 |
| 6.6 | CON | Employment Contracts | 9 | 2 | 1 | 9 | 3 | 12 |
| 6.7 | LCY | Employee Status and Lifecycle | 9 | 2 | 0 | 10 | 1 | 11 |
| 6.8 | ATT | Attendance Management | 12 | 3 | 0 | 13 | 2 | 15 |
| 6.9 | SHF | Work Schedules and Shift Management | 8 | 4 | 1 | 12 | 1 | 13 |
| 6.10 | LEV | Leave Management | 12 | 2 | 1 | 15 | 0 | 15 |
| 6.11 | OVT | Overtime Management | 9 | 2 | 0 | 9 | 2 | 11 |
| 6.12 | PCF | Payroll Configuration | 9 | 4 | 0 | 11 | 2 | 13 |
| 6.13 | SAL | Salary Structure Management | 10 | 2 | 0 | 11 | 1 | 12 |
| 6.14 | PAY | Payroll Processing | 14 | 2 | 0 | 15 | 1 | 16 |
| 6.15 | CAL | Payroll Calculation Rules | 16 | 0 | 0 | 15 | 1 | 16 |
| 6.16 | STA | Payroll Tax and Statutory Contributions | 12 | 1 | 0 | 10 | 3 | 13 |
| 6.17 | PSL | Payslip Generation | 9 | 2 | 0 | 10 | 1 | 11 |
| 6.18 | PPM | Payroll Payment Management | 8 | 5 | 0 | 11 | 2 | 13 |
| 6.19 | LON | Employee Advances and Loans | 0 | 0 | 10 | 10 | 0 | 10 |
| 6.20 | BEN | Benefits Management | 0 | 0 | 7 | 7 | 0 | 7 |
| 6.21 | PRF | Performance Management | 0 | 0 | 10 | 10 | 0 | 10 |
| 6.22 | TRN | Training and Development | 0 | 0 | 8 | 8 | 0 | 8 |
| 6.23 | ESS | Employee Self-Service Portal | 9 | 3 | 0 | 11 | 1 | 12 |
| 6.24 | DOC | HR Documents and File Management | 9 | 3 | 0 | 11 | 1 | 12 |
| 6.25 | NTF | Notifications and Reminders | 8 | 4 | 0 | 11 | 1 | 12 |
| 6.26 | DSH | HR Dashboard | 2 | 5 | 0 | 6 | 1 | 7 |
| 6.27 | RPT | Reports | 9 | 2 | 0 | 10 | 1 | 11 |
| 6.28 | IMP | Import and Export | 9 | 3 | 1 | 13 | 0 | 13 |
|  |  | Total | 222 | 67 | 53 | 310 | 32 | 342 |

## 6.1 Module AUTH: Authentication and User Management

| Element | Description |
| --- | --- |
| Module ID and name | AUTH — Authentication and User Management |
| Business purpose | Ensure that only identified, authorised people use the system; link application accounts to employee records without duplicating personal data; provide roles, custom permissions, sessions and activity history. |
| Actors and user roles | All users; SYSADMIN (manage accounts and roles); HRDIR or OWNER (approve privileged role grants) |
| Priority | Must Have |
| Business objectives | BO-10, BO-17 |
| Preconditions | Initial System Administrator and Business Owner accounts created by a secure bootstrap procedure; permission catalogue seeded. |
| Main workflow | (1) Administrator creates a user account, normally by linking an existing employee record, and assigns roles and data scopes (company, branch, department, own records). (2) User activates the account through a single-use link and sets a password. (3) User signs in; optional or mandatory MFA is completed. (4) Backend issues a session and evaluates permissions and scopes on every request. (5) User signs out or the session expires; offboarding deactivates the account. |
| Alternative and exception workflows | A1 Password reset by email link; A2 Account lockout after repeated failures; A3 MFA enrolment and recovery codes; A4 Account without employee link for external auditors or administrators; Deactivated user: all sessions revoked immediately; Attempt to grant own roles or permissions: rejected and alerted; Employee record terminated: linked account deactivated on the effective date (FR-LCY-006) |
| Validation rules | Username and login email unique; Password policy (proposed ≥ 12 characters, breached-password check); One active user account per employee record; Role grants cannot exceed the granter’s own permissions |
| Business rules | BR-SEC-002, BR-SEC-004, BR-SEC-005, BR-AUD-001 |
| Expected results | Every request is made by an authenticated user acting within assigned permissions and scopes; every authentication and permission change is audited. |
| Use cases | UC-01, UC-02 |
| Database entities | users, roles, permissions, user_roles, role_permissions, user_scopes, user_sessions, mfa_factors, audit_logs |
| API groups | /api/v1/auth, /api/v1/users, /api/v1/roles, /api/v1/permissions |
| Screens | SCR-01, SCR-21 |
| Acceptance criteria | Section 19.2.1: AT-AUTH-01, AT-AUTH-02, AT-AUTH-03, AT-AUTH-04 |

Employee-to-user linking. Personal data (names, contact details, date of birth, bank details) is held only in the employee record. The users table holds authentication data (username, login email, password hash, MFA factors, status) and a nullable, unique employee_id foreign key. Display name and work email are read from the employee record through the link; they are not copied. Accounts without an employee link are permitted only for technical administrators and external auditors and are flagged in the access review report (RPT-48).

Functional requirements — AUTH

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-AUTH-001 | Login and logout | The system shall authenticate users by username or work email and password, create a server-side session, issue a short-lived access token (proposed 15 minutes) and a rotating refresh token in an HttpOnly Secure cookie, and revoke both on logout. Expected result: the user lands on the role-appropriate dashboard. | All | Must / C | BR-SEC-004 | AT-AUTH-101 |
| FR-AUTH-002 | Password management | The system shall store passwords as Argon2id hashes, enforce the password policy, prevent reuse of the last 5 passwords and allow users to change their password after re-entering the current one. | All | Must / C | — | AT-AUTH-102 |
| FR-AUTH-003 | Password reset | The system shall provide single-use reset links valid for 30 minutes, sent only to the verified login email, and revoke existing sessions after a reset. The response does not disclose whether an account exists. | All | Must / C | — | AT-AUTH-103 |
| FR-AUTH-004 | Account activation and deactivation | The system shall activate accounts through a single-use invitation link, and deactivate accounts manually or automatically from employee lifecycle events, revoking sessions and preserving all history. | SYSADMIN | Must / C | BR-LCY-002 | AT-AUTH-04 |
| FR-AUTH-005 | User profile management | The system shall let users view their account details and change language, time zone display and notification preferences; personal data changes are made through self-service requests (FR-ESS-008). | All | Should / C | — | AT-AUTH-104 |
| FR-AUTH-006 | Role assignment | The system shall assign one or more roles to a user with data scopes (company, branches, departments, own records) and optional validity dates. | SYSADMIN | Must / C | BR-SEC-004, BR-SEC-005 | AT-AUTH-02 |
| FR-AUTH-007 | Permission management and custom roles | The system shall provide the 13 default roles and allow authorised administrators to create custom roles from the permission catalogue. Restricted permissions (salary view, payroll approve and finalize, statutory configuration, confidential documents, audit logs) require approval by HRDIR or OWNER before taking effect. | SYSADMIN | Must / C | BR-SEC-005 | AT-AUTH-02 |
| FR-AUTH-008 | Session management | The system shall enforce idle (proposed 30 minutes) and absolute (proposed 12 hours) timeouts and allow users and administrators to view and revoke active sessions. | All | Must / C | — | AT-AUTH-04 |
| FR-AUTH-009 | Failed-login protection | The system shall lock an account after 5 failed attempts in 15 minutes (configurable), rate-limit login attempts by account and IP address, and notify the user of the lockout. | All | Must / C | — | AT-AUTH-01 |
| FR-AUTH-010 | Optional multi-factor authentication | The system shall support TOTP-based MFA with recovery codes, and allow MFA to be made mandatory per role; recommended default is mandatory for payroll, HR director, finance and administrator roles (D-19). | All | Should / C | — | AT-AUTH-105 |
| FR-AUTH-011 | User activity logging | The system shall record sign-in, sign-out, failed login, lockout, MFA, password, role and permission events with user, time, IP address and user agent. | SYSADMIN | Must / C | BR-AUD-001 | AT-AUTH-01 |
| FR-AUTH-012 | Employee-to-user linking | The system shall link at most one active user account to each employee record, read display names and work email from the employee record, and prevent creation of a second active account for the same employee. | SYSADMIN | Must / C | BR-EMP-001 | AT-AUTH-03 |
| FR-AUTH-013 | Server-side authorisation | The system shall evaluate permission, data scope and record-level rules in the backend for every API request; the user interface only hides actions for convenience. | System | Must / P | BR-SEC-001, BR-SEC-004 | AT-AUTH-106 |
| FR-AUTH-014 | Periodic access review | The system shall produce a quarterly access review listing users, roles, restricted permissions, unlinked accounts and last sign-in, and record the reviewer’s confirmation. | HRDIR | Should / P | BR-SEC-005 | AT-AUTH-107 |

## 6.2 Module ORG: Company and Organization Management

| Element | Description |
| --- | --- |
| Module ID and name | ORG — Company and Organization Management |
| Business purpose | Define the organisational structure (companies, branches, divisions, departments, units, positions, grades, cost centres, locations) and the calendars used by attendance, leave and payroll. |
| Actors and user roles | HRDIR, HRMGR (structure); PAYMGR (payroll calendars); SYSADMIN (technical settings); OWNER (approve company-level settings) |
| Priority | Must Have |
| Business objectives | BO-02, BO-15 |
| Preconditions | Company record created at installation. |
| Main workflow | (1) Configure the company profile, base currency, payroll currency default and fiscal year. (2) Create branches, divisions, departments, units and teams with managers and cost centres. (3) Define job grades and positions with reporting lines. (4) Define work locations, working-day patterns and public holiday calendars. (5) Define payroll calendars (frequency, periods, cut-off and payment dates). (6) Assign employees to the structure through effective-dated assignments (FR-EMP-006). |
| Alternative and exception workflows | A1 Reorganisation effective on a future date; A2 Merge or close a department with employees reassigned first; A3 Additional company in the same installation (Phase 6); Closing a unit with active employees: blocked with a list of affected employees; Changing a payroll calendar with an open run: blocked until the run is finalized or cancelled |
| Validation rules | Codes unique within company; Hierarchy must not contain cycles; A department, branch or position with active assignments cannot be closed; Public holiday dates unique within a calendar |
| Business rules | BR-ORG-001, BR-ORG-002, BR-SEC-004 |
| Expected results | Every employee, attendance record and payroll result is attributable to a company, branch, department, position and cost centre that were valid on the relevant date. |
| Use cases | UC-03 |
| Database entities | companies, branches, divisions, departments, org_units, positions, job_grades, cost_centers, work_locations, holiday_calendars, public_holidays, payroll_calendars |
| API groups | /api/v1/companies, /api/v1/branches, /api/v1/departments, /api/v1/positions, /api/v1/job-grades, /api/v1/cost-centers, /api/v1/holiday-calendars, /api/v1/payroll/calendars |
| Screens | SCR-23 |
| Acceptance criteria | Section 19.2.2: AT-ORG-01, AT-ORG-02, AT-ORG-03 |

Assignment model. An employee is linked to the structure through an effective-dated employment assignment (company, branch, department, unit, position, grade, cost centre, work location, reporting manager, payroll calendar). Exactly one primary assignment is valid on any date; secondary assignments (e.g., acting roles) are allowed but do not change payroll allocation unless configured. Cost may be split between cost centres by percentage (total 100 %). Payroll uses the assignment valid on each day of the period, so a mid-period transfer splits cost allocation by days (Section 15.4).

Functional requirements — ORG

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-ORG-001 | Company profile | The system shall maintain the company legal and trading names (English and Khmer), registration and tax identifiers (where applicable), addresses, logo, base currency, default payroll currency and fiscal year start. | OWNER | Must / C | — | AT-ORG-101 |
| FR-ORG-002 | Branch management | The system shall create, edit and deactivate branches with code, names, address, manager, time zone, holiday calendar and status. | HRMGR | Must / C | BR-ORG-001 | AT-ORG-102 |
| FR-ORG-003 | Division, department, unit and team management | The system shall maintain a hierarchy of divisions, departments, units and teams, each with a code, names, parent, manager, cost centre and effective dates. | HRMGR | Must / C | BR-ORG-001 | AT-ORG-01 |
| FR-ORG-004 | Job positions | The system shall maintain positions with code, title (EN/KM), department, grade range, reporting position, headcount budget and status. | HRMGR | Must / C | — | AT-ORG-103 |
| FR-ORG-005 | Job grades | The system shall maintain job grades with code, level and optional salary ranges (minimum, midpoint, maximum) used for validation and reporting; salary ranges are restricted data. | HRMGR | Should / C | BR-SEC-001 | AT-ORG-104 |
| FR-ORG-006 | Reporting relationships and hierarchy | The system shall derive reporting lines from assignments and positions, display an organisation chart, and prevent cycles. | HRMGR | Must / C | BR-ORG-001 | AT-ORG-01 |
| FR-ORG-007 | Cost centres | The system shall maintain cost centres and allow employee cost to be allocated to one or more cost centres by percentage with effective dates. | PAYMGR | Must / C | BR-ORG-002 | AT-ORG-03 |
| FR-ORG-008 | Employment locations | The system shall maintain work locations (address, branch, optional geofence for future mobile attendance) used for attendance and reporting. | HRMGR | Should / C | — | AT-ORG-105 |
| FR-ORG-009 | Working-day patterns | The system shall define working-day patterns (working days, rest days, standard daily hours) by company, branch, department or employee category. | HRMGR | Must / C | — | AT-ORG-106 |
| FR-ORG-010 | Public holiday calendars | The system shall maintain holiday calendars per company or branch, with dates, names (EN/KM), paid or unpaid flag and source reference; holidays are entered or imported each year after the official announcement and are not hard-coded. | HRMGR | Must / C | BR-ATT-002 | AT-ORG-02 |
| FR-ORG-011 | Fiscal-year settings | The system shall configure the fiscal year used for leave years (if aligned), reports and accounting exports. | OWNER | Should / C | — | AT-ORG-107 |
| FR-ORG-012 | Payroll calendar settings | The system shall configure payroll calendars with frequency, period start and end dates, attendance cut-off date, approval deadline and planned payment date, generated for a year in advance. | PAYMGR | Must / C | BR-PAY-008 | AT-ORG-108 |
| FR-ORG-013 | Effective-dated structure changes | The system shall record structure changes with effective dates and preserve history so that reports for past dates show the structure as it was. | HRMGR | Must / P | BR-EMP-004 | AT-ORG-109 |

## 6.3 Module EMP: Employee Management

| Element | Description |
| --- | --- |
| Module ID and name | EMP — Employee Management |
| Business purpose | Maintain a single, centralised and historically accurate record for each employee with strict, field-level protection of sensitive data. |
| Actors and user roles | HROFF (create and maintain); HRMGR (approve sensitive changes); employees (request changes via self-service); managers (view within scope) |
| Priority | Must Have |
| Business objectives | BO-01, BO-16 |
| Preconditions | Organisation structure configured; employee ID scheme configured (D-16). |
| Main workflow | (1) HR Officer creates the employee record with mandatory fields and the first assignment. (2) System generates or validates the employee ID. (3) HR Officer adds contact, emergency contact, contract (FR-CON), bank account (if paid by transfer) and documents. (4) HR Manager approves the record when approval is configured. (5) Later changes are recorded as effective-dated history entries. |
| Alternative and exception workflows | A1 Create from a hired candidate (FR-REC-013); A2 Bulk import (FR-IMP-001); A3 Rehire of a former employee: new employment period on the same person record; Possible duplicate person (same name and date of birth, or same national ID number where collected): warning requiring HR Manager confirmation; Attempt to delete an employee with history: blocked; only records created in error and never used may be voided by HR Manager |
| Validation rules | Employee ID unique within the configured scope; Mandatory fields: legal name (EN), employment type, hire date, primary assignment; Dates: date of birth before hire date; hire date not more than 90 days in the future; Email and phone formats; Khmer Unicode accepted in Khmer name fields |
| Business rules | BR-EMP-001, BR-EMP-002, BR-EMP-003, BR-EMP-004, BR-SEC-001, BR-SEC-003 |
| Expected results | Each employee has one authoritative record; history is preserved; sensitive fields are visible only to authorised roles. |
| Use cases | UC-04 |
| Database entities | employees, employee_contacts, employee_emergency_contacts, employee_assignments, employee_employment_history, employee_bank_accounts, employee_qualifications, employee_experience, employee_skills |
| API groups | /api/v1/employees |
| Screens | SCR-03, SCR-04, SCR-05 |
| Acceptance criteria | Section 19.2.3: AT-EMP-01, AT-EMP-02, AT-EMP-03, AT-EMP-04 |

Data minimisation and field classification. Each employee field has a classification used for access control (Section 17.2): Public (name, position, department, work email, work phone, photo if consented), Internal (hire date, employment type, manager, location), Confidential (personal contact, address, emergency contacts, date of birth, gender, performance), Restricted (salary, bank details, national ID or passport numbers, tax and social security identifiers, medical and disciplinary documents). Optional fields such as gender, date of birth, photo, personal email and identification numbers are disabled by default and enabled only when the organisation records a purpose (payroll, statutory registration or legal requirement) in settings (D-18). The system does not provide fields for religion, ethnicity, political opinion or similar data.

Employee ID rules. Format configurable (default E- + 5 digits, e.g., E-00125); unique within the configured scope (company by default, D-16); generated from a sequence under lock or entered manually with uniqueness check; never reused, even after termination; immutable after first payroll unless changed by HR Manager with audit (old IDs kept as aliases).

History without loss. Changes to assignment, position, grade, manager, employment type and status are new effective-dated rows; contact and address changes are versioned in the audit log with old and new values. Corrections of data entered in error are flagged as corrections rather than new events.

Functional requirements — EMP

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-EMP-001 | Create employee record | The system shall create an employee record with employee ID, legal name in English, optional Khmer name, employment type, hire date, probation end date, primary assignment and status Onboarding or Active. Expected result: the employee appears in the directory within the creator’s scope. | HROFF | Must / C | BR-EMP-001 | AT-EMP-101 |
| FR-EMP-002 | Employee ID generation and uniqueness | The system shall generate employee IDs from a configured pattern or validate manually entered IDs, enforce uniqueness within the configured scope and never reuse an ID. | HROFF | Must / C | BR-EMP-001 | AT-EMP-01 |
| FR-EMP-003 | Personal and contact information | The system shall store contact information (work and personal email, phone numbers), residential address and preferred language, with personal fields classified Confidential. | HROFF | Must / C | BR-SEC-001 | AT-EMP-102 |
| FR-EMP-004 | Emergency contacts | The system shall store one or more emergency contacts (name, relationship, phone) visible only to HR roles and the employee. | HROFF | Should / C | BR-SEC-001 | AT-EMP-103 |
| FR-EMP-005 | Optional sensitive fields | The system shall allow optional fields (gender, date of birth, photo, identification numbers) to be enabled per company only with a recorded purpose, and shall hide disabled fields from forms, imports and exports. | HRDIR | Must / C | BR-EMP-003 | AT-EMP-04 |
| FR-EMP-006 | Effective-dated assignment | The system shall maintain employment assignments (branch, department, position, grade, manager, location, cost centre, payroll calendar) with effective-from and effective-to dates, ensuring exactly one primary assignment on any date. | HROFF | Must / C | BR-EMP-004, BR-ORG-002 | AT-EMP-03 |
| FR-EMP-007 | Employment type and category | The system shall record employment type (permanent, fixed-term, probationary, part-time, temporary, intern, casual or hourly) and employee category used by leave, overtime and payroll eligibility rules. | HROFF | Must / C | — | AT-EMP-104 |
| FR-EMP-008 | Bank payment details | The system shall store one or more bank accounts per employee (bank, account name, account number, currency, split percentage or amount) as Restricted data, require HR Manager or Payroll Manager approval for changes, and notify the employee of any change. | HROFF | Must / C | BR-SEC-003 | AT-EMP-02 |
| FR-EMP-009 | Qualifications, experience, skills and certifications | The system shall record qualifications, prior work experience, skills and certifications with dates and supporting documents. | HROFF | Should / C | — | AT-EMP-105 |
| FR-EMP-010 | Employee history | The system shall display a chronological history of assignment, status, contract, salary (to authorised users only) and key events for each employee. | HRMGR | Must / C | BR-EMP-002, BR-SAL-001 | AT-EMP-03 |
| FR-EMP-011 | Duplicate person detection | The system shall warn when a new record matches an existing person by name and date of birth or identification number, and require HR Manager confirmation to proceed. | HROFF | Should / P | BR-EMP-001 | AT-EMP-106 |
| FR-EMP-012 | Field-level access control | The system shall return Confidential and Restricted fields only to users holding the corresponding permission; other users receive the record without those fields (not masked placeholders that reveal existence of values). | System | Must / C | BR-SEC-001, BR-SEC-003 | AT-EMP-02 |
| FR-EMP-013 | Change approval for sensitive fields | The system shall route changes to bank details, legal name and identification numbers through an approval step when configured, applying the change only after approval. | HRMGR | Should / P | BR-SEC-003 | AT-EMP-107 |
| FR-EMP-014 | Employee directory | The system shall provide a searchable directory (name, ID, department, position, branch, status) limited to Public and Internal fields and to the user’s scope. | All | Must / C | BR-SEC-004 | AT-EMP-108 |
| FR-EMP-015 | Rehire | The system shall allow rehiring a former employee on the same person record with a new employment period, keeping prior history, and configurable reuse of the original employee ID. | HROFF | Should / P | BR-EMP-001, BR-EMP-002 | AT-EMP-109 |

## 6.4 Module REC: Recruitment and Applicant Tracking

| Element | Description |
| --- | --- |
| Module ID and name | REC — Recruitment and Applicant Tracking |
| Business purpose | Manage hiring from approved requisition to accepted offer, with configurable stages, structured feedback and controlled handling of applicant data, and convert hired candidates into employee records. |
| Actors and user roles | HRMGR, HROFF (recruiters); DEPTMGR (requisitions, interviews, decisions); interviewers; HRDIR or OWNER (approve requisitions and offers) |
| Priority | Could Have |
| Business objectives | BO-03 |
| Preconditions | Positions and grades exist; recruitment module enabled (optional, D-12). |
| Main workflow | (1) Department Manager raises a job requisition for a position. (2) Requisition approved by HR Director or Owner. (3) Recruiter publishes a vacancy with job description. (4) Applicants are entered or imported with CV uploads. (5) Candidates move through configured stages; interviews scheduled; feedback recorded. (6) Offer prepared and approved; offer letter generated. (7) Candidate accepts; status Hired; candidate converted to employee. |
| Alternative and exception workflows | A1 Candidate withdraws; A2 Candidate rejected at any stage with reason; A3 Requisition cancelled; open applications closed; A4 Internal candidate (existing employee) applies; Offer above grade maximum requires additional approval; Duplicate applicant (same email or phone) merged or linked |
| Validation rules | Offer salary within grade range or approved exception; Interview time in the future and interviewer available; Stage transitions follow the configured pipeline |
| Business rules | BR-REC-001, BR-REC-002, BR-SEC-002 |
| Expected results | Each hire is traceable to an approved requisition and offer; unsuccessful applicant data is retained only for the configured period. |
| Use cases | UC-05 |
| Database entities | job_requisitions, job_vacancies, applicants, job_applications, recruitment_stages, interviews, interview_feedback, job_offers |
| API groups | /api/v1/recruitment/requisitions, /api/v1/recruitment/vacancies, /api/v1/recruitment/applicants, /api/v1/recruitment/applications, /api/v1/recruitment/interviews, /api/v1/recruitment/offers |
| Screens | SCR-07 |
| Acceptance criteria | Section 19.2.4: AT-REC-01, AT-REC-02, AT-REC-03 |

Default stages: Applied → Screening → Shortlisted → Interview → Assessment → Offer → Hired; terminal stages Rejected and Withdrawn. Organisations may rename, add or remove intermediate stages; Applied, Hired, Rejected and Withdrawn are system stages. Unsuccessful applicants: data retained for a configurable period (proposed 12 months, D-18, V-10) and then anonymised automatically unless the applicant consented to a talent pool; CVs are deleted at anonymisation.

Functional requirements — REC

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-REC-001 | Job requisitions | The system shall allow managers to raise requisitions (position, number of openings, reason, budgeted grade, target start date) and route them for approval. | DEPTMGR | Could / C | BR-REC-001 | AT-REC-01 |
| FR-REC-002 | Position approval | The system shall require approval of requisitions according to configured rules (e.g., HR Director; Owner above headcount budget) before a vacancy can be published. | HRDIR | Could / C | BR-REC-001, BR-SEC-002 | AT-REC-01 |
| FR-REC-003 | Job vacancies and descriptions | The system shall create vacancies from approved requisitions with job description (EN/KM), requirements, location, closing date and status. | HROFF | Could / C | — | AT-REC-01 |
| FR-REC-004 | Applicant profiles | The system shall record applicants (name, contact, source, consent to retention) and detect duplicates by email or phone. | HROFF | Could / C | BR-REC-002 | AT-REC-101 |
| FR-REC-005 | CV and document uploads | The system shall store CVs and application documents with file type and size restrictions (FR-DOC-008) and Confidential classification. | HROFF | Could / C | BR-DOC-001 | AT-REC-102 |
| FR-REC-006 | Configurable stages and application status | The system shall move applications through configurable stages, record who moved them and when, and show a pipeline board. | HROFF | Could / C | — | AT-REC-103 |
| FR-REC-007 | Interview scheduling | The system shall schedule interviews with date, time, interviewers, location or link, and notify participants. | HROFF | Could / C | — | AT-REC-104 |
| FR-REC-008 | Interview feedback and evaluation | The system shall capture structured feedback per interviewer (criteria scores, comments, recommendation) visible to the recruiting team only. | DEPTMGR | Could / C | — | AT-REC-105 |
| FR-REC-009 | Offer letters | The system shall generate offer letters from templates (EN/KM) with position, start date and proposed salary terms, and record acceptance or decline. | HRMGR | Could / C | — | AT-REC-106 |
| FR-REC-010 | Recruitment approval | The system shall require approval of offers by the configured approver, with additional approval when salary exceeds the grade range. | HRDIR | Could / C | BR-SEC-002 | AT-REC-107 |
| FR-REC-011 | Rejection and withdrawal | The system shall record rejection reasons and withdrawals and optionally send a templated notification to the applicant. | HROFF | Could / C | — | AT-REC-108 |
| FR-REC-012 | Applicant data retention | The system shall anonymise unsuccessful applicant records and delete their documents after the configured retention period unless consent to a talent pool was recorded. | System | Could / C | BR-REC-002 | AT-REC-03 |
| FR-REC-013 | Candidate-to-employee conversion | The system shall create an employee record (status Onboarding) and a draft contract from an accepted offer, copying only fields needed for employment, and start the onboarding checklist. | HROFF | Could / C | BR-EMP-001 | AT-REC-02 |
| FR-REC-014 | Recruitment reports | The system shall provide pipeline, time-to-hire and source reports (RPT-40). | HRMGR | Could / C | — | AT-REC-109 |

## 6.5 Module ONB: Onboarding and Offboarding

| Element | Description |
| --- | --- |
| Module ID and name | ONB — Onboarding and Offboarding |
| Business purpose | Coordinate the tasks needed when an employee joins or leaves through configurable checklists, assigned owners, due dates and approvals, including controlled access changes and final pay. |
| Actors and user roles | HROFF (coordinate); DEPTMGR, LINEMGR (tasks); SYSADMIN (accounts); PAYOFF, PAYMGR (final pay); FINOFF (advances); employee |
| Priority | Should Have |
| Business objectives | BO-03, BO-16 |
| Preconditions | Checklist templates configured; employee record exists. |
| Main workflow | (1) Onboarding checklist generated from a template when an employee is created or converted. (2) Tasks assigned to owners with due dates; owners complete tasks with evidence. (3) Probation review scheduled before probation end. (4) For offboarding: separation recorded (resignation, termination, contract expiry, retirement). (5) Offboarding checklist generated: exit interview, asset return, access revocation, leave and advance review, final pay. (6) Final payroll approved and paid; employee status set to the final status on the effective date. |
| Alternative and exception workflows | A1 Rehire uses a shortened onboarding template; A2 Immediate termination triggers immediate access revocation; A3 Withdrawal of resignation before the effective date; Overdue task: escalated to the task owner’s manager; Asset not returned: recorded for review; any deduction only if authorised under policy and law (BR-PAY-014) |
| Validation rules | Last working day not before notice date; Mandatory tasks completed before checklist closure; Final payroll cannot be finalized while mandatory offboarding tasks for pay (leave review, deduction review) are open |
| Business rules | BR-LCY-002, BR-PAY-014, BR-EMP-002 |
| Expected results | Joining and leaving are complete, traceable and timely; access ends when employment ends; final pay is reviewed and approved. |
| Use cases | UC-06, UC-18 |
| Database entities | checklist_templates, checklist_template_tasks, employee_checklists, employee_checklist_tasks, separations, exit_interviews, asset_assignments |
| API groups | /api/v1/onboarding, /api/v1/offboarding, /api/v1/separations, /api/v1/checklists |
| Screens | SCR-26 |
| Acceptance criteria | Section 19.2.5: AT-ONB-01, AT-ONB-02, AT-ONB-03 |

Access changes during offboarding. On recording a separation, the employee keeps self-service access until the last working day (configurable). Privileged roles are removed immediately on recording a termination or when the separation reason is flagged as high-risk. On the effective date the account is deactivated, except optional “alumni” access to past payslips and employment letters, which is disabled by default (D-10).

Functional requirements — ONB

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-ONB-001 | Checklist templates | The system shall maintain onboarding and offboarding checklist templates by company, branch, department or employee type, each with tasks, owner roles, due-date offsets and mandatory flags. | HRMGR | Must / C | — | AT-ONB-01 |
| FR-ONB-002 | Onboarding checklist generation | The system shall generate an onboarding checklist when an employee is created or converted and assign tasks such as registration, contract documentation, document verification, account creation, department assignment, equipment assignment, policy acknowledgement and training assignment. | HROFF | Must / C | — | AT-ONB-01 |
| FR-ONB-003 | Task completion and evidence | The system shall allow owners to complete tasks with notes and attachments and show checklist progress. | All | Must / C | — | AT-ONB-101 |
| FR-ONB-004 | Policy acknowledgement | The system shall present policy documents to the employee in self-service and record acknowledgement with timestamp and document version. | EMPL | Should / C | — | AT-ONB-102 |
| FR-ONB-005 | Probation review | The system shall schedule a probation review before the probation end date, record the outcome (confirm, extend within the contract limits, end employment) and update the status. | LINEMGR | Must / C | BR-CON-003 | AT-ONB-103 |
| FR-ONB-006 | Separation recording | The system shall record resignations, terminations, contract expiry and retirement with notice date, last working day, effective date, reason category and supporting documents, subject to approval. | HROFF | Must / C | BR-LCY-001 | AT-ONB-02 |
| FR-ONB-007 | Exit interview | The system shall record exit interview responses with Confidential classification. | HROFF | Should / C | — | AT-ONB-104 |
| FR-ONB-008 | Asset return | The system shall list assets assigned to the employee and record returns, losses and damage. | LINEMGR | Should / C | — | AT-ONB-105 |
| FR-ONB-009 | Access revocation | The system shall remove privileged roles when a termination is recorded and deactivate the account on the effective date, logging each step. | System | Must / C | BR-LCY-002 | AT-ONB-02 |
| FR-ONB-010 | Final pay review | The system shall present outstanding leave, unpaid salary days, advances and loans, and other pending items for the final payroll, flagging items that require a policy or legal decision (V-06, V-07). | PAYOFF | Must / C | BR-PAY-014, BR-LON-001 | AT-ONB-03 |
| FR-ONB-011 | Final payroll approval | The system shall include the employee in the next regular run or an off-cycle final run and require approval by the Payroll Manager before finalization. | PAYMGR | Must / C | BR-PAY-007 | AT-ONB-03 |
| FR-ONB-012 | Employment documentation | The system shall generate separation documents (e.g., employment certificate, separation letter) from templates in English and Khmer. | HROFF | Should / C | — | AT-ONB-106 |
| FR-ONB-013 | Escalation of overdue tasks | The system shall notify task owners before due dates and escalate overdue mandatory tasks. | System | Should / P | — | AT-ONB-107 |

## 6.6 Module CON: Employment Contracts

| Element | Description |
| --- | --- |
| Module ID and name | CON — Employment Contracts |
| Business purpose | Record employment contracts and amendments with full version history, approval and effective dates, so that payroll always uses the terms valid for each day. |
| Actors and user roles | HROFF (prepare); HRMGR (approve); OWNER or HRDIR (approve above thresholds); employee (acknowledge) |
| Priority | Must Have |
| Business objectives | BO-04 |
| Preconditions | Employee record exists; contract templates and types configured. |
| Main workflow | (1) HR Officer prepares a contract from a template (type, dates, probation, position, salary terms, hours, benefits, allowances). (2) Contract submitted and approved. (3) Contract document generated (EN/KM) and signed copy uploaded. (4) Contract becomes active on its start date and drives salary assignment and schedules. (5) Amendments, renewals and terminations create new versions. |
| Alternative and exception workflows | A1 Renewal of a fixed-term contract; A2 Conversion from fixed-term to open-ended; A3 Amendment effective in the past (retroactive) generating payroll adjustments; Amendment affecting a finalized payroll period: allowed only as retroactive with automatic adjustment proposal (BR-PAY-017); Fixed-term renewal exceeding configured limits: warning requiring HR Director approval and legal confirmation (V-08) |
| Validation rules | Start date ≤ end date; open-ended contracts have no end date; Probation end within the contract and within the configured maximum (V-08); No overlapping active contracts for the same employment; Salary terms consistent with salary structure and grade |
| Business rules | BR-CON-001, BR-CON-002, BR-CON-003, BR-SAL-001 |
| Expected results | The contract and terms in force on any date are known; previous terms are preserved; payroll uses the correct version. |
| Use cases | UC-07 |
| Database entities | employment_contracts, contract_versions, contract_amendments, contract_templates, employee_salary_assignments |
| API groups | /api/v1/employees/{id}/contracts, /api/v1/contracts/{id}/amendments, /api/v1/contracts/{id}/approve |
| Screens | SCR-06 |
| Acceptance criteria | Section 19.2.6: AT-CON-01, AT-CON-02, AT-CON-03 |

Effect on payroll. A contract version is effective from 00:00 on its effective date in the branch time zone. Salary terms that change within a payroll period are applied by day (proration, Section 15.4). A version approved after the period was finalized is applied as a retroactive adjustment in the next open period, never by changing the finalized run.

Functional requirements — CON

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-CON-001 | Contract creation | The system shall create contracts with contract number, type (fixed-term, open-ended, probationary, part-time, internship, other configured), start and end dates, probation terms, position, working hours, salary terms, benefits and allowances. | HROFF | Must / C | BR-CON-001 | AT-CON-01 |
| FR-CON-002 | Contract numbering | The system shall assign unique contract numbers from a configurable sequence. | System | Must / C | — | AT-CON-101 |
| FR-CON-003 | Contract templates | The system shall generate contract documents from versioned templates in English and Khmer with merge fields. | HROFF | Should / C | — | AT-CON-102 |
| FR-CON-004 | Contract approval | The system shall route contracts and amendments for approval according to type and salary thresholds; only approved versions become effective. | HRMGR | Must / C | BR-SEC-002 | AT-CON-103 |
| FR-CON-005 | Contract attachments | The system shall store signed contracts and annexes as Restricted documents linked to the version. | HROFF | Must / C | BR-DOC-001 | AT-CON-104 |
| FR-CON-006 | Contract amendments and versions | The system shall record amendments as new versions with effective date, changed fields, reason and approver, preserving all previous versions. | HROFF | Must / C | BR-CON-002, BR-SAL-001 | AT-CON-01, AT-CON-02 |
| FR-CON-007 | Renewal history | The system shall record renewals of fixed-term contracts with links to the preceding contract and show cumulative duration. | HROFF | Must / C | — | AT-CON-105 |
| FR-CON-008 | Salary terms linkage | The system shall create or update the effective-dated salary assignment from the approved contract version. | System | Must / C | BR-PAY-001 | AT-CON-02 |
| FR-CON-009 | Expiration reminders | The system shall notify HR and the manager at configured intervals before contract end and probation end (proposed 60, 30 and 7 days). | System | Must / C | — | AT-CON-106 |
| FR-CON-010 | Retroactive amendment handling | The system shall detect amendments effective in finalized periods and create proposed retroactive adjustments for review in the next open payroll run. | System | Must / P | BR-PAY-017 | AT-CON-03 |
| FR-CON-011 | Fixed-term limits warning | The system shall warn when renewals or total duration of fixed-term contracts exceed configured limits whose values must be confirmed (V-08). | HRMGR | Should / P | — | AT-CON-107 |
| FR-CON-012 | Employee acknowledgement | The system shall allow the employee to view and acknowledge the contract in self-service. | EMPL | Could / P | — | AT-CON-108 |

## 6.7 Module LCY: Employee Status and Lifecycle

| Element | Description |
| --- | --- |
| Module ID and name | LCY — Employee Status and Lifecycle |
| Business purpose | Control employment status through defined transitions and keep employment status separate from attendance status and payroll eligibility. |
| Actors and user roles | HROFF, HRMGR (change status); System (scheduled transitions) |
| Priority | Must Have |
| Business objectives | BO-01, BO-16 |
| Preconditions | Employee record exists. |
| Main workflow | (1) Status changes are requested with effective date and reason. (2) Transition validated against the state machine. (3) Approval when required (suspension, termination). (4) System applies the status on the effective date and recalculates derived flags (login, attendance, leave, payroll eligibility, benefits). |
| Alternative and exception workflows | A1 Scheduled transitions (probation end, contract expiry) proposed automatically for HR confirmation; A2 Cancellation of a future-dated transition before its effective date; Transition into a finalized payroll period: processed as retroactive with adjustment proposal; Attempt to delete a terminated employee: blocked |
| Validation rules | Only allowed transitions; Effective date not before the current status’s effective date; Suspension only where permitted by policy and law (V-04) |
| Business rules | BR-LCY-001, BR-LCY-002, BR-EMP-002, BR-PAY-003 |
| Expected results | Status history is complete and each status has defined consequences for access, attendance, leave, payroll and benefits. |
| Use cases | UC-04, UC-18 |
| Database entities | employee_status_history, employees |
| API groups | /api/v1/employees/{id}/status-changes |
| Screens | SCR-04 |
| Acceptance criteria | Section 19.2.7: AT-LCY-01, AT-LCY-02, AT-LCY-03 |

States. Applicant (in recruitment only) → Onboarding → Probation or Active; Probation → Active / Terminated / Contract Expired; Active ↔ On Leave (long leave) ; Active ↔ Suspended (where permitted); Active, Probation, On Leave, Suspended → Resigned / Terminated / Retired / Contract Expired. Final states may be followed only by Rehire (a new employment period).

Status consequences (default, configurable).

| Employment status | Login | Attendance expected | Leave requests | Payroll eligible | Benefits |
| --- | --- | --- | --- | --- | --- |
| Onboarding | Self-service only after start date | No | No | No (until start date) | Pending enrolment |
| Probation | Yes | Yes | Per leave policy eligibility | Yes | Per eligibility |
| Active | Yes | Yes | Yes | Yes | Yes |
| On Leave (long) | Self-service | No | Yes | Per leave pay treatment | Continue unless policy states otherwise |
| Suspended | Self-service | No | No | Per suspension terms (V-04) | Per policy |
| Resigned / Terminated / Retired / Contract Expired | Until last working day, then off | No after last day | No | Final pay only | Ended on effective date |

Attendance status (present, absent, leave, holiday, rest day) is daily and separate from employment status. Payroll eligibility is computed per period from employment status, assignment to the payroll calendar and dates (BR-PAY-003).

Functional requirements — LCY

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-LCY-001 | Status state machine | The system shall enforce the defined status transitions and reject invalid transitions with INVALID_STATUS_TRANSITION. | System | Must / C | BR-LCY-001 | AT-LCY-01 |
| FR-LCY-002 | Effective-dated status history | The system shall record every status change with effective date, reason, approver and supporting document. | HROFF | Must / C | BR-EMP-002 | AT-LCY-03 |
| FR-LCY-003 | Separate status dimensions | The system shall maintain employment status, daily attendance status and payroll eligibility as separate attributes. | System | Must / C | BR-PAY-003 | AT-LCY-101 |
| FR-LCY-004 | Approval of sensitive transitions | The system shall require approval for suspension, termination and reversal of a final status. | HRMGR | Must / P | BR-SEC-002 | AT-LCY-102 |
| FR-LCY-005 | Scheduled transitions | The system shall propose transitions due to probation end and contract expiry for HR confirmation and apply confirmed future-dated transitions automatically. | System | Should / C | — | AT-LCY-103 |
| FR-LCY-006 | Login consequences | The system shall update account access according to status consequences, including deactivation after the last working day. | System | Must / C | BR-LCY-002 | AT-LCY-104 |
| FR-LCY-007 | Attendance and leave consequences | The system shall stop expecting attendance and block new leave requests for statuses where these are not allowed. | System | Must / C | — | AT-LCY-105 |
| FR-LCY-008 | Payroll eligibility | The system shall determine payroll eligibility per period and include employees who left during the period up to their last paid day. | System | Must / C | BR-PAY-003 | AT-LCY-02 |
| FR-LCY-009 | Benefits consequences | The system shall end or suspend benefit enrolments on final statuses according to benefit rules. | System | Should / C | BR-BEN-001 | AT-LCY-106 |
| FR-LCY-010 | No deletion of history | The system shall never delete employment, attendance, leave or payroll history because employment ended; anonymisation after retention periods follows FR-DOC-011. | System | Must / C | BR-EMP-002 | AT-LCY-107 |
| FR-LCY-011 | Report filtering by status at a date | The system shall report headcount and lists by employment status as at any date using status history. | HRMGR | Must / C | — | AT-LCY-03 |

## 6.8 Module ATT: Attendance Management

| Element | Description |
| --- | --- |
| Module ID and name | ATT — Attendance Management |
| Business purpose | Record attendance events and derive daily attendance records (worked hours, lateness, early departure, absence, breaks, overtime candidates) against each employee’s schedule, with corrections that preserve the original data. |
| Actors and user roles | EMPL (check in/out, request corrections); LINEMGR, DEPTMGR (approve); HROFF (manual entry, imports); System (device integration, daily processing) |
| Priority | Must Have |
| Business objectives | BO-05, BO-06 |
| Preconditions | Employee active with a work schedule or shift assignment; attendance sources configured. |
| Main workflow | (1) Attendance events (check-in, check-out, break start/end) are received from manual entry, self-service, devices or imports. (2) Events are validated, deduplicated and stored immutably with their source. (3) A daily processing job pairs events with the schedule and calculates the daily attendance record. (4) Exceptions (missing punch, absence, late, early departure) are flagged and notified. (5) Managers review and approve the attendance for the payroll period before cut-off. (6) Approved attendance is locked for payroll. |
| Alternative and exception workflows | A1 Correction request by employee or manager; A2 Manual entry by HR for employees without devices; A3 Re-processing after a schedule change before cut-off; Duplicate event (same employee, type, time within the configured window, e.g., 2 minutes): stored as duplicate and ignored in calculation; Unknown employee badge or user ID from a device: quarantined for mapping; Device clock drift beyond tolerance: events flagged for review |
| Validation rules | Event time not in the future (tolerance 5 minutes); Employee active on the event date; Device registered and authenticated; Check-out after check-in within the attribution window |
| Business rules | BR-ATT-001, BR-ATT-002, BR-ATT-003, BR-ATT-004, BR-ATT-005, BR-ATT-006 |
| Expected results | Daily attendance records reflect validated events and approved corrections, with complete history and source traceability. |
| Use cases | UC-08 |
| Database entities | attendance_events, attendance_records, attendance_corrections, attendance_approvals, attendance_devices, device_employee_mappings |
| API groups | /api/v1/attendance, /api/v1/attendance/events, /api/v1/attendance/{record_id}/correction-requests, /api/v1/attendance/devices |
| Screens | SCR-08, SCR-32 |
| Acceptance criteria | Section 19.2.8: AT-ATT-01, AT-ATT-02, AT-ATT-03, AT-ATT-04 |

Device integration categories (all optional; compatibility of specific models is not promised and must be verified, D-05):

| Category | Integration pattern | Technical requirements |
| --- | --- | --- |
| Biometric fingerprint / RFID terminals | (a) Vendor push (HTTP callback) to /api/v1/attendance/events/device, or (b) local connector service polling the device SDK or its export and pushing events, or (c) scheduled CSV export import | Device registration and API credential per device or connector; employee mapping (device user ID ↔ employee ID); time synchronisation (NTP); vendor SDK or documented protocol; idempotent event IDs |
| Facial recognition systems | Same as above, receiving only the event (employee, time, device) — no biometric templates or face images are stored in HRMS | Lawful basis, consent and data protection assessment before use (V-10); vendor contract for template storage |
| External attendance or mobile apps | REST integration with signed requests or CSV import | API credential with scope attendance:write; optional GPS or geofence data only if approved |
| Manual entry | HR or manager enters events with reason | Permission attendance.manual_entry; audited |

Duplicate detection. Each event has a source event ID where available; uniqueness (source, source_event_id). Without a source ID, events for the same employee and event type within the duplicate window are treated as duplicates. Duplicates are retained with status Duplicate for audit.

Corrections preserve history. Raw events are never modified. A correction creates an attendance_corrections row (requested values, reason, evidence, requester) and, when approved, a new version of the daily attendance record that references the correction; the previous version remains readable.

Functional requirements — ATT

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-ATT-001 | Attendance event capture | The system shall record check-in, check-out, break-start and break-end events with employee, timestamp (UTC and local), source (manual, self-service, device, import, API), device and location. | EMPL | Must / C | BR-ATT-004 | AT-ATT-101 |
| FR-ATT-002 | Daily attendance records | The system shall calculate a daily attendance record per employee and work date with scheduled hours, worked hours, break time, late minutes, early-departure minutes, absence flag, overtime candidate minutes and attendance status. | System | Must / C | BR-ATT-004 | AT-ATT-102 |
| FR-ATT-003 | Late arrival and early departure | The system shall calculate lateness and early departure against the schedule using configurable grace periods and rounding. | System | Must / C | — | AT-ATT-103 |
| FR-ATT-004 | Absence detection | The system shall mark a scheduled work day without attendance or approved leave as Absent after the configured cut-off time and notify the manager. | System | Must / C | — | AT-ATT-104 |
| FR-ATT-005 | Break tracking | The system shall record breaks from events or apply scheduled unpaid breaks automatically when configured. | System | Should / C | — | AT-ATT-105 |
| FR-ATT-006 | Missing punch handling | The system shall flag records with a missing check-in or check-out as Incomplete, not assume times, and require correction or approval before payroll cut-off. | System | Must / C | BR-ATT-005 | AT-ATT-03 |
| FR-ATT-007 | Duplicate event detection | The system shall detect duplicates by source event ID or by employee, event type and configured time window, keeping duplicates for audit but excluding them from calculations. | System | Must / C | BR-ATT-003 | AT-ATT-02 |
| FR-ATT-008 | Attendance correction requests | The system shall allow employees and managers to request corrections with reason and evidence, routed to the approver. | EMPL | Must / C | BR-ATT-001 | AT-ATT-01 |
| FR-ATT-009 | Correction approval preserving history | The system shall, on approval, create a new version of the daily record referencing the correction and keep the original events and previous versions unchanged. | LINEMGR | Must / C | BR-ATT-001, BR-SEC-002 | AT-ATT-01 |
| FR-ATT-010 | Manual attendance entry | The system shall allow authorised users to enter attendance with a reason; manual entries are labelled and audited. | HROFF | Must / C | BR-AUD-001 | AT-ATT-106 |
| FR-ATT-011 | Attendance approval for payroll | The system shall allow managers to approve attendance for a payroll period by employee or team and lock approved records after the payroll cut-off. | DEPTMGR | Must / C | BR-ATT-006 | AT-ATT-04 |
| FR-ATT-012 | Device integration | The system shall accept events from registered devices or connectors through an authenticated API with idempotent event IDs and from scheduled file imports. | SYSADMIN | Should / C | BR-ATT-003 | AT-ATT-02 |
| FR-ATT-013 | Device employee mapping and quarantine | The system shall map device user IDs to employees and quarantine unmapped events for resolution. | HROFF | Should / P | — | AT-ATT-107 |
| FR-ATT-014 | Attendance history and reports | The system shall show attendance history per employee and provide attendance reports (RPT-12 to RPT-20). | HRMGR | Must / C | — | AT-ATT-108 |
| FR-ATT-015 | No biometric template storage | The system shall not store fingerprint templates, face images or other biometric templates; only resulting attendance events are received. | System | Must / P | BR-EMP-003 | AT-ATT-109 |

## 6.9 Module SHF: Work Schedules and Shift Management

| Element | Description |
| --- | --- |
| Module ID and name | SHF — Work Schedules and Shift Management |
| Business purpose | Define standard, rotating, night and flexible schedules and assign them to employees so that attendance, overtime and payroll are evaluated against the correct expectations, including shifts that cross midnight. |
| Actors and user roles | DEPTMGR, LINEMGR (plan and publish); HROFF (templates); EMPL (view, request swaps) |
| Priority | Must Have |
| Business objectives | BO-05 |
| Preconditions | Working-day patterns and holiday calendars configured. |
| Main workflow | (1) HR defines shift templates (start, end, breaks, grace, overtime eligibility) and schedule patterns. (2) Managers assign schedules or shifts to employees for a date range. (3) Draft roster reviewed and published; employees notified. (4) Changes after publication require approval and notify affected employees. (5) Attendance processing uses the published roster. |
| Alternative and exception workflows | A1 Shift swap requested by two employees and approved by manager; A2 Flexible schedule with core hours and required daily or weekly hours; A3 Rotating pattern generated for several weeks; Roster conflicts with approved leave: warning; Change to a locked payroll period: blocked |
| Validation rules | Shift end after start, or next-day end flag for overnight shifts; Minimum rest between shifts (configurable; legal minimum to be confirmed, V-04); No overlapping shifts for one employee; Weekly rest day present per configured rule |
| Business rules | BR-ATT-002, BR-ATT-004, BR-OVT-004 |
| Expected results | Each employee has a defined expected schedule for every work date; overnight work is attributed consistently. |
| Use cases | UC-09 |
| Database entities | work_schedules, schedule_patterns, shifts, shift_assignments, shift_swap_requests, roster_publications |
| API groups | /api/v1/schedules, /api/v1/shifts, /api/v1/shift-assignments, /api/v1/shift-swaps |
| Screens | SCR-09 |
| Acceptance criteria | Section 19.2.9: AT-SHF-01, AT-SHF-02, AT-SHF-03 |

Overnight shifts. A shift belongs to the work date on which it starts (e.g., a 22:00–06:00 shift starting Monday is Monday’s work date). Events are attributed to the shift whose window (start − 4 h to end + 6 h, configurable) contains them. Hours after midnight remain on the start work date; payroll period attribution follows the work date, so a shift starting on the last day of a period belongs entirely to that period. Night-work hours (window configurable, e.g., 22:00–05:00, legal definition to be confirmed, V-04) are calculated separately for overtime and allowance rules. Holiday status of the hours after midnight is evaluated by the calendar date on which they fall when the rule is configured “by calendar date” (D-07).

Functional requirements — SHF

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-SHF-001 | Shift templates | The system shall define shifts with code, start time, end time, overnight flag, unpaid and paid breaks, grace periods, night-hours window and overtime eligibility. | HROFF | Must / C | — | AT-SHF-101 |
| FR-SHF-002 | Standard schedules | The system shall define weekly standard schedules (working days, shift per day, rest days) and assign them by department, branch, category or employee. | HROFF | Must / C | — | AT-SHF-102 |
| FR-SHF-003 | Rotating shifts | The system shall define rotation patterns of shifts over N days and generate assignments for a date range. | DEPTMGR | Should / C | — | AT-SHF-103 |
| FR-SHF-004 | Day and night shifts | The system shall support day and night shifts and calculate night hours separately. | System | Must / C | BR-OVT-004 | AT-SHF-104 |
| FR-SHF-005 | Flexible schedules | The system shall support flexible schedules with core hours and required hours per day or week. | HROFF | Could / C | — | AT-SHF-105 |
| FR-SHF-006 | Shift assignments and changes | The system shall assign shifts to employees by date, preventing overlaps, and record changes with reason. | DEPTMGR | Must / C | BR-ATT-004 | AT-SHF-02 |
| FR-SHF-007 | Rest days and break schedules | The system shall record rest days and scheduled breaks and validate the configured weekly rest rule. | DEPTMGR | Must / C | — | AT-SHF-106 |
| FR-SHF-008 | Public holidays in schedules | The system shall mark public holidays from the applicable calendar and apply holiday rules for work on those days. | System | Must / C | BR-ATT-002 | AT-SHF-107 |
| FR-SHF-009 | Overtime eligibility on shifts | The system shall determine overtime eligibility by employee category and shift settings. | System | Must / C | BR-OVT-001 | AT-SHF-108 |
| FR-SHF-010 | Shift swaps | The system shall allow employees to request swaps with colleagues, require acceptance by the colleague and approval by the manager, and update both rosters. | EMPL | Should / C | BR-SEC-002 | AT-SHF-03 |
| FR-SHF-011 | Schedule publication | The system shall publish rosters for a period, notify employees and record the published version; later changes are versioned. | DEPTMGR | Should / C | — | AT-SHF-109 |
| FR-SHF-012 | Overnight attribution | The system shall attribute shifts and their hours to the start work date and payroll period of that work date. | System | Must / C | BR-ATT-004 | AT-SHF-01 |
| FR-SHF-013 | Minimum rest validation | The system shall warn or block (configurable) assignments that leave less than the configured rest between shifts. | System | Should / P | — | AT-SHF-110 |

## 6.10 Module LEV: Leave Management

| Element | Description |
| --- | --- |
| Module ID and name | LEV — Leave Management |
| Business purpose | Manage configurable leave types and policies, requests, approvals, balances, accruals, carry-forward and the effects of leave on attendance and payroll, without assuming legal entitlements. |
| Actors and user roles | EMPL (request); LINEMGR, DEPTMGR (approve); HROFF, HRMGR (policies, adjustments); PAYOFF (payroll effect) |
| Priority | Must Have |
| Business objectives | BO-07 |
| Preconditions | Leave types and policies configured and assigned; holiday calendars available. |
| Main workflow | (1) Employee submits a request (type, dates, half days, reason, attachment) in self-service. (2) System calculates working days requested using schedule and holidays and checks eligibility and balance. (3) Request routed to the approver(s) defined by the policy. (4) On approval, a leave transaction reduces the balance and daily attendance shows Leave. (5) Payroll uses approved leave and its paid/unpaid treatment for the period. |
| Alternative and exception workflows | A1 Cancellation of approved leave before or after it starts; A2 HR records leave on behalf of an employee; A3 Medical certificate required after N days of sick leave; A4 Leave encashment on separation or year-end where the policy permits (V-05); Cancellation of leave in a finalized payroll period: creates a payroll adjustment proposal; Policy change mid-year: new version applies from its effective date; past transactions unchanged |
| Validation rules | Dates within employment period; No overlap with other approved or pending leave; Sufficient balance unless the policy allows negative balance; Required documents attached by the deadline; Minimum notice per policy |
| Business rules | BR-LEV-001, BR-LEV-002, BR-LEV-003, BR-LEV-004, BR-LEV-005, BR-SEC-002 |
| Expected results | Balances are always explainable by an auditable list of transactions under the policy versions that applied. |
| Use cases | UC-10 |
| Database entities | leave_types, leave_policies, leave_policy_versions, employee_leave_policies, leave_balances, leave_transactions, leave_requests, leave_approvals |
| API groups | /api/v1/leave-types, /api/v1/leave-policies, /api/v1/leave-requests, /api/v1/leave-balances |
| Screens | SCR-10, SCR-11, SCR-24 |
| Acceptance criteria | Section 19.2.10: AT-LEV-01, AT-LEV-02, AT-LEV-03, AT-LEV-04 |

Leave policy definition (per leave type and policy version).

| Parameter | Meaning | Example (illustrative only, not a legal entitlement) |
| --- | --- | --- |
| Eligibility | Employee types, categories, minimum service, gender-neutral unless a legal rule requires otherwise | Permanent and fixed-term after 1 month |
| Accrual rule and frequency | Amount per period (monthly, yearly, per days worked), start date, proration for joiners | X days per month of service |
| Carry-forward | Maximum carried, expiry date of carried days | Up to N days, expire after M months |
| Maximum balance | Cap after which accrual stops | — |
| Unit | Days, half days or hours | Days and half days |
| Counting | Working days only or calendar days; holidays and rest days excluded or included | Working days |
| Required documentation | Document type and when required | Certificate after N consecutive days |
| Approval requirements | Approval chain, escalation, auto-approval for HR-recorded leave | Line manager then HR for > 5 days |
| Paid treatment | Paid at full rate, partial rate or unpaid; salary components included | Paid at basic salary + fixed allowances |
| Negative balance and encashment | Allowed or not; encashment conditions | Not allowed |
| Effective dates | Version validity | From 1 January |

All entitlement values for statutory leave types (annual, sick, maternity, special leave and others) must be confirmed against current law and the organisation’s policies before activation (V-05); the system ships with no default entitlement values.

Functional requirements — LEV

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-LEV-001 | Leave types | The system shall maintain leave types (annual, sick, personal, maternity or parental, unpaid, special and other configured types) with codes, names (EN/KM), unit and paid/unpaid default. | HRMGR | Must / C | — | AT-LEV-101 |
| FR-LEV-002 | Versioned leave policies | The system shall define leave policies per type with eligibility, accrual rule and frequency, carry-forward, maximum balance, documentation, approval chain, paid treatment and effective dates, versioned on change. | HRMGR | Must / C | BR-LEV-001, BR-PAY-002 | AT-LEV-102 |
| FR-LEV-003 | Policy assignment | The system shall assign policies to employees automatically by eligibility rules or manually with effective dates. | HROFF | Must / C | BR-LEV-001 | AT-LEV-103 |
| FR-LEV-004 | Leave requests | The system shall allow employees and HR on their behalf to submit requests for full days, half days or hours, showing the calculated duration and resulting balance before submission. | EMPL | Must / C | — | AT-LEV-01 |
| FR-LEV-005 | Duration calculation | The system shall calculate duration from the employee’s schedule, rest days and holiday calendar according to the policy counting rule. | System | Must / C | BR-LEV-004 | AT-LEV-02 |
| FR-LEV-006 | Approval workflow | The system shall route requests through the configured approval chain with delegation and escalation, preventing self-approval. | LINEMGR | Must / C | BR-SEC-002 | AT-LEV-03 |
| FR-LEV-007 | Leave balances | The system shall maintain balances per employee, leave type and leave year as the sum of transactions (opening, accrual, taken, adjustment, carry-forward, expiry, encashment). | System | Must / C | BR-LEV-001 | AT-LEV-01, AT-LEV-03 |
| FR-LEV-008 | Leave accrual | The system shall run scheduled accruals according to policy versions and record each accrual as a transaction. | System | Must / C | BR-LEV-001 | AT-LEV-104 |
| FR-LEV-009 | Carry-forward and expiry | The system shall process year-end carry-forward and expiry of carried days according to policy. | System | Must / C | BR-LEV-001 | AT-LEV-105 |
| FR-LEV-010 | Leave encashment | The system shall calculate encashment amounts where the policy permits, create a payroll input for approval and reduce the balance. | PAYOFF | Could / C | BR-LEV-002 | AT-LEV-106 |
| FR-LEV-011 | Leave cancellation | The system shall allow cancellation of pending or approved leave, restoring the balance and, for periods already paid, creating an adjustment proposal. | EMPL | Must / C | BR-LEV-005 | AT-LEV-04 |
| FR-LEV-012 | Leave calendar | The system shall show a team and department leave calendar within the user’s scope, showing leave type only to authorised users (others see “Away”). | LINEMGR | Should / C | BR-SEC-004 | AT-LEV-107 |
| FR-LEV-013 | Leave history and manual adjustments | The system shall show leave transactions history and allow HR adjustments with mandatory reason and approval. | HROFF | Must / C | BR-AUD-001 | AT-LEV-108 |
| FR-LEV-014 | Effect on attendance and payroll | The system shall mark approved leave days in attendance and provide payroll with paid and unpaid leave days per employee and period; payroll calculation is a separate, separately authorised step. | System | Must / C | BR-LEV-002 | AT-LEV-03 |
| FR-LEV-015 | Supporting documents | The system shall require and store supporting documents per policy with Confidential classification (medical documents Restricted). | EMPL | Should / C | BR-DOC-001 | AT-LEV-109 |

## 6.11 Module OVT: Overtime Management

| Element | Description |
| --- | --- |
| Module ID and name | OVT — Overtime Management |
| Business purpose | Control overtime from request or detection through approval to payroll, distinguishing recorded, approved, payroll-eligible and paid overtime, with configurable categories, rates and rounding. |
| Actors and user roles | EMPL (request); LINEMGR, DEPTMGR (approve); HRMGR, PAYMGR (rules); System (detection, calculation) |
| Priority | Must Have |
| Business objectives | BO-06, BO-08 |
| Preconditions | Overtime categories and rate rules configured and verified (V-04); schedules assigned. |
| Main workflow | (1) Overtime is requested in advance or detected from attendance beyond schedule. (2) Recorded overtime minutes are calculated and rounded per rule. (3) Manager approves hours (all, part or none) with reason. (4) Approved hours within payroll cut-off become payroll-eligible. (5) Payroll calculates overtime pay from approved, eligible hours, category and rate rule version. |
| Alternative and exception workflows | A1 Pre-approved overtime later confirmed by attendance; A2 Overtime for ineligible employee categories recorded for information only; A3 Late approval after cut-off moves to next period; Hours exceeding caps: approval requires HR; Rule not verified: overtime pay calculation blocked with exception |
| Validation rules | Approved hours ≤ recorded hours unless manual entry with reason; Category determined by day type (ordinary, rest day, public holiday) and time (night); Monthly or daily caps per configuration (legal limits to be confirmed, V-04) |
| Business rules | BR-OVT-001, BR-OVT-002, BR-OVT-003, BR-OVT-004, BR-SEC-002 |
| Expected results | Payroll overtime payments are always derived from approved, eligible hours and a verified rule version. |
| Use cases | UC-11 |
| Database entities | overtime_requests, overtime_records, overtime_approvals, overtime_categories, overtime_rule_versions |
| API groups | /api/v1/overtime-requests, /api/v1/overtime-records, /api/v1/overtime-rules |
| Screens | SCR-12 |
| Acceptance criteria | Section 19.2.11: AT-OVT-01, AT-OVT-02, AT-OVT-03 |

Overtime quantities (BR-OVT-001).

| Quantity | Definition | Source |
| --- | --- | --- |
| Recorded overtime | Minutes worked beyond the schedule, after grace and rounding | Attendance processing or approved request with attendance |
| Approved overtime | Minutes approved by an authorised approver | Approval record |
| Payroll-eligible overtime | Approved minutes for eligible employees within the period cut-off and caps | Payroll input collection |
| Calculated overtime payment | Eligible hours × hourly base × multiplier for the category | Payroll calculation with rule version |

Rate rules. Each category (ordinary day, weekly rest day, public holiday, night work, combinations) has a rule version with hourly base definition (e.g., monthly salary ÷ configured monthly hours), multiplier or fixed rate, eligibility and effective dates. No multipliers are pre-configured; values must be entered and verified (V-04) before activation. Rounding (D-07): recorded minutes rounded down to blocks (default 15 minutes) after a minimum threshold (default 30 minutes); amounts rounded per currency rule (Section 15.6).

Functional requirements — OVT

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-OVT-001 | Overtime requests | The system shall allow employees or managers to request overtime in advance with date, planned hours and reason. | EMPL | Should / C | — | AT-OVT-101 |
| FR-OVT-002 | Overtime detection | The system shall calculate recorded overtime from daily attendance beyond the schedule, applying thresholds and rounding. | System | Must / C | BR-OVT-003 | AT-OVT-01 |
| FR-OVT-003 | Overtime eligibility | The system shall determine eligibility by employee category, position and contract and record ineligible overtime for information only. | System | Must / C | BR-OVT-001 | AT-OVT-102 |
| FR-OVT-004 | Overtime categories | The system shall classify overtime by ordinary working day, weekly rest day, public holiday and night work, with configurable precedence for combinations. | System | Must / C | BR-OVT-004 | AT-OVT-103 |
| FR-OVT-005 | Overtime approval | The system shall require approval of overtime hours by an authorised approver who is not the employee, allowing partial approval with reason. | LINEMGR | Must / C | BR-OVT-002, BR-SEC-002 | AT-OVT-01, AT-OVT-03 |
| FR-OVT-006 | Configurable overtime rates | The system shall store rate rules per category as versioned configurations with hourly base, multiplier or fixed rate, eligibility, effective dates and verification reference; no rates are hard-coded. | PAYMGR | Must / C | BR-OVT-004, BR-PAY-002 | AT-OVT-02 |
| FR-OVT-007 | Distinct overtime quantities | The system shall store and display recorded, approved, payroll-eligible and paid overtime separately for each employee and period. | System | Must / C | BR-OVT-001 | AT-OVT-01 |
| FR-OVT-008 | Overtime calculation | The system shall calculate overtime pay in payroll from payroll-eligible hours and the rule version effective on the work date. | System | Must / C | BR-PAY-001 | AT-OVT-02 |
| FR-OVT-009 | Overtime caps | The system shall apply configurable daily, weekly or monthly caps and require additional approval above them. | HRMGR | Should / P | — | AT-OVT-104 |
| FR-OVT-010 | Overtime history and reports | The system shall show overtime history and provide hours and payment reports (RPT-17, RPT-35). | DEPTMGR | Must / C | — | AT-OVT-105 |
| FR-OVT-011 | Late approvals | The system shall move approvals made after the payroll cut-off to the next open period as eligible hours with the original work date. | System | Must / P | BR-ATT-006 | AT-OVT-106 |

## 6.12 Module PCF: Payroll Configuration

| Element | Description |
| --- | --- |
| Module ID and name | PCF — Payroll Configuration |
| Business purpose | Provide a configurable payroll engine: periods and frequencies, components, classifications, formulas, rounding, currencies and allocation — changeable by authorised administrators without code changes, with versioning and approval. |
| Actors and user roles | PAYMGR (configure); FINOFF (review accounting mapping); HRDIR or OWNER (approve); AUDITOR (review) |
| Priority | Must Have |
| Business objectives | BO-08, BO-09, BO-10 |
| Preconditions | Payroll calendars defined; legal and policy items verified for statutory components (V-01 to V-03). |
| Main workflow | (1) Payroll Manager defines salary components with type, calculation method, classification and formula. (2) Changes are saved as a new draft version. (3) Version tested in a simulation run against sample employees. (4) Version approved by a second authorised user and activated from an effective date. (5) Payroll runs use the versions effective for the period. |
| Alternative and exception workflows | A1 Component retired from a date; A2 Simulation comparison between current and new version; Attempt to edit an active version: rejected; a new version must be created |
| Validation rules | Formula syntax and references validated; no circular references; Component codes unique; Effective date not inside a finalized period; Approver ≠ author |
| Business rules | BR-PAY-002, BR-PAY-009, BR-PAY-016, BR-SEC-002 |
| Expected results | Every payroll calculation can be traced to specific, approved component and formula versions. |
| Use cases | UC-13 |
| Database entities | payroll_frequencies, salary_components, salary_component_versions, payroll_formulas, rounding_rules, payroll_calendars, payroll_periods, gl_mappings |
| API groups | /api/v1/payroll/components, /api/v1/payroll/formulas, /api/v1/payroll/calendars, /api/v1/payroll/periods |
| Screens | SCR-13, SCR-25 |
| Acceptance criteria | Section 19.2.12: AT-PCF-01, AT-PCF-02, AT-PCF-03 |

Component types and attributes. Type: Earning (basic, allowance, bonus, commission, overtime, other), Deduction (employee contribution, tax, advance or loan repayment, other authorised), Employer contribution, Benefit (non-cash, informational), Information (e.g., worked days). Attributes: calculation method (fixed amount, rate × base, hours × rate, formula, input from module, percentage of another component), proration (yes/no, method), taxable classification and contribution base classification (values per V-01 to V-03), recurrence (recurring, one-off), payslip display (EN/KM labels, order, show on payslip), GL account mapping, rounding rule, effective dates, approval status.

Formula language. A restricted expression language (no code execution) with arithmetic, min, max, round, conditionals and references to inputs (e.g., BASIC, DAYS_WORKED, OT_HOURS_ORD, COMPONENT('TRANSPORT')). Formulas are parsed and evaluated by the backend engine using decimal arithmetic.

Payroll frequencies and MVP. Supported by design: monthly, semi-monthly or biweekly, weekly, daily and hourly-paid employees. MVP: monthly payroll (most common for salaried staff) with hourly and daily rates calculated inside the monthly run for hourly/casual workers. Weekly and biweekly calendars are Phase 6 unless confirmed otherwise (D-03); some sectors may require more frequent payment, which must be confirmed (V-09).

Functional requirements — PCF

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-PCF-001 | Payroll periods and frequencies | The system shall generate payroll periods from payroll calendars for monthly, biweekly, weekly and daily frequencies (MVP: monthly). | PAYMGR | Must / C | — | AT-PCF-101 |
| FR-PCF-002 | Salary components | The system shall maintain salary components with code, names (EN/KM), type, calculation method, recurrence, payslip display and order. | PAYMGR | Must / C | — | AT-PCF-102 |
| FR-PCF-003 | Earnings, allowances, bonuses and commissions | The system shall support earnings components including basic salary, allowances, bonuses, commissions and overtime as configured components. | PAYMGR | Must / C | — | AT-PCF-103 |
| FR-PCF-004 | Deductions and contributions | The system shall support employee deductions, employee contributions and employer contributions as configured components linked to authorisations or statutory rules. | PAYMGR | Must / C | BR-PAY-012 | AT-PCF-104 |
| FR-PCF-005 | Benefits classification | The system shall classify benefits separately from cash earnings and include them in payroll only as configured (informational, taxable value or cash). | PAYMGR | Should / C | BR-BEN-001 | AT-PCF-105 |
| FR-PCF-006 | Taxable and contribution-base classification | The system shall record for each component whether and how it is included in each statutory base, with values entered only after verification (V-01 to V-03). | PAYMGR | Must / C | BR-STA-001 | AT-PCF-106 |
| FR-PCF-007 | Payroll formulas | The system shall allow formulas in a restricted expression language, validated for syntax, references and circularity, and evaluated with decimal arithmetic. | PAYMGR | Must / C | BR-PAY-009 | AT-PCF-03 |
| FR-PCF-008 | Versioning and approval of configuration | The system shall version every change to components, formulas, rounding and allocation rules, require approval by a second authorised user and activate the version from an effective date. | PAYMGR | Must / C | BR-PAY-002, BR-SEC-002 | AT-PCF-01, AT-PCF-02 |
| FR-PCF-009 | Rounding rules | The system shall configure decimal precision for intermediate values and rounding method and increment per currency for final amounts. | PAYMGR | Must / C | BR-PAY-009 | AT-PCF-107 |
| FR-PCF-010 | Payroll currency | The system shall configure payroll currency per company and optionally per employee (USD or KHR) and record the exchange rate source and rate used for conversions. | PAYMGR | Must / C | BR-PAY-009 | AT-PCF-108 |
| FR-PCF-011 | Department and branch allocation | The system shall allocate payroll costs to branch, department and cost centre using the assignments and allocation percentages effective on each day. | System | Should / C | BR-ORG-002 | AT-PCF-109 |
| FR-PCF-012 | Simulation run | The system shall run simulations of a configuration version on selected employees and compare results with the current version without affecting real runs. | PAYMGR | Should / P | — | AT-PCF-110 |
| FR-PCF-013 | Accounting mapping | The system shall map components to general-ledger accounts and cost centres for the payroll journal export. | FINOFF | Should / P | — | AT-PCF-111 |

## 6.13 Module SAL: Salary Structure Management

| Element | Description |
| --- | --- |
| Module ID and name | SAL — Salary Structure Management |
| Business purpose | Define salary structures and assign effective-dated salary components to employees, preserving salary history and restricting access to salary information. |
| Actors and user roles | PAYMGR, HRMGR (define and assign); HRDIR or OWNER (approve changes above thresholds); PAYOFF (prepare) |
| Priority | Must Have |
| Business objectives | BO-08, BO-15 |
| Preconditions | Salary components configured; employee has an active contract. |
| Main workflow | (1) Define salary structures (templates) by grade, position, department or contract type. (2) Assign a structure to an employee and set component values within allowed ranges. (3) Submit salary assignment or change with effective date and reason. (4) Approve; the assignment becomes effective and history is kept. (5) Payroll uses the assignment values effective for each day of the period. |
| Alternative and exception workflows | A1 Mass salary increase by percentage or table with approval; A2 Retroactive increase generating adjustments; A3 Temporary allowance with end date; Change effective mid-period: proration according to the component’s method; Change above threshold: second-level approval |
| Validation rules | Values within grade range unless exception approved; Effective date not inside a finalized period unless retroactive flag set; Currency consistent with the employee’s payroll currency; Minimum wage check where configured (values to be confirmed, V-12) |
| Business rules | BR-SAL-001, BR-PAY-001, BR-PAY-016, BR-SEC-001, BR-SEC-002 |
| Expected results | The salary of any employee on any date is known, approved and historically preserved. |
| Use cases | UC-12 |
| Database entities | salary_structures, salary_structure_components, employee_salary_assignments, employee_salary_assignment_lines, salary_change_requests |
| API groups | /api/v1/salary-structures, /api/v1/employees/{id}/salary-assignments, /api/v1/salary-change-requests |
| Screens | SCR-13 |
| Acceptance criteria | Section 19.2.13: AT-SAL-01, AT-SAL-02, AT-SAL-03 |

Mid-period salary change (default, configurable per component, D-13). Fixed monthly components are prorated by calendar days (amount × days in force ÷ calendar days in period) or by working days (scheduled working days in force ÷ scheduled working days in period). The method is a configuration choice, not a legal default; it must be confirmed (V-09). Hourly and daily rates use the rate in force on each work date. Example: basic salary 600 USD to 720 USD effective 16 June (30-day month, calendar-day method): 600 × 15/30 + 720 × 15/30 = 300.00 + 360.00 = 660.00 USD (illustrative).

Functional requirements — SAL

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-SAL-001 | Salary structures | The system shall define salary structures as sets of components with default values or ranges applicable by grade, position, department or contract type. | PAYMGR | Must / C | — | AT-SAL-101 |
| FR-SAL-002 | Employee salary assignment | The system shall assign components and values to an employee with effective-from and effective-to dates. | PAYOFF | Must / C | BR-PAY-001 | AT-SAL-102 |
| FR-SAL-003 | Example components | The system shall support basic salary, fixed allowances (housing, transportation, meal, communication, position), performance bonus, commission, overtime pay, other earnings, deductions and employer benefits as configurable components, none mandatory. | PAYMGR | Must / C | — | AT-SAL-103 |
| FR-SAL-004 | Variation by employee, grade, position, department, contract type and date | The system shall resolve the applicable structure and values by employee override first, then contract, position, grade and department defaults, for each effective date. | System | Must / C | BR-PAY-001 | AT-SAL-104 |
| FR-SAL-005 | Salary history | The system shall preserve every salary assignment version with values, effective dates, reason, requester and approver. | System | Must / C | BR-SAL-001 | AT-SAL-03 |
| FR-SAL-006 | Restricted access | The system shall show salary information only to users holding salary-view permission within their scope and to the employee for their own record, and log every view of a salary record. | System | Must / C | BR-SEC-001 | AT-SAL-02 |
| FR-SAL-007 | Salary change requests and approval | The system shall require approval of salary changes, with multi-level approval above configured thresholds, and prevent requesters from approving their own requests. | HRMGR | Must / C | BR-SEC-002 | AT-SAL-105 |
| FR-SAL-008 | Mid-period proration | The system shall prorate fixed components when values change, start or end within a period, using the method configured per component. | System | Must / C | BR-PAY-016 | AT-SAL-01 |
| FR-SAL-009 | Mass salary changes | The system shall apply percentage or table-based changes to a selected population as one approved batch of individual change records. | PAYMGR | Should / C | BR-SAL-001 | AT-SAL-106 |
| FR-SAL-010 | Grade range validation | The system shall warn when values fall outside grade ranges and require exception approval. | System | Should / P | — | AT-SAL-107 |
| FR-SAL-011 | Calculation method and treatment declaration | The system shall require every component used in a structure to have a calculation method, proration method, taxable and contribution-base classification and payslip treatment before activation. | PAYMGR | Must / C | BR-PAY-002 | AT-SAL-108 |
| FR-SAL-012 | Retroactive salary changes | The system shall create retroactive adjustment proposals when a change is effective in a finalized period. | System | Must / C | BR-PAY-017 | AT-SAL-109 |

## 6.14 Module PAY: Payroll Processing

| Element | Description |
| --- | --- |
| Module ID and name | PAY — Payroll Processing |
| Business purpose | Run payroll for a period through a controlled lifecycle — create, calculate, validate, review, approve, finalize, issue payslips, prepare payments, close — with duplicate-run prevention, separation of duties and controlled corrections. |
| Actors and user roles | PAYOFF (prepare, calculate); PAYMGR (review, submit, finalize); HRDIR, OWNER or FINOFF (approve per configuration); System |
| Priority | Must Have |
| Business objectives | BO-08, BO-09, BO-10 |
| Preconditions | Payroll period open; attendance and leave approved for the period or exceptions accepted; configuration and statutory rule versions active. |
| Main workflow | (1) Create payroll run for a period and scope (company, payroll calendar, optionally branch). (2) Identify eligible employees and lock inputs snapshot. (3) Calculate (background job). (4) Review results and exception report; resolve or accept exceptions. (5) Submit for approval. (6) Approve (one or more levels). (7) Finalize: results become immutable. (8) Generate payslips. (9) Prepare payment instructions; record payment status. (10) Close the period. |
| Alternative and exception workflows | A1 Recalculate before approval after input corrections; A2 Reject at review or approval, returning to Calculated; A3 Off-cycle run (final pay, bonus) for selected employees; A4 Supplemental or adjustment run after finalization; Calculation job failure: run returns to Draft with error log; partial results discarded; Input changed after calculation: run flagged Stale and must be recalculated before submission |
| Validation rules | One regular run per period and scope (BR-PAY-008); All blocking exceptions resolved before submission; Approver ≠ preparer; finalizer holds finalize permission; Totals reconcile to employee results |
| Business rules | BR-PAY-003, BR-PAY-004, BR-PAY-005, BR-PAY-006, BR-PAY-007, BR-PAY-008, BR-PAY-010, BR-PAY-013, BR-PAY-015, BR-PPM-001, BR-SEC-002 |
| Expected results | Each finalized run is complete, approved, reproducible and immutable; payments and corrections are tracked separately. |
| Use cases | UC-14, UC-17 |
| Database entities | payroll_periods, payroll_runs, payroll_run_employees, payroll_input_snapshots, payroll_items, payroll_exceptions, payroll_approvals, payroll_adjustments |
| API groups | /api/v1/payroll/runs, /api/v1/payroll/runs/{run_id}/calculate, /submit, /approve, /reject, /finalize, /adjustments, /close |
| Screens | SCR-14, SCR-15, SCR-16 |
| Acceptance criteria | Section 19.2.14: AT-PAY-01, AT-PAY-02, AT-PAY-03, AT-PAY-04, AT-PAY-05 |

Payroll run statuses and permitted actions.

| Status | Meaning | Permitted actions | Who |
| --- | --- | --- | --- |
| Draft | Run created; scope defined | Edit scope, add/remove employees, calculate, cancel | PAYOFF |
| Calculating | Background calculation in progress | View progress; cancel job | System |
| Calculated | Results available | View, recalculate, resolve exceptions, mark under review, cancel | PAYOFF |
| Under Review | Payroll Manager reviewing | Return to Calculated (reject), submit | PAYMGR |
| Submitted | Awaiting approval | Approve, reject (to Calculated) | Approver(s) |
| Approved | All approval levels complete | Finalize, reject (to Calculated) | PAYMGR (finalize) |
| Finalized | Immutable results | Generate payslips, prepare payments, create adjustment / supplemental run | PAYMGR, PAYOFF |
| Payment Pending | Payment batch prepared | Record payment results | PAYOFF, FINOFF |
| Partially Paid | Some payments completed or failed | Record results, reissue failed | PAYOFF, FINOFF |
| Paid | All net pay settled | Close period | PAYMGR |
| Reversed | Finalized run reversed by an authorised reversal run (rare; e.g., run made for wrong scope before payment) | View only | — |

Payment statuses are tracked per employee payment and summarised on the run, separately from approval status (BR-PPM-001). A run in Draft or Calculated may be cancelled (kept for audit, not deleted).

Functional requirements — PAY

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-PAY-001 | Create payroll run | The system shall create a run for a payroll period and scope with type (regular, off-cycle, supplemental, adjustment) and prevent a second regular run for the same period and scope. | PAYOFF | Must / C | BR-PAY-008 | AT-PAY-01 |
| FR-PAY-002 | Eligible employee identification | The system shall include employees eligible in the period by status, dates and payroll calendar, list inclusions and exclusions with reasons, and allow authorised manual exclusion with reason. | PAYOFF | Must / C | BR-PAY-003 | AT-PAY-101 |
| FR-PAY-003 | Input snapshot | The system shall capture an input snapshot per employee (assignment, salary versions, attendance totals, approved overtime, approved leave, loan instalments, one-off inputs, rule versions) used for calculation. | System | Must / P | BR-PAY-014 | AT-PAY-102 |
| FR-PAY-004 | Attendance, overtime and leave import | The system shall retrieve approved attendance, payroll-eligible overtime and approved leave for the period and report employees with unapproved or incomplete data as exceptions. | System | Must / C | BR-ATT-006, BR-LEV-002 | AT-PAY-103 |
| FR-PAY-005 | Calculation of earnings, deductions and net pay | The system shall calculate earnings, allowances, bonuses, deductions, taxes and contributions, gross pay, total deductions and net pay using the calculation engine (Section 15). | System | Must / C | BR-PAY-004 | AT-PAY-104 |
| FR-PAY-006 | Validation and exception report | The system shall validate results (negative net pay, missing bank details, large variance from previous period, missing inputs, inactive rules, zero pay) and generate an exception report with severity Blocking or Warning. | System | Must / C | BR-PAY-011 | AT-PAY-105 |
| FR-PAY-007 | Recalculation before approval | The system shall allow recalculation of all or selected employees while the run is Draft or Calculated and mark the run Stale when inputs change after calculation. | PAYOFF | Must / C | BR-PAY-013 | AT-PAY-04 |
| FR-PAY-008 | Review and submission | The system shall allow the Payroll Manager to review results with variance analysis and submit the run for approval when no blocking exceptions remain. | PAYMGR | Must / C | BR-PAY-007 | AT-PAY-106 |
| FR-PAY-009 | Approval workflow | The system shall route submitted runs to configured approvers (one or more levels, by total amount), record decisions with comments and prevent preparers from approving. | HRDIR | Must / C | BR-PAY-007, BR-SEC-002 | AT-PAY-02 |
| FR-PAY-010 | Finalization | The system shall finalize approved runs, making results immutable, recording finalizer and timestamp and computing a content hash of the results. | PAYMGR | Must / C | BR-PAY-005 | AT-PAY-03 |
| FR-PAY-011 | State-transition control | The system shall change run status only through explicit transition endpoints that check permissions and preconditions; status fields cannot be edited directly. | System | Must / C | BR-PAY-005 | AT-PAY-03 |
| FR-PAY-012 | Post-finalization corrections | The system shall correct finalized payroll only by adjustment items in a later run, supplemental runs or authorised reversal runs, each linked to the original. | PAYMGR | Must / C | BR-PAY-006 | AT-PAY-107 |
| FR-PAY-013 | Off-cycle and supplemental runs | The system shall support off-cycle runs (final pay, bonus) and supplemental runs for selected employees in a period, with the same approval controls. | PAYOFF | Should / C | BR-PAY-008 | AT-PAY-108 |
| FR-PAY-014 | Payroll totals reconciliation | The system shall verify before submission and finalization that run totals equal the sum of employee results and that each employee gross minus deductions equals net. | System | Must / C | BR-PAY-010 | AT-PAY-05 |
| FR-PAY-015 | Close payroll period | The system shall close the period when all runs are Paid or explicitly closed with outstanding payments listed, locking attendance and leave inputs for the period. | PAYMGR | Must / C | BR-PAY-015 | AT-PAY-109 |
| FR-PAY-016 | Payroll run history and comparison | The system shall keep all runs, versions of calculation (before finalization) and approvals, and compare a run with the previous period. | PAYMGR | Should / C | — | AT-PAY-110 |

## 6.15 Module CAL: Payroll Calculation Rules

| Element | Description |
| --- | --- |
| Module ID and name | CAL — Payroll Calculation Rules |
| Business purpose | Define deterministic calculation rules for gross pay, deductions and net pay, precision and rounding, proration, partial periods, unpaid leave, overtime, bonuses, retroactive adjustments, negative net pay and deduction controls. |
| Actors and user roles | PAYMGR (configure, review); System (calculate); AUDITOR (verify) |
| Priority | Must Have |
| Business objectives | BO-08, BO-09 |
| Preconditions | Components and policies configured and approved. |
| Main workflow | (1) Resolve inputs for each employee and day of the period. (2) Calculate earnings by component. (3) Calculate gross pay and statutory bases. (4) Calculate statutory and other deductions in configured order. (5) Apply deduction controls and negative-net-pay handling. (6) Round per rules and calculate net pay. (7) Store result lines with trace data. |
| Alternative and exception workflows | A1 Partial period for joiners and leavers; A2 Retroactive differences calculated and added as adjustment lines; Negative net pay: blocking exception; deductions deferred per policy (BR-PAY-011); Missing rate or rule: blocking exception |
| Validation rules | All amounts NUMERIC/Decimal; no binary floating point; Deduction order and caps respected; Net pay = gross pay − total deductions after rounding |
| Business rules | BR-PAY-004, BR-PAY-009, BR-PAY-011, BR-PAY-012, BR-PAY-016, BR-PAY-017, BR-LON-001 |
| Expected results | Identical inputs and rule versions always produce identical results, each line explainable by its formula and inputs. |
| Use cases | UC-14 |
| Database entities | payroll_items, payroll_item_traces, payroll_deductions, payroll_adjustments, rounding_rules |
| API groups | /api/v1/payroll/runs/{run_id}/employees/{employee_id}/calculation |
| Screens | SCR-15 |
| Acceptance criteria | Section 19.2.15: AT-CAL-01, AT-CAL-02, AT-CAL-03, AT-CAL-04 |

Illustrative calculation structure (components and treatment depend on approved payroll policies and applicable laws; Section 15 gives the full design):

- Gross Pay = Basic Salary (after proration and unpaid-leave deduction) + Eligible Allowances + Approved Overtime + Bonuses + Commissions + Other Earnings + Adjustments (earnings)

- Total Deductions = Configured Employee Contributions + Applicable Taxes + Approved Advance or Loan Repayments + Other Authorised Deductions + Adjustments (deductions)

- Net Pay = Gross Pay − Total Deductions

Employer contributions are calculated and reported but do not reduce net pay.

Functional requirements — CAL

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-CAL-001 | Gross pay calculation | The system shall calculate gross pay as the sum of earnings components classified as cash earnings, including earning adjustments. | System | Must / C | BR-PAY-004 | AT-CAL-101 |
| FR-CAL-002 | Total deductions and net pay | The system shall calculate total deductions as the sum of deduction components and net pay as gross pay minus total deductions, storing each separately. | System | Must / C | BR-PAY-004 | AT-CAL-102 |
| FR-CAL-003 | Decimal precision | The system shall use decimal arithmetic with 6 decimal places for intermediate values and store final amounts at the currency’s minor-unit precision (USD 2 decimals, KHR 0 decimals) unless configured otherwise. | System | Must / C | BR-PAY-009 | AT-CAL-103 |
| FR-CAL-004 | Currency rounding | The system shall round final component amounts using the configured method (default half-up) and increment (e.g., KHR to 100 riel if configured) and record rounding differences. | System | Must / C | BR-PAY-009 | AT-CAL-104 |
| FR-CAL-005 | Salary proration | The system shall prorate fixed components for changes, joiners and leavers by calendar days, working days or fixed 30-day basis as configured per component. | System | Must / C | BR-PAY-016 | AT-CAL-105 |
| FR-CAL-006 | Partial-period employment | The system shall calculate pay for employees joining or leaving within the period from the start date to the last paid day. | System | Must / C | BR-PAY-016 | AT-CAL-106 |
| FR-CAL-007 | Unpaid leave deductions | The system shall deduct unpaid leave and unauthorised absence as configured (days × daily rate of the configured components) after HR approval of the absence status. | System | Must / C | BR-LEV-002 | AT-CAL-01 |
| FR-CAL-008 | Overtime calculation | The system shall calculate overtime as eligible hours × hourly base × multiplier per category using the rule version effective on the work date. | System | Must / C | BR-OVT-004 | AT-CAL-107 |
| FR-CAL-009 | Bonus treatment | The system shall pay bonuses as one-off or recurring components with configured taxable and contribution-base treatment and approval. | System | Must / C | BR-STA-001 | AT-CAL-108 |
| FR-CAL-010 | Retroactive salary adjustments | The system shall calculate retroactive differences per past period by re-running the calculation for that period with corrected inputs and original rule versions, and pay the difference as adjustment lines in the current run. | System | Must / C | BR-PAY-017 | AT-CAL-109 |
| FR-CAL-011 | Negative net pay handling | The system shall never finalize a negative net pay; it shall raise a blocking exception and, per policy, defer lowest-priority deductions to the next period or set net pay to zero with a carried-forward balance after approval. | PAYMGR | Must / C | BR-PAY-011 | AT-CAL-02 |
| FR-CAL-012 | Minimum and maximum deduction controls | The system shall apply configured caps on total or specific deductions (as an amount or percentage of net or gross) and minimum net pay protection, with values confirmed against law (V-07). | System | Must / C | BR-PAY-012 | AT-CAL-110 |
| FR-CAL-013 | Deduction authorisation check | The system shall include a non-statutory deduction only when a valid authorisation record exists (policy, employee consent, court order or approved loan) for the period. | System | Must / C | BR-PAY-012, BR-LON-001 | AT-CAL-03 |
| FR-CAL-014 | Calculation trace | The system shall store for each result line the formula, inputs, rule version, intermediate values and rounding applied. | System | Must / C | BR-PAY-014 | AT-CAL-04 |
| FR-CAL-015 | Payroll correction handling | The system shall represent corrections as adjustment lines referencing the original run, period and component. | System | Must / C | BR-PAY-006 | AT-CAL-111 |
| FR-CAL-016 | Deterministic order of calculation | The system shall evaluate components in a defined dependency order and produce identical results for identical inputs and versions. | System | Must / P | BR-PAY-014 | AT-CAL-04 |

## 6.16 Module STA: Payroll Tax and Statutory Contributions

| Element | Description |
| --- | --- |
| Module ID and name | STA — Payroll Tax and Statutory Contributions |
| Business purpose | Provide a configurable, versioned rules engine for income tax, employer and employee contributions and related statutory items, activated only after authoritative verification, and preserve rule versions used by historical payroll. |
| Actors and user roles | PAYMGR (configure); external tax or legal adviser (verify); HRDIR, FINOFF or OWNER (approve activation); AUDITOR (review) |
| Priority | Must Have |
| Business objectives | BO-10, BO-18 |
| Preconditions | Statutory requirements researched and confirmed by a qualified professional (V-01 to V-03, V-11). |
| Main workflow | (1) Payroll Manager creates a rule with jurisdiction, category, basis, rate or formula, thresholds and effective dates. (2) Rule tested on sample cases with expected results provided by the adviser. (3) Verification reference recorded (source document, adviser, date). (4) Rule approved by a second authorised user and activated. (5) Payroll uses the version effective for each period; results store the version. |
| Alternative and exception workflows | A1 Rule change from a future date (new version); A2 Rule expires; A3 Correction of an erroneous version: superseded with retroactive adjustment proposal; Payroll period without active required rule: blocking exception; Attempt to edit an active or used version: rejected |
| Validation rules | Version effective dates do not overlap for the same rule and category; Activation requires verification reference and approval; Tests attached and passing for activation |
| Business rules | BR-STA-001, BR-STA-002, BR-STA-003, BR-PAY-002 |
| Expected results | Statutory calculations use only verified, approved, effective-dated rule versions; historical results never change when rules change. |
| Use cases | UC-13 |
| Database entities | payroll_rules, payroll_rule_versions, payroll_rule_brackets, payroll_rule_tests, tax_configurations, contribution_configurations, statutory_filings |
| API groups | /api/v1/payroll/statutory-rules, /api/v1/payroll/statutory-rules/{id}/versions, /activate |
| Screens | SCR-25 |
| Acceptance criteria | Section 19.2.16: AT-STA-01, AT-STA-02, AT-STA-03 |

Rule record. Rule identifier; name; jurisdiction (country, optionally province); type (employee income tax, employer contribution, employee contribution, social security, other); applicable employee category (e.g., resident/non-resident status, employment type — categories themselves to be confirmed); calculation basis (taxable income definition: included components, exemptions, deductions such as dependants where applicable); method (flat rate, progressive brackets, fixed amount, formula); rates, thresholds, minimum and maximum (ceiling) bases; currency and exchange-rate rule for the calculation; rounding; filing period and reporting classification; effective and expiration dates; approval status (Draft, Verified, Approved, Active, Superseded, Expired); verification reference (source, adviser, date); version history.

No values are provided in this SRS. Items such as tax on salary, fringe benefit treatment and National Social Security Fund contributions must be configured from current official sources and confirmed by a qualified Cambodian tax or payroll professional (V-01 to V-03). Calculations shown in this document use explicitly fictitious rules (e.g., ILL-TAX-01) only to demonstrate mechanics.

Functional requirements — STA

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-STA-001 | Statutory rule definition | The system shall define statutory rules with identifier, jurisdiction, type, applicable employee category, calculation basis, method, rates or formula, thresholds, minimum and maximum bases, rounding, filing period and reporting classification. | PAYMGR | Must / C | BR-STA-001 | AT-STA-101 |
| FR-STA-002 | Progressive brackets and thresholds | The system shall support progressive brackets, flat rates, fixed amounts, thresholds, exemptions, ceilings and formulas, without any pre-loaded values. | PAYMGR | Must / C | BR-STA-001 | AT-STA-102 |
| FR-STA-003 | Taxable income definition | The system shall build each statutory base from components flagged for that base, minus configured exemptions or deductions. | System | Must / C | BR-STA-001 | AT-STA-103 |
| FR-STA-004 | Effective dating and versioning | The system shall version rules with effective and expiration dates and prevent overlapping versions for the same rule and category. | PAYMGR | Must / C | BR-PAY-002 | AT-STA-03 |
| FR-STA-005 | Verification reference | The system shall require a verification reference (source document, adviser name, date) and attached test cases before a version can be approved. | PAYMGR | Must / C | BR-STA-002 | AT-STA-01 |
| FR-STA-006 | Approval and activation | The system shall require approval by a second authorised user and activate the version only in production after approval. | HRDIR | Must / C | BR-STA-002, BR-SEC-002 | AT-STA-01 |
| FR-STA-007 | Rule test cases | The system shall store test cases (inputs and expected outputs supplied by the adviser) per version and run them automatically before activation and after each release. | PAYMGR | Must / P | BR-STA-002 | AT-STA-104 |
| FR-STA-008 | Historical preservation | The system shall store the rule version used on every payroll result and never recalculate finalized results with newer versions. | System | Must / C | BR-STA-003 | AT-STA-02 |
| FR-STA-009 | Future rule changes | The system shall apply new versions only to periods on or after their effective date and show which upcoming runs will be affected. | PAYMGR | Must / C | BR-STA-003 | AT-STA-02 |
| FR-STA-010 | Employer and employee contributions | The system shall calculate employer and employee contributions separately, showing employer contributions in reports and employee contributions as deductions. | System | Must / C | BR-PAY-004 | AT-STA-105 |
| FR-STA-011 | Currency and exchange rate for statutory calculation | The system shall calculate statutory amounts in the currency required by the rule, using a configured exchange-rate source and recording the rate (requirement to be confirmed, V-01). | System | Must / P | BR-PAY-009 | AT-STA-106 |
| FR-STA-012 | Statutory summaries for filing preparation | The system shall produce statutory summaries by filing period and classification to support preparation of filings; filing formats are added only after confirmation (V-11). | PAYOFF | Should / C | BR-RPT-001 | AT-STA-107 |
| FR-STA-013 | Missing rule exception | The system shall raise a blocking exception when a required statutory rule has no active version for the period. | System | Must / P | BR-STA-001 | AT-STA-108 |

## 6.17 Module PSL: Payslip Generation

| Element | Description |
| --- | --- |
| Module ID and name | PSL — Payslip Generation |
| Business purpose | Produce accurate, bilingual payslips from finalized payroll results and make them available securely to each employee and authorised staff, with controlled reissue and historical access. |
| Actors and user roles | PAYOFF (generate, reissue); PAYMGR (approve reissue); EMPL (view own); System |
| Priority | Must Have |
| Business objectives | BO-08, BO-17 |
| Preconditions | Payroll run Finalized; payslip template configured. |
| Main workflow | (1) After finalization, payslip generation job runs for all employees in the run. (2) Each payslip is rendered to PDF from stored results using the template version, in the employee’s preferred language or bilingual. (3) Payslips are stored in protected storage and published to self-service on the release date. (4) Employees are notified; optional email delivery with password-protected PDF or secure link. (5) Downloads are logged. |
| Alternative and exception workflows | A1 Reissue after template or data presentation correction (same amounts); A2 Adjustment payslip for supplemental runs; Rendering failure for an employee: retried; listed in job report; Email bounce: recorded; payslip still in self-service |
| Validation rules | Generated only for Finalized runs; Payslip totals equal stored results; Template version approved |
| Business rules | BR-PSL-001, BR-PSL-002, BR-PAY-005, BR-SEC-001 |
| Expected results | Each employee can access only their own payslips; payslip figures always match finalized results. |
| Use cases | UC-15 |
| Database entities | payslips, payslip_templates, payslip_versions, document_access_logs |
| API groups | /api/v1/payslips, /api/v1/payslips/{payslip_id}, /api/v1/payslips/{payslip_id}/download, /api/v1/payroll/runs/{run_id}/payslips/generate |
| Screens | SCR-17 |
| Acceptance criteria | Section 19.2.17: AT-PSL-01, AT-PSL-02, AT-PSL-03 |

Functional requirements — PSL

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-PSL-001 | Payslip content | The system shall generate payslips with configurable fields: employer information, employee ID, name, department, position, payroll period, basic salary, allowances, overtime, bonuses, gross pay, deductions, taxes and contributions, net pay, payment status, currency, year-to-date totals (optional) and notes. | System | Must / C | BR-PSL-001 | AT-PSL-101 |
| FR-PSL-002 | PDF generation | The system shall render payslips as PDF from an approved HTML template version using a Khmer-capable rendering engine and embedded fonts. | System | Must / C | — | AT-PSL-02 |
| FR-PSL-003 | English and Khmer text | The system shall produce payslips in English, Khmer or bilingual layout per employee preference and company setting, with correct Khmer shaping. | System | Must / C | — | AT-PSL-02 |
| FR-PSL-004 | Generation only from finalized results | The system shall generate official payslips only for Finalized runs; drafts for review are watermarked “DRAFT – NOT A PAYSLIP”. | System | Must / C | BR-PAY-005 | AT-PSL-102 |
| FR-PSL-005 | Employee self-service access | The system shall publish payslips to the employee’s self-service on the configured release date. | EMPL | Must / C | BR-PSL-001 | AT-PSL-01 |
| FR-PSL-006 | Controlled download permissions | The system shall allow downloads only by the employee and users holding payslip-view permission within scope, via short-lived signed URLs, logging each access. | System | Must / C | BR-SEC-001, BR-DOC-001 | AT-PSL-01 |
| FR-PSL-007 | Email delivery | The system shall optionally email payslips as password-protected PDFs or as a notification with a link requiring sign-in (recommended). | System | Should / C | — | AT-PSL-103 |
| FR-PSL-008 | Payslip reissue | The system shall reissue a payslip as a new version with reason and approval, marking it “Reissued” and keeping the previous version; amounts can change only through an adjustment run. | PAYMGR | Must / C | BR-PSL-002 | AT-PSL-03 |
| FR-PSL-009 | Historical payslip access | The system shall keep payslips for the configured retention period and allow employees to access their past payslips while their account is active. | EMPL | Must / C | — | AT-PSL-104 |
| FR-PSL-010 | No disclosure of others’ data | The system shall ensure a payslip contains data of one employee only and that bulk payslip files are available only to authorised payroll users. | System | Must / C | BR-PSL-001 | AT-PSL-01 |
| FR-PSL-011 | Template management | The system shall manage payslip templates with versions, preview with sample data and approval. | PAYMGR | Should / P | — | AT-PSL-105 |

## 6.18 Module PPM: Payroll Payment Management

| Element | Description |
| --- | --- |
| Module ID and name | PPM — Payroll Payment Management |
| Business purpose | Prepare and track salary payments separately from payroll finalization: payment batches, bank transfer files, cash payments, payment references, failures, partial payments and reconciliation. |
| Actors and user roles | PAYOFF (prepare, record); FINOFF (release payments, reconcile); PAYMGR (approve batches); System |
| Priority | Must Have |
| Business objectives | BO-09, BO-10 |
| Preconditions | Payroll run Finalized; employee payment methods recorded. |
| Main workflow | (1) Payroll Officer creates a payment batch from a finalized run grouped by method, bank and currency. (2) Batch approved by Payroll Manager or Finance. (3) Bank file exported (format per bank, V-13) or cash list printed. (4) Finance submits payments outside HRMS (bank portal) unless integrated. (5) Payment results recorded (import of bank status or manual) with references and dates. (6) Failed payments corrected and reissued. (7) Batch reconciled to run net pay. |
| Alternative and exception workflows | A1 Partial payment if permitted (e.g., part cash, part transfer); A2 Payment hold for an employee pending investigation; A3 Direct bank API integration (Phase 6); Bank rejects a payment: status Failed with reason; employee bank details reviewed; File already exported: re-export marked as duplicate with warning |
| Validation rules | Batch total equals the sum of employee net pay included; Each employee net pay included at most once across active batches; Bank account approved and active |
| Business rules | BR-PPM-001, BR-PPM-002, BR-PPM-003, BR-PPM-004, BR-SEC-003 |
| Expected results | Payment status of every employee and run is known and reconciled to finalized net pay. |
| Use cases | UC-16 |
| Database entities | payroll_payment_batches, payroll_payments, payroll_payment_events, bank_file_formats |
| API groups | /api/v1/payroll/payment-batches, /api/v1/payroll/payments, /api/v1/payroll/payments/import |
| Screens | SCR-18 |
| Acceptance criteria | Section 19.2.18: AT-PPM-01, AT-PPM-02, AT-PPM-03 |

Payment statuses (per employee payment): Pending, Exported, Sent, Paid, Failed, Cancelled, Reissued. Run payment summary: Payment Pending, Partially Paid, Paid. Finalization does not mean payment. Bank integration requires, per bank: file format specification or API, authentication method, sandbox, status/return files, cut-off times and reconciliation data; these are dependencies (DP-03, V-13).

Functional requirements — PPM

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-PPM-001 | Payment batch preparation | The system shall create payment batches from finalized runs grouped by payment method, bank and currency, with totals and count. | PAYOFF | Must / C | BR-PPM-002 | AT-PPM-101 |
| FR-PPM-002 | Batch approval | The system shall require approval of payment batches by an authorised user other than the preparer. | PAYMGR | Must / P | BR-SEC-002 | AT-PPM-102 |
| FR-PPM-003 | Bank transfer export | The system shall export bank files in configured formats (CSV or bank-specific layouts) after formats are confirmed with each bank, recording the export, file hash and user. | PAYOFF | Should / C | BR-SEC-003 | AT-PPM-103 |
| FR-PPM-004 | Cash payment recording | The system shall record cash payments, if allowed by policy, with payer, date, and employee acknowledgement. | PAYOFF | Should / C | — | AT-PPM-104 |
| FR-PPM-005 | Payment reference and date | The system shall record payment references, value dates and amounts per employee payment. | FINOFF | Must / C | — | AT-PPM-105 |
| FR-PPM-006 | Payment status tracking | The system shall track payment status per employee payment and derive the run payment status (Payment Pending, Partially Paid, Paid) separately from the approval status. | System | Must / C | BR-PPM-001 | AT-PPM-01 |
| FR-PPM-007 | Failed payment tracking | The system shall record failures with reason, notify payroll and the employee, and allow reissue to corrected details after approval. | PAYOFF | Must / C | BR-PPM-003 | AT-PPM-02 |
| FR-PPM-008 | Partial payment tracking | The system shall record partial payments where permitted and show the outstanding balance per employee. | PAYOFF | Should / C | — | AT-PPM-106 |
| FR-PPM-009 | Payment status import | The system shall import bank status files or CSV results, matching by batch and employee reference, with preview and error report. | PAYOFF | Should / C | BR-IMP-001 | AT-PPM-02 |
| FR-PPM-010 | Reconciliation | The system shall reconcile paid, failed and outstanding amounts to the run net pay and report differences. | FINOFF | Must / C | BR-PPM-004, BR-PAY-010 | AT-PPM-02 |
| FR-PPM-011 | Payment confirmation to employees | The system shall show payment status and date on self-service and optionally notify employees when paid. | System | Should / C | — | AT-PPM-107 |
| FR-PPM-012 | Payment history | The system shall keep payment history with all events per employee payment. | System | Must / C | BR-AUD-001 | AT-PPM-108 |
| FR-PPM-013 | Duplicate payment prevention | The system shall prevent including an employee net pay in more than one active batch and warn on re-export of a file. | System | Must / P | BR-PPM-002 | AT-PPM-03 |

## 6.19 Module LON: Employee Advances and Loans

| Element | Description |
| --- | --- |
| Module ID and name | LON — Employee Advances and Loans |
| Business purpose | Manage salary advances and employee loans with approval, repayment schedules, authorised payroll deductions and complete transaction history. |
| Actors and user roles | EMPL (request); LINEMGR, HRMGR, FINOFF (approve); PAYOFF (deductions); System |
| Priority | Could Have |
| Business objectives | BO-11 |
| Preconditions | Advance and loan policies configured (limits, maximum instalments, deduction caps) and confirmed (V-07). |
| Main workflow | (1) Employee requests an advance or loan with amount, purpose and proposed repayment. (2) System checks policy limits and existing balances. (3) Request approved by configured approvers; employee deduction authorisation recorded. (4) Disbursement recorded (via payroll or finance). (5) Repayment schedule generated; instalments become payroll inputs. (6) Instalments deducted in payroll and recorded as repayments; balance updated. (7) Loan closed when balance is zero. |
| Alternative and exception workflows | A1 Early repayment (lump sum); A2 Instalment deferral when net pay is insufficient; A3 Outstanding balance at separation reviewed in final pay; Insufficient net pay: instalment deferred and schedule extended after approval; Write-off requires Owner approval |
| Validation rules | Amount within policy limit; Instalment ≤ configured cap; Deduction authorisation present |
| Business rules | BR-LON-001, BR-LON-002, BR-PAY-012 |
| Expected results | Every deduction for an advance or loan is authorised and traceable; balances reconcile to transactions. |
| Use cases | UC-19 |
| Database entities | employee_loans, employee_loan_schedules, employee_loan_repayments, loan_authorisations |
| API groups | /api/v1/employee-loans, /api/v1/employee-loans/{id}/approve, /repayments, /close |
| Screens | SCR-27 |
| Acceptance criteria | Section 19.2.19: AT-LON-01, AT-LON-02 |

Functional requirements — LON

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-LON-001 | Advance and loan requests | The system shall allow requests for salary advances and loans with amount, currency, purpose and proposed instalments. | EMPL | Could / C | — | AT-LON-101 |
| FR-LON-002 | Approval | The system shall route requests to approvers by amount and type and record decisions. | HRMGR | Could / C | BR-SEC-002 | AT-LON-102 |
| FR-LON-003 | Deduction authorisation | The system shall record the employee’s written authorisation for deductions (signed document or electronic acknowledgement) before any payroll deduction. | EMPL | Could / C | BR-LON-001 | AT-LON-01 |
| FR-LON-004 | Repayment schedule | The system shall generate repayment schedules (equal instalments, start period, number of instalments) without interest unless configured and confirmed. | System | Could / C | — | AT-LON-103 |
| FR-LON-005 | Payroll deduction of instalments | The system shall provide due instalments as payroll inputs and record repayments only from finalized payroll. | System | Could / C | BR-LON-001 | AT-LON-01, AT-LON-02 |
| FR-LON-006 | Outstanding balance | The system shall maintain the outstanding balance as disbursed amount minus repayments and adjustments. | System | Could / C | BR-LON-002 | AT-LON-02 |
| FR-LON-007 | Early repayment | The system shall record early repayments and recalculate the remaining schedule. | PAYOFF | Could / C | BR-LON-002 | AT-LON-104 |
| FR-LON-008 | Loan closure and write-off | The system shall close loans at zero balance and allow write-offs only with Owner approval. | OWNER | Could / C | BR-SEC-002 | AT-LON-105 |
| FR-LON-009 | Adjustment history | The system shall keep a full transaction history (disbursement, repayment, deferral, adjustment, write-off). | System | Could / C | BR-AUD-001 | AT-LON-02 |
| FR-LON-010 | Separation review | The system shall present outstanding balances in final-pay review; any recovery from final pay requires authorisation and confirmation of legal permissibility (V-07). | PAYOFF | Could / C | BR-PAY-014 | AT-LON-106 |

## 6.20 Module BEN: Benefits Management

| Element | Description |
| --- | --- |
| Module ID and name | BEN — Benefits Management |
| Business purpose | Administer company benefits (health, insurance, transport, meal and others) with eligibility, enrolment, costs and changes, distinct from payroll cash earnings. |
| Actors and user roles | HROFF (administer); EMPL (enrol where self-service); PAYMGR (payroll interface) |
| Priority | Could Have |
| Business objectives | BO-12 |
| Preconditions | Benefit types and plans configured. |
| Main workflow | (1) Define benefit types and plans with eligibility, employer cost and employee contribution. (2) Enrol eligible employees with effective dates. (3) Employee contributions passed to payroll as authorised deductions. (4) Changes and terminations recorded with effective dates. (5) Benefit reports produced. |
| Alternative and exception workflows | A1 Auto-enrolment on eligibility; A2 Benefit ended on separation; Benefit with taxable value: treatment requires verification (V-02) |
| Validation rules | Eligibility rules met; Effective dates consistent with employment |
| Business rules | BR-BEN-001, BR-PAY-012 |
| Expected results | Benefit costs and enrolments are known; payroll receives only authorised employee contributions and configured taxable values. |
| Use cases | UC-04 |
| Database entities | benefit_types, benefit_plans, employee_benefits |
| API groups | /api/v1/benefits, /api/v1/employees/{id}/benefits |
| Screens | SCR-04 |
| Acceptance criteria | Section 19.2.20: AT-BEN-01 |

Functional requirements — BEN

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-BEN-001 | Benefit types and plans | The system shall maintain benefit types (health, insurance, transportation, meal, other) and plans with provider, employer cost and employee contribution. | HROFF | Could / C | — | AT-BEN-101 |
| FR-BEN-002 | Eligibility | The system shall define eligibility by employment type, category, grade and service length. | HROFF | Could / C | — | AT-BEN-102 |
| FR-BEN-003 | Enrolment | The system shall enrol employees and dependants (where needed) with effective dates. | HROFF | Could / C | — | AT-BEN-103 |
| FR-BEN-004 | Employer cost and employee contribution | The system shall record employer costs for reporting and send employee contributions to payroll as authorised deductions. | System | Could / C | BR-BEN-001, BR-PAY-012 | AT-BEN-01 |
| FR-BEN-005 | Benefit changes and termination | The system shall record plan changes and end enrolments on separation or loss of eligibility. | HROFF | Could / C | — | AT-BEN-104 |
| FR-BEN-006 | Distinction from cash earnings | The system shall keep benefits separate from cash earnings and include a taxable value in payroll only through a configured, verified component. | System | Could / C | BR-BEN-001 | AT-BEN-01 |
| FR-BEN-007 | Benefit reports | The system shall report enrolments and costs by plan, department and period (RPT-44). | HRMGR | Could / C | — | AT-BEN-105 |

## 6.21 Module PRF: Performance Management

| Element | Description |
| --- | --- |
| Module ID and name | PRF — Performance Management |
| Business purpose | Run performance review cycles with objectives, KPIs, competencies, self and manager assessments, ratings, approval and development plans, with confidential access. |
| Actors and user roles | HRMGR (cycles, forms); LINEMGR, DEPTMGR (evaluate); EMPL (self-assessment); HRDIR (calibrate) |
| Priority | Could Have |
| Business objectives | BO-13 |
| Preconditions | Performance module enabled (D-12); rating scales and forms configured. |
| Main workflow | (1) HR opens a review cycle and selects participants. (2) Objectives and KPIs set and agreed. (3) Employee completes self-assessment. (4) Manager evaluates and rates. (5) Review approved (second level or HR). (6) Employee acknowledges; development plan recorded. |
| Alternative and exception workflows | A1 Mid-cycle check-in; A2 Manager change during cycle: transfer of review; Employee disagreement recorded as a comment; review remains with its status |
| Validation rules | Ratings within the configured scale; Mandatory sections completed before submission |
| Business rules | BR-SEC-001, BR-DOC-001 |
| Expected results | Reviews are completed on time, confidential and kept in employee history. |
| Use cases | UC-21 |
| Database entities | performance_cycles, performance_forms, performance_reviews, performance_goals, performance_ratings, development_plans |
| API groups | /api/v1/performance/cycles, /api/v1/performance/reviews, /api/v1/performance/goals |
| Screens | SCR-28 |
| Acceptance criteria | Section 19.2.21: AT-PRF-01, AT-PRF-02 |

Functional requirements — PRF

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-PRF-001 | Review cycles | The system shall create review cycles with dates, participants, form and stages. | HRMGR | Could / C | — | AT-PRF-101 |
| FR-PRF-002 | Objectives and KPIs | The system shall record objectives and KPIs with weights, targets and progress. | LINEMGR | Could / C | — | AT-PRF-102 |
| FR-PRF-003 | Competency assessments | The system shall include competency sections with configurable rating scales. | HRMGR | Could / C | — | AT-PRF-103 |
| FR-PRF-004 | Self-assessment | The system shall allow employees to complete self-assessments within deadlines. | EMPL | Could / C | — | AT-PRF-104 |
| FR-PRF-005 | Manager evaluation and ratings | The system shall allow managers to rate, comment and submit evaluations. | LINEMGR | Could / C | — | AT-PRF-02 |
| FR-PRF-006 | Approval | The system shall route evaluations for approval and record the employee’s acknowledgement. | HRDIR | Could / C | BR-SEC-002 | AT-PRF-105 |
| FR-PRF-007 | Development plans | The system shall record development actions linked to training (FR-TRN). | LINEMGR | Could / C | — | AT-PRF-106 |
| FR-PRF-008 | Confidential access | The system shall restrict reviews to the employee, evaluators in the chain and authorised HR users. | System | Could / C | BR-SEC-001 | AT-PRF-01 |
| FR-PRF-009 | Performance history | The system shall keep completed reviews in the employee history. | System | Could / C | — | AT-PRF-107 |
| FR-PRF-010 | Configurable forms and scales | The system shall allow HR to configure forms, sections and rating scales with versions. | HRMGR | Could / C | — | AT-PRF-02 |

## 6.22 Module TRN: Training and Development

| Element | Description |
| --- | --- |
| Module ID and name | TRN — Training and Development |
| Business purpose | Manage courses, providers, enrolments, attendance, completion, certifications with expiry, costs and development plans. |
| Actors and user roles | HROFF (administer); LINEMGR (nominate, approve); EMPL (enrol, view) |
| Priority | Could Have |
| Business objectives | BO-13 |
| Preconditions | Training module enabled. |
| Main workflow | (1) Create courses and sessions with providers. (2) Nominate or enrol employees; approval if required. (3) Record attendance and completion. (4) Record certifications with expiry dates. (5) Record costs and report participation. |
| Alternative and exception workflows | A1 External training request by employee; A2 Mandatory training assigned at onboarding; Certification expired: notification to employee and manager |
| Validation rules | Session capacity; Completion only for enrolled employees |
| Business rules | BR-DOC-001 |
| Expected results | Training history and certification status are current and reportable. |
| Use cases | UC-22 |
| Database entities | training_courses, training_providers, training_sessions, employee_training_records, certifications |
| API groups | /api/v1/training/courses, /api/v1/training/sessions, /api/v1/training/enrolments, /api/v1/certifications |
| Screens | SCR-29 |
| Acceptance criteria | Section 19.2.22: AT-TRN-01 |

Functional requirements — TRN

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-TRN-001 | Courses and providers | The system shall maintain training courses and providers. | HROFF | Could / C | — | AT-TRN-101 |
| FR-TRN-002 | Sessions and enrolment | The system shall schedule sessions and enrol employees with approval where configured. | HROFF | Could / C | — | AT-TRN-102 |
| FR-TRN-003 | Training attendance and completion | The system shall record attendance and completion status with results. | HROFF | Could / C | — | AT-TRN-103 |
| FR-TRN-004 | Certifications and expiry | The system shall record certifications with issue and expiry dates and documents. | HROFF | Could / C | — | AT-TRN-01 |
| FR-TRN-005 | Training costs | The system shall record costs per session and employee. | HROFF | Could / C | — | AT-TRN-104 |
| FR-TRN-006 | Training history | The system shall show training history per employee. | EMPL | Could / C | — | AT-TRN-105 |
| FR-TRN-007 | Skills development plans | The system shall link development plans to courses and skills. | LINEMGR | Could / C | — | AT-TRN-106 |
| FR-TRN-008 | Training reports | The system shall report participation, completion and costs (RPT-41). | HRMGR | Could / C | — | AT-TRN-107 |

## 6.23 Module ESS: Employee Self-Service Portal

| Element | Description |
| --- | --- |
| Module ID and name | ESS — Employee Self-Service Portal |
| Business purpose | Let employees view their own information and submit requests securely, reducing HR administrative work, without allowing direct changes to controlled records. |
| Actors and user roles | EMPL; approvers receive requests |
| Priority | Must Have |
| Business objectives | BO-14, BO-17 |
| Preconditions | Employee has an active account linked to the employee record. |
| Main workflow | (1) Employee signs in to the self-service dashboard. (2) Views profile, leave balances, attendance, schedule and payslips. (3) Submits requests (leave, attendance correction, overtime, profile change, document request). (4) Tracks request status and receives notifications. |
| Alternative and exception workflows | A1 Mobile-responsive use on a phone; A2 Language switch EN/KM; Request on locked payroll period: routed as adjustment request to HR |
| Validation rules | Only own records; Editable fields limited to permitted contact fields; others via change request |
| Business rules | BR-SEC-001, BR-SEC-004, BR-PSL-001 |
| Expected results | Employees find their information without asking HR; controlled records change only through approval. |
| Use cases | UC-08, UC-10, UC-15 |
| Database entities | employee_requests, notifications, (read) employees, leave_balances, attendance_records, payslips |
| API groups | /api/v1/me, /api/v1/me/requests, /api/v1/me/payslips, /api/v1/me/attendance, /api/v1/me/leave-balances |
| Screens | SCR-19 |
| Acceptance criteria | Section 19.2.23: AT-ESS-01, AT-ESS-02 |

Functional requirements — ESS

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-ESS-001 | Personal profile view | The system shall show the employee their own profile including Confidential fields about themselves, and their own salary and bank details if the company enables it. | EMPL | Must / C | BR-SEC-001 | AT-ESS-101 |
| FR-ESS-002 | Leave requests and balances | The system shall let employees view balances and submit, track and cancel leave requests. | EMPL | Must / C | — | AT-ESS-102 |
| FR-ESS-003 | Attendance view and correction requests | The system shall show own attendance records and allow correction requests. | EMPL | Must / C | BR-ATT-001 | AT-ESS-103 |
| FR-ESS-004 | Work schedule view | The system shall show own published schedule and shift swap requests. | EMPL | Must / C | — | AT-ESS-104 |
| FR-ESS-005 | Payslip access | The system shall list and download own payslips. | EMPL | Must / C | BR-PSL-001 | AT-ESS-105 |
| FR-ESS-006 | Authorised document download | The system shall allow download of documents shared with the employee (contract, letters, certificates). | EMPL | Should / C | BR-DOC-001 | AT-ESS-106 |
| FR-ESS-007 | Permitted contact updates | The system shall let employees directly update permitted fields (personal phone, personal email, emergency contacts) with audit and notification to HR. | EMPL | Should / C | BR-AUD-001 | AT-ESS-107 |
| FR-ESS-008 | Change requests for controlled data | The system shall route requests to change controlled data (name, address, bank details) for HR approval with evidence. | EMPL | Must / C | BR-SEC-003 | AT-ESS-02 |
| FR-ESS-009 | General requests and status tracking | The system shall allow submission of configured request types (employment letter, document copy) and show status history. | EMPL | Should / C | — | AT-ESS-108 |
| FR-ESS-010 | Notifications | The system shall show in-app notifications relevant to the employee. | EMPL | Must / C | — | AT-ESS-109 |
| FR-ESS-011 | No direct modification of controlled records | The system shall prevent employees from modifying approved attendance, salary structures, payroll results and other controlled records through any endpoint. | System | Must / C | BR-SEC-001 | AT-ESS-01 |
| FR-ESS-012 | Manager self-service | The system shall provide managers with team views (attendance, leave calendar, pending approvals) within their scope. | LINEMGR | Must / P | BR-SEC-004 | AT-ESS-110 |

## 6.24 Module DOC: HR Documents and File Management

| Element | Description |
| --- | --- |
| Module ID and name | DOC — HR Documents and File Management |
| Business purpose | Store HR documents securely with classification, employee association, expiry, versions, download controls and audit trail. |
| Actors and user roles | HROFF (upload, manage); EMPL (view shared, upload requested); HRMGR (confidential); System |
| Priority | Must Have |
| Business objectives | BO-16 |
| Preconditions | Document types and classifications configured; object storage available. |
| Main workflow | (1) User uploads a document selecting type; system validates file type and size and scans for malware. (2) Document stored encrypted in object storage with metadata and classification. (3) Access granted by classification, type and role; shared documents visible to the employee. (4) Downloads through signed URLs, logged. (5) Expiry reminders and retention processing. |
| Alternative and exception workflows | A1 New version uploaded (previous kept); A2 Document generated by the system (contract, letter, payslip); Infected file: rejected and security alert; Delete request: soft-delete with reason; hard deletion only by retention job |
| Validation rules | Allowed types: PDF, JPG, PNG, DOCX, XLSX (configurable); Maximum size 10 MB per file (configurable); Malware scan result clean |
| Business rules | BR-DOC-001, BR-DOC-002, BR-AUD-001 |
| Expected results | Documents are available to the right people only, with full history. |
| Use cases | UC-04, UC-07 |
| Database entities | employee_documents, document_versions, document_types, document_access_logs |
| API groups | /api/v1/employees/{id}/documents, /api/v1/documents/{id}, /api/v1/documents/{id}/download |
| Screens | SCR-04 |
| Acceptance criteria | Section 19.2.24: AT-DOC-01, AT-DOC-02 |

Default classification by document type: contracts, payroll documents, identification documents, medical certificates and disciplinary records — Restricted; qualifications, certifications, performance documents, leave documents (non-medical), termination documents — Confidential; policies and general letters — Internal. Disciplinary records are kept only where lawfully maintained (V-10).

Functional requirements — DOC

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-DOC-001 | Document types | The system shall maintain document types (contracts, identification, qualifications, certifications, performance, disciplinary, leave supporting, payroll, termination, other) with default classification, expiry requirement and retention period. | HRMGR | Must / C | BR-DOC-001 | AT-DOC-101 |
| FR-DOC-002 | Upload and association | The system shall upload documents linked to an employee and optionally to a contract, leave request, training record or separation. | HROFF | Must / C | — | AT-DOC-102 |
| FR-DOC-003 | Metadata | The system shall store type, title, upload date, uploader, issue and expiry dates, classification and version. | System | Must / C | — | AT-DOC-103 |
| FR-DOC-004 | Classification-based access | The system shall grant access by classification and type permissions, with Restricted documents requiring explicit permission. | System | Must / C | BR-DOC-001 | AT-DOC-01 |
| FR-DOC-005 | Version history | The system shall keep previous versions when a document is replaced. | System | Must / C | — | AT-DOC-104 |
| FR-DOC-006 | Download controls | The system shall serve downloads through short-lived signed URLs after permission checks and optionally watermark Restricted PDFs with user and time. | System | Must / C | BR-DOC-001 | AT-DOC-105 |
| FR-DOC-007 | Audit trail | The system shall log uploads, views, downloads, replacements and deletions. | System | Must / C | BR-AUD-001 | AT-DOC-01 |
| FR-DOC-008 | File type and size restrictions | The system shall accept only configured file types verified by content (magic bytes), reject executables and macros-enabled formats, limit size (default 10 MB) and scan uploads for malware. | System | Must / C | BR-DOC-002 | AT-DOC-02 |
| FR-DOC-009 | Secure storage | The system shall store files in private, encrypted object storage, never in a publicly accessible location. | System | Must / C | BR-DOC-002 | AT-DOC-106 |
| FR-DOC-010 | Expiry reminders | The system shall notify HR and the employee before document expiry (e.g., work permits, certifications). | System | Should / C | — | AT-DOC-107 |
| FR-DOC-011 | Retention and disposal | The system shall apply retention periods per type after employment ends and dispose or anonymise documents with an audit record, unless on legal hold. | System | Should / P | — | AT-DOC-108 |
| FR-DOC-012 | Missing document tracking | The system shall list employees missing mandatory document types. | HROFF | Should / C | — | AT-DOC-109 |

## 6.25 Module NTF: Notifications and Reminders

| Element | Description |
| --- | --- |
| Module ID and name | NTF — Notifications and Reminders |
| Business purpose | Notify users of pending actions and upcoming events through in-app and optional email notifications under configurable rules. |
| Actors and user roles | System; SYSADMIN or HRMGR (configure rules); all users (receive, set preferences) |
| Priority | Should Have |
| Business objectives | BO-14 |
| Preconditions | Notification templates configured; email service configured for email delivery. |
| Main workflow | (1) Event or scheduled rule triggers a notification. (2) Recipients resolved by role, scope and relationship. (3) Message rendered from template in the recipient’s language. (4) Delivered in-app and by email when enabled. (5) Read status tracked. |
| Alternative and exception workflows | A1 Digest mode for managers; A2 Escalation to next approver after a delay; Email failure: retried, then logged; in-app copy remains |
| Validation rules | Recipient authorised to see the content; No sensitive values (salary amounts, medical details) in email bodies |
| Business rules | BR-SEC-001 |
| Expected results | Users are informed in time; notifications never disclose information to unauthorised recipients. |
| Use cases | — |
| Database entities | notifications, notification_rules, notification_templates, notification_deliveries |
| API groups | /api/v1/notifications, /api/v1/notification-rules |
| Screens | SCR-31 |
| Acceptance criteria | Section 19.2.25: AT-NTF-01, AT-NTF-02 |

Functional requirements — NTF

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-NTF-001 | Probation and contract reminders | The system shall send probation review and contract expiration reminders at configured offsets. | System | Must / C | — | AT-NTF-101 |
| FR-NTF-002 | Missing attendance alerts | The system shall alert employees and managers about missing punches and absences. | System | Must / C | — | AT-NTF-102 |
| FR-NTF-003 | Pending leave approvals | The system shall notify approvers of pending leave and escalate after the configured delay. | System | Must / C | — | AT-NTF-02 |
| FR-NTF-004 | Leave balance alerts | The system shall alert employees of expiring carried-forward leave. | System | Should / C | — | AT-NTF-103 |
| FR-NTF-005 | Payroll processing reminders | The system shall remind payroll and managers of cut-off and approval deadlines. | System | Must / C | — | AT-NTF-104 |
| FR-NTF-006 | Payroll approval notifications | The system shall notify approvers when a run is submitted and preparers when approved or rejected. | System | Must / C | — | AT-NTF-105 |
| FR-NTF-007 | Payslip availability | The system shall notify employees when payslips are published. | System | Must / C | — | AT-NTF-01 |
| FR-NTF-008 | Certification expiry reminders | The system shall send certification and document expiry reminders. | System | Should / C | — | AT-NTF-106 |
| FR-NTF-009 | Onboarding and offboarding tasks | The system shall notify task owners of assigned and overdue tasks. | System | Should / C | — | AT-NTF-107 |
| FR-NTF-010 | In-app and email channels | The system shall deliver in-app notifications and optional email, respecting user preferences for non-mandatory notifications. | System | Must / C | — | AT-NTF-108 |
| FR-NTF-011 | Configurable rules | The system shall allow authorised administrators to configure rules (event, offset, recipients, channels, template) and templates in EN/KM. | HRMGR | Should / C | — | AT-NTF-109 |
| FR-NTF-012 | Sensitive content protection | The system shall exclude salary amounts and Restricted details from email content and link to the application instead. | System | Must / P | BR-SEC-001 | AT-NTF-01 |

## 6.26 Module DSH: HR Dashboard

| Element | Description |
| --- | --- |
| Module ID and name | DSH — HR Dashboard |
| Business purpose | Give each role a dashboard of the information they need and are authorised to see. |
| Actors and user roles | HRDIR, HROFF, PAYMGR, DEPTMGR, EMPL, OWNER |
| Priority | Should Have |
| Business objectives | BO-14 |
| Preconditions | Data available; role-scoped queries. |
| Main workflow | (1) User opens the dashboard. (2) System selects the dashboard by role and scope. (3) Widgets load from aggregated queries with permission filters. (4) User drills down into authorised lists. |
| Alternative and exception workflows | A1 Date or branch filter; A2 Export of widget data where permitted; Widget query timeout: shows “data temporarily unavailable” without failing the page |
| Validation rules | Widgets requiring salary permission hidden otherwise |
| Business rules | BR-SEC-001, BR-SEC-004, BR-RPT-001 |
| Expected results | Dashboards show correct, scoped figures consistent with reports. |
| Use cases | — |
| Database entities | (read) employees, attendance_records, leave_requests, payroll_runs, job_applications |
| API groups | /api/v1/dashboards/{role} |
| Screens | SCR-02, SCR-19 |
| Acceptance criteria | Section 19.2.26: AT-DSH-01 |

Functional requirements — DSH

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-DSH-001 | HR Director dashboard | The system shall show total employees, headcount by department and branch, turnover, recruitment pipeline, contract expirations, leave trends and workforce distribution. | HRDIR | Should / C | — | AT-DSH-101 |
| FR-DSH-002 | HR Officer dashboard | The system shall show new employees, onboarding tasks, pending leave requests, missing documents, probation reviews and contract renewals. | HROFF | Should / C | — | AT-DSH-102 |
| FR-DSH-003 | Payroll Manager dashboard | The system shall show upcoming payroll, payroll status, total gross, deductions and net, exceptions, pending approvals and failed payments. | PAYMGR | Should / C | BR-SEC-001 | AT-DSH-01 |
| FR-DSH-004 | Department Manager dashboard | The system shall show team attendance, pending leave requests, team schedules, overtime awaiting approval and upcoming absences. | DEPTMGR | Should / C | BR-SEC-004 | AT-DSH-103 |
| FR-DSH-005 | Employee dashboard | The system shall show personal profile summary, leave balance, attendance summary, schedule, latest payslip and pending requests. | EMPL | Must / C | BR-SEC-001 | AT-DSH-104 |
| FR-DSH-006 | Authorisation of widgets | The system shall evaluate permissions for each widget and drill-down in the backend. | System | Must / C | BR-SEC-001 | AT-DSH-01 |
| FR-DSH-007 | Consistency with reports | The system shall use the same metric definitions as reports (Section 16.1). | System | Should / P | BR-RPT-001 | AT-DSH-105 |

## 6.27 Module RPT: Reports

| Element | Description |
| --- | --- |
| Module ID and name | RPT — Reports |
| Business purpose | Provide defined HR, attendance, leave, payroll and other reports with filters, calculations, grouping, permissions, exports and reconciliation checks. |
| Actors and user roles | HR, payroll, finance, managers, auditors within permissions |
| Priority | Must Have |
| Business objectives | BO-14, BO-18 |
| Preconditions | Report definitions and permissions configured. |
| Main workflow | (1) User selects a report and filters. (2) Backend validates permissions and scope. (3) Report generated on screen or as background job for large outputs. (4) Export to PDF, Excel or CSV where permitted. (5) Export logged. |
| Alternative and exception workflows | A1 Scheduled reports delivered in-app; A2 Saved filters; Large export: queued and user notified when ready |
| Validation rules | Payroll reports require period and run status selection; Restricted columns only with permission |
| Business rules | BR-RPT-001, BR-RPT-002, BR-PAY-010, BR-SEC-001 |
| Expected results | Reports are accurate, reconcilable and identify their period, status and generation time. |
| Use cases | UC-20 |
| Database entities | report_definitions, report_jobs, export_logs |
| API groups | /api/v1/reports/{report_code}, /api/v1/reports/jobs |
| Screens | SCR-20 |
| Acceptance criteria | Section 19.2.27: AT-RPT-01, AT-RPT-02, AT-RPT-03 |

Report catalogue RPT-01 to RPT-48 with purpose, data source, filters, calculations, grouping, permissions, exports and reconciliation checks: Section 16.

Functional requirements — RPT

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-RPT-001 | Employee reports | The system shall provide employee directory, headcount (total, by department, by branch), status, new hires, resignations and terminations, turnover, contract expiration, probation review and employee history reports. | HRMGR | Must / C | — | AT-RPT-101 |
| FR-RPT-002 | Attendance reports | The system shall provide daily and monthly attendance, late arrivals, early departures, absences, overtime, missing attendance, corrections and attendance by department. | DEPTMGR | Must / C | — | AT-RPT-102 |
| FR-RPT-003 | Leave reports | The system shall provide leave balances, leave taken, by type, by department, pending requests and trends. | HRMGR | Must / C | — | AT-RPT-103 |
| FR-RPT-004 | Payroll reports | The system shall provide payroll register, summary, gross salary, allowances, deductions, net salary, by department, by branch, overtime payments, employer contributions, employee deductions, payment status and adjustment history. | PAYMGR | Must / C | BR-RPT-001 | AT-RPT-01 |
| FR-RPT-005 | Other reports | The system shall provide recruitment pipeline, training participation, performance review status, loan balances, benefits enrolment and HR document expiration reports. | HRMGR | Should / C | — | AT-RPT-104 |
| FR-RPT-006 | Report header information | The system shall show on each report the company, filters, payroll period and run status (for payroll), generation time and user. | System | Must / C | BR-RPT-001 | AT-RPT-02 |
| FR-RPT-007 | Exports | The system shall export reports to PDF, Excel (XLSX) and CSV where appropriate, with Khmer support in PDFs and UTF-8 with BOM in CSV. | All | Must / C | — | AT-RPT-105 |
| FR-RPT-008 | Report permissions and scope | The system shall enforce report permissions and data scope and exclude Restricted columns without permission. | System | Must / C | BR-SEC-001, BR-SEC-004 | AT-RPT-106 |
| FR-RPT-009 | Reconciliation checks | The system shall run defined reconciliation checks (e.g., payroll register total = run total) and display pass/fail on payroll reports. | System | Must / C | BR-PAY-010 | AT-RPT-01 |
| FR-RPT-010 | Export logging and controls | The system shall log exports with user, report, filters and row count, and require the export permission for bulk personal data. | System | Must / C | BR-RPT-002 | AT-RPT-03 |
| FR-RPT-011 | Background generation | The system shall generate large reports asynchronously and notify the user. | System | Should / P | — | AT-RPT-107 |

## 6.28 Module IMP: Import and Export

| Element | Description |
| --- | --- |
| Module ID and name | IMP — Import and Export |
| Business purpose | Import master and opening data and export data through validated, previewed, logged processes that never silently overwrite controlled records. |
| Actors and user roles | HROFF, PAYOFF, SYSADMIN (import); authorised users (export) |
| Priority | Must Have |
| Business objectives | BO-01, BO-18 |
| Preconditions | Import templates available; user holds import permission for the data type. |
| Main workflow | (1) User downloads the template for the data type. (2) Uploads a file (CSV or XLSX). (3) System validates structure and rows and detects duplicates. (4) Preview shows valid, warning and error rows. (5) User commits valid rows (all-or-nothing by default). (6) Import batch recorded with results and error report. |
| Alternative and exception workflows | A1 Partial commit of valid rows when allowed for the data type; A2 Rollback of an import batch before dependent use; Rows targeting finalized payroll or locked periods: rejected; Encoding problems: file rejected with guidance (UTF-8 required) |
| Validation rules | Required columns present; types and formats; Reference values exist (department codes, leave types); Duplicate keys within file and against database |
| Business rules | BR-IMP-001, BR-RPT-002, BR-AUD-001 |
| Expected results | Imported data is valid, traceable to its batch and reversible where safe. |
| Use cases | UC-04 |
| Database entities | import_batches, import_rows, import_errors |
| API groups | /api/v1/imports, /api/v1/imports/{batch_id}/preview, /commit, /rollback, /api/v1/exports |
| Screens | SCR-30 |
| Acceptance criteria | Section 19.2.28: AT-IMP-01, AT-IMP-02, AT-IMP-03 |

Import specifications (summary).

| Import | Formats | Key and required columns | Duplicate detection | Rollback |
| --- | --- | --- | --- | --- |
| Employees | CSV, XLSX | employee_id (or auto), legal_name_en, employment_type, hire_date, department_code, position_code, branch_code | employee_id; name + date of birth (warning) | Before any payroll use |
| Organisational structure | CSV, XLSX | type, code, name_en, parent_code | code within type | Before assignments reference it |
| Salary structures and assignments | CSV, XLSX | employee_id, component_code, amount, currency, effective_from | employee + component + effective_from | Before use in a calculated run; approval required to commit |
| Attendance | CSV, XLSX, device export | employee_id or device_user_id, timestamp, event_type, source_event_id | source + source_event_id, or employee + type + time window | Until period cut-off |
| Leave balances (opening) | CSV, XLSX | employee_id, leave_type_code, leave_year, balance, as_of_date | employee + type + year | Until first accrual run |
| Opening loan balances | CSV, XLSX | employee_id, loan_type, original_amount, outstanding, instalment, next_period | employee + external reference | Until first deduction |
| Payroll payment status | CSV, bank status file | batch_id, employee_id or payment reference, status, amount, value_date, bank_reference | payment reference + status | Reversal by correcting import with approval |

Exports: employee lists, payroll reports, payslip bundles (authorised payroll users only, encrypted ZIP), attendance exports — all logged.

Functional requirements — IMP

| ID | Requirement | Description and Expected Result | Primary Actor | Priority / Src | Business Rules | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| FR-IMP-001 | Employee import | The system shall import employees with validation, duplicate detection and preview. | HROFF | Must / C | BR-EMP-001, BR-IMP-001 | AT-IMP-02 |
| FR-IMP-002 | Organisational structure import | The system shall import branches, departments, positions, grades and cost centres. | HRMGR | Must / C | — | AT-IMP-101 |
| FR-IMP-003 | Salary structure import | The system shall import salary assignments as change requests requiring approval before they take effect. | PAYOFF | Should / C | BR-SEC-002 | AT-IMP-102 |
| FR-IMP-004 | Attendance import | The system shall import attendance events from files with duplicate detection. | HROFF | Must / C | BR-ATT-003 | AT-IMP-103 |
| FR-IMP-005 | Leave balance import | The system shall import opening leave balances as opening transactions. | HROFF | Must / C | BR-LEV-001 | AT-IMP-104 |
| FR-IMP-006 | Opening loan balance import | The system shall import opening employee loan balances and schedules. | PAYOFF | Could / C | BR-LON-002 | AT-IMP-105 |
| FR-IMP-007 | Payroll payment status import | The system shall import payment results to update payment statuses. | PAYOFF | Should / C | BR-PPM-001 | AT-IMP-106 |
| FR-IMP-008 | Templates and accepted formats | The system shall provide templates and accept UTF-8 CSV and XLSX up to a configured size (default 10 MB, 50,000 rows). | All | Must / C | — | AT-IMP-107 |
| FR-IMP-009 | Validation, preview and error reports | The system shall validate every row, show a preview with errors and warnings and provide a downloadable error report. | All | Must / C | — | AT-IMP-02 |
| FR-IMP-010 | Import history and permissions | The system shall record import batches (user, file hash, counts, status) and require type-specific import permissions. | System | Must / C | BR-AUD-001 | AT-IMP-108 |
| FR-IMP-011 | Rollback and correction | The system shall roll back an import batch when no dependent records use it; otherwise corrections are made by a new import or manual adjustment. | HROFF | Should / C | BR-IMP-001 | AT-IMP-03 |
| FR-IMP-012 | No overwrite of controlled records | The system shall reject import rows that would change approved or finalized payroll, locked attendance or closed periods. | System | Must / C | BR-IMP-001, BR-PAY-005 | AT-IMP-01 |
| FR-IMP-013 | Exports | The system shall export employees, payroll reports, payslips (bundled) and attendance with permission checks and logging. | All | Must / C | BR-RPT-002 | AT-IMP-109 |

# 7. Non-Functional Requirements

Each requirement has a unique identifier, a description, a measurable target, a verification method, a priority and the assumptions on which the target depends. All targets are proposed and have not been measured.

## 7.1 Performance

All targets are proposed and depend on infrastructure and data volume; none has been measured. Workload W1 (test assumption): one company, up to 5,000 active employees (design target 20,000), 20 branches, 150 departments; 5 years of history (≈ 9 million attendance events, 300,000 payroll result rows, 1.5 million payroll item lines); 200 concurrent users at peak (mostly self-service on payslip day and leave requests), 20 concurrent HR and payroll users; application tier 2 × (4 vCPU, 8 GB), worker tier 1 × (4 vCPU, 8 GB), database 8 vCPU / 32 GB SSD; measured server-side at p95 over a 30-minute steady run after warm-up unless stated.

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-PERF-001 | Employee search by name, ID, department or position (EN/KM). | p95 ≤ 500 ms for first 25 results | k6 load test with trigram indexes | Must | Workload W1 |
| NFR-PERF-002 | Employee profile load (scoped fields). | p95 ≤ 700 ms | Load test | Must | Workload W1 |
| NFR-PERF-003 | Attendance event ingestion via API or device connector. | p95 ≤ 300 ms per event; sustained 50 events/s | Load test simulating shift start bursts | Must | Shift-change peak: 2,000 events in 10 minutes |
| NFR-PERF-004 | Daily attendance processing job. | 5,000 employees processed ≤ 5 min | Batch performance test | Must | Workload W1 |
| NFR-PERF-005 | Leave request submission including balance and duration calculation. | p95 ≤ 800 ms | Load test | Must | Workload W1 |
| NFR-PERF-006 | Payroll calculation (background job) for a monthly run. | 5,000 employees ≤ 10 min; 1,000 employees ≤ 3 min | Benchmark with representative components (≈ 25 components per employee) | Must | Workload W1 |
| NFR-PERF-007 | Single-employee recalculation. | ≤ 5 s | Benchmark | Should | Workload W1 |
| NFR-PERF-008 | Payslip PDF generation (bilingual). | 5,000 payslips ≤ 15 min with 2 workers; single payslip download ≤ 2 s | Batch test; API timing | Must | WeasyPrint rendering; fonts embedded |
| NFR-PERF-009 | Standard on-screen reports for one month and one branch. | ≤ 10 s; larger reports as background jobs ≤ 5 min | Report performance tests | Should | Workload W1 |
| NFR-PERF-010 | Employee import of 5,000 rows (validate and commit). | ≤ 2 min | Import test | Should | One import at a time per company |
| NFR-PERF-011 | Concurrent users without breaching other targets. | ≥ 200 concurrent users; 50 requests/s mixed workload | Load test (payslip day profile) | Must | Workload W1 |
| NFR-PERF-012 | Page interactivity in the web client. | Largest Contentful Paint ≤ 2.5 s on a mid-range laptop over 10 Mbps | Lighthouse and Playwright timing | Should | Modern Chrome, Edge, Firefox or Safari |

## 7.2 Security

OWASP ASVS 4.x (Level 2) is used as a reference; no certification is claimed.

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-SEC-001 | Passwords hashed with Argon2id (memory-hard parameters reviewed yearly); no plaintext secrets in code or logs. | 0 plaintext credentials found | Code review; secret scanning in CI | Must | — |
| NFR-SEC-002 | HTTPS only with TLS 1.2+; HSTS; secure, HttpOnly, SameSite cookies. | TLS scan grade A | TLS scanner; header checks | Must | — |
| NFR-SEC-003 | Role-based access control with server-side permission and data-scope checks on every endpoint. | 100 % of endpoints covered by automated authorisation tests from the permission matrix | Automated authorisation test suite | Must | — |
| NFR-SEC-004 | Session security: short-lived access tokens, rotating refresh tokens, idle and absolute timeouts, revocation, CSRF protection for cookie-based calls. | Configured values verified | Functional security tests | Must | — |
| NFR-SEC-005 | Input validation with Pydantic schemas; unknown fields rejected; decimal strings for money. | 0 high findings in DAST | OWASP ZAP; fuzz tests | Must | — |
| NFR-SEC-006 | SQL injection prevention through ORM and bound parameters only; raw SQL reviewed. | 0 injection findings | SAST (Bandit, Semgrep); DAST | Must | — |
| NFR-SEC-007 | XSS protection: React escaping, Content Security Policy, sanitisation of rich text. | CSP without unsafe-inline for scripts; 0 XSS findings | DAST; header review | Must | — |
| NFR-SEC-008 | Rate limiting on authentication, password reset, exports and device APIs. | Login: 10/min per IP and 5/15 min per account; exports: 20/hour per user (configurable) | Automated tests | Must | — |
| NFR-SEC-009 | Secure document storage: private object storage, server-side encryption, signed URLs ≤ 5 minutes. | No public objects; URL expiry verified | Configuration audit; tests | Must | — |
| NFR-SEC-010 | Field-level encryption of bank account numbers and identification numbers with keys held outside the database. | Values unreadable in database dumps | Inspection of backup sample | Must | KMS or secret manager available |
| NFR-SEC-011 | Least privilege for database and infrastructure accounts; application role cannot alter audit or finalized payroll tables except through permitted operations. | Privilege review passed | Database role review | Must | — |
| NFR-SEC-012 | Dependency and container vulnerability management. | No known critical vulnerabilities in releases; high fixed within 30 days | Dependabot/Trivy in CI | Must | — |
| NFR-SEC-013 | Independent penetration test before production go-live. | All critical and high findings remediated or formally accepted | Third-party test report | Should | — |

## 7.3 Confidentiality and Privacy

Data classification is defined in Section 17.2. Cambodian data-protection obligations must be confirmed (V-10).

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-PRV-001 | Every employee data field and document type has a classification (Public, Internal, Confidential, Restricted). | 100 % of fields classified in the data dictionary | Data dictionary review | Must | — |
| NFR-PRV-002 | Restricted fields (salary, bank, identification numbers, medical and disciplinary data) visible only with explicit permission. | 0 unauthorised field exposures in tests | Automated field-level tests | Must | — |
| NFR-PRV-003 | Access logging for reads of Restricted data and documents. | 100 % of Restricted reads logged with user, record and time | Log inspection tests | Must | — |
| NFR-PRV-004 | Retention policies per data category with automated disposal or anonymisation and legal hold. | Retention job runs daily; disposals logged | Functional tests | Should | Retention periods confirmed (D-18, V-10) |
| NFR-PRV-005 | Export controls: permission, logging, field filtering, optional watermarking. | 100 % exports logged | Tests | Must | — |
| NFR-PRV-006 | Account deactivation on separation within 1 hour of the effective time. | ≤ 1 hour | Scheduled job test | Must | — |
| NFR-PRV-007 | Employee data correction workflow through self-service requests with response tracking. | Requests tracked with status and timestamps | Functional test | Should | — |
| NFR-PRV-008 | Backup protection: encrypted backups with restricted access. | AES-256 encryption; access limited to named roles | Backup configuration audit | Must | — |
| NFR-PRV-009 | Non-production environments use masked or synthetic data. | No real salary or bank data outside production | Environment audit | Must | — |
| NFR-PRV-010 | Logs exclude salary amounts, bank numbers, passwords and tokens. | 0 occurrences in log sampling | Automated log scanning | Must | — |

## 7.4 Payroll Accuracy and Integrity

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-ACC-001 | Decimal arithmetic for all monetary and rate calculations (Python Decimal; PostgreSQL NUMERIC). | 0 float usages for money (static check) | Linters and code review | Must | — |
| NFR-ACC-002 | Versioned formulas and rules referenced by every result line. | 100 % result lines with rule version references | Database checks | Must | — |
| NFR-ACC-003 | Effective-dated salary components resolved per day. | All proration test cases pass | Payroll test suite (Section 18) | Must | — |
| NFR-ACC-004 | Reproducible calculations: recalculating a finalized run in verification mode reproduces identical results. | 100 % identical in nightly verification sample | Automated reproduction job | Must | — |
| NFR-ACC-005 | Controlled finalization with SoD and approvals. | 0 finalizations without required approvals | Audit query | Must | — |
| NFR-ACC-006 | Prevention of duplicate payroll runs. | 0 duplicate regular runs under concurrent create requests | Concurrency test (50 parallel requests) | Must | — |
| NFR-ACC-007 | Preservation of finalized results at API and database level. | Update attempts rejected; content hash unchanged | Integrity tests; trigger tests | Must | — |
| NFR-ACC-008 | Controlled corrections only through adjustments, supplemental or reversal runs. | 0 direct modifications | Audit query | Must | — |
| NFR-ACC-009 | Reconciliation of payroll totals with employee results and payment records. | 0 unexplained differences | Reconciliation checks in each run | Must | — |
| NFR-ACC-010 | Payroll calculation regression suite of expert-validated cases. | ≥ 150 cases covering all components and edge cases, 100 % pass before release | CI payroll test suite | Must | Expected results validated by payroll specialist |

## 7.5 Reliability and Availability

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-REL-001 | Service availability during business hours (06:00–22:00 Cambodia time). | ≥ 99.5 % monthly, excluding planned maintenance announced 48 h ahead | Uptime monitoring | Must | Single-region cloud hosting |
| NFR-REL-002 | Payroll calculation job resilience: failed job leaves no partial results and can be retried. | 100 % of injected failures recover cleanly | Fault-injection test | Must | — |
| NFR-REL-003 | Background jobs are idempotent and resume after worker restart. | No duplicated side effects in restart tests | Chaos test | Must | — |
| NFR-REL-004 | Error handling: user-friendly messages with correlation ID; no stack traces exposed. | 100 % errors in standard format | API tests | Must | — |
| NFR-REL-005 | Monitoring and alerting of availability, error rate, job failures, queue depth, database health. | Alerts within 5 minutes of threshold breach | Alert drill | Must | — |
| NFR-REL-006 | Disaster recovery to a secondary location. | Documented and tested twice per year | DR exercise report | Should | — |
| NFR-REL-007 | Payroll processing recovery runbook (job failure, database restore during payroll week). | Runbook tested before first live payroll | Tabletop and technical test | Must | — |

## 7.6 Maintainability

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-MNT-001 | Modular monolith with module boundaries (packages, service interfaces, no cross-module table writes). | Architecture tests pass (import rules) | import-linter in CI | Must | — |
| NFR-MNT-002 | Automated tests: unit, API, payroll engine, end-to-end. | Line coverage ≥ 80 % backend; payroll engine ≥ 95 % branch coverage (coverage alone does not prove correctness) | CI reports | Must | — |
| NFR-MNT-003 | API documentation generated (OpenAPI 3.1) and published per environment. | 100 % endpoints documented with schemas and errors | CI check | Must | — |
| NFR-MNT-004 | Database migrations with Alembic; reversible where possible; reviewed. | All schema changes via migrations | CI migration test | Must | — |
| NFR-MNT-005 | Structured JSON logging with correlation IDs. | 100 % requests logged with correlation ID | Log review | Must | — |
| NFR-MNT-006 | Configuration management: environment variables and secret store; no secrets in repository. | 0 secrets detected | Secret scanning | Must | — |
| NFR-MNT-007 | Coding standards: Ruff/Black/mypy for Python; ESLint/Prettier/TypeScript strict for frontend. | CI lint passes | CI | Must | — |
| NFR-MNT-008 | Technical documentation: architecture decisions, runbooks, data dictionary, payroll engine guide. | Documents reviewed each release | Review checklist | Should | — |

## 7.7 Scalability

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-SCL-001 | More employees: horizontal scaling of API and workers; payroll calculation partitioned by employee chunks. | 20,000 employees calculated ≤ 30 min with 4 workers | Scale test | Should | Database 16 vCPU |
| NFR-SCL-002 | More branches and departments without code changes. | 200 branches, 2,000 departments supported | Data volume test | Should | — |
| NFR-SCL-003 | More payroll components through configuration. | ≥ 200 components per company | Configuration test | Should | — |
| NFR-SCL-004 | Additional companies with data isolation by company_id and optional row-level security. | Cross-company access tests pass | Isolation tests | Should | — |
| NFR-SCL-005 | Larger attendance datasets via monthly partitioning of attendance_events and archiving. | 50 million events with p95 query targets met | Volume test | Could | — |
| NFR-SCL-006 | More complex approval workflows through configurable approval chains. | Up to 5 levels with conditions | Functional test | Should | — |

## 7.8 Localization

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-LOC-001 | English and Khmer user interface with complete translation of labels and messages. | 100 % keys translated for release | Translation completeness check | Must | Khmer translations reviewed by native speaker |
| NFR-LOC-002 | USD and KHR amounts with correct symbols and precision (USD 2 decimals; KHR 0 decimals). | Formatting tests pass | Unit tests | Must | — |
| NFR-LOC-003 | Configurable date formats (default DD/MM/YYYY) and time zone Asia/Phnom_Penh. | Formatting tests pass | Unit tests | Must | — |
| NFR-LOC-004 | Localized number display and Khmer numerals optional in documents. | Setting applied in PDFs | Visual test | Could | — |
| NFR-LOC-005 | Khmer-compatible PDFs with embedded Unicode fonts and correct shaping. | Native-speaker visual review of samples passes; text extractable | Visual and text-layer test | Must | Khmer OS or Noto Sans Khmer fonts licensed for embedding |
| NFR-LOC-006 | Localized report labels and bilingual payslip and letter templates. | All templates available in both languages | Review | Must | — |
| NFR-LOC-007 | Khmer text search and sorting with Unicode normalisation. | Search finds Khmer names regardless of input normalisation | Tests | Should | — |

## 7.9 Backup and Recovery

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-BKP-001 | Automated database backups: continuous WAL archiving plus daily full backup. | RPO ≤ 15 minutes | Backup monitoring | Must | — |
| NFR-BKP-002 | Recovery Time Objective for full service restoration. | RTO ≤ 4 hours | Restore drill | Must | — |
| NFR-BKP-003 | Backup retention. | Daily 35 days; monthly 12 months; yearly 7 years (subject to D-18) | Configuration audit | Must | Retention aligned with legal record-keeping (V-10) |
| NFR-BKP-004 | Backup encryption and off-site copy. | AES-256; copy in separate account/region | Audit | Must | — |
| NFR-BKP-005 | Restore testing. | Quarterly restore test with verification of payroll totals and audit hash chain | Restore test report | Must | — |
| NFR-BKP-006 | Document storage backup with versioning. | Object versioning enabled; deletion protection 30 days | Configuration audit | Must | — |
| NFR-BKP-007 | Recovery procedures and responsible roles documented (SYSADMIN executes, PAYMGR verifies payroll data, HRDIR approves return to service). | Runbook approved | Review | Must | — |

## 7.10 Usability and Accessibility

| ID | Description | Measurable Target | Verification | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-USA-001 | Responsive self-service usable on mobile phones (360 px width). | Core ESS tasks completed on mobile in usability test | Usability test with 5 employees | Must | — |
| NFR-USA-002 | Accessibility guided by WCAG 2.1 AA for key screens. | No critical axe violations | axe-core in CI | Should | — |
| NFR-USA-003 | Clear validation messages next to fields in the user’s language. | 100 % validation errors mapped to fields | UI tests | Must | — |
| NFR-USA-004 | Task efficiency: leave request in ≤ 1 minute; payroll review navigation from exception to employee detail in ≤ 2 clicks. | Measured in usability test | Usability test | Should | — |

# 8. Business Rules

Business rules are policy and integrity constraints that the system enforces independently of the user interface. Each rule states its purpose, implementation implications (database constraint, service logic or both) and acceptance criteria. Parameters such as limits, methods and thresholds are configurable; rules that depend on Cambodian labour, tax, social security or data-protection law are enforced only through configuration whose values must be verified (Section 21.4).

## 8.0 Mandatory Rules from the Project Brief

All 25 mandatory rules are included. The table maps each to its identifier; the remaining rules were added by the analysis team (proposed).

| # | Mandatory rule (summary) | Rule ID |
| --- | --- | --- |
| 1 | Unique employee identifier | BR-EMP-001 |
| 2 | Salary information restricted | BR-SEC-001 |
| 3 | Effective components used | BR-PAY-001 |
| 4 | Versioned formulas and rules | BR-PAY-002 |
| 5 | Corrections preserve originals | BR-ATT-001 |
| 6 | Balances follow policy | BR-LEV-001 |
| 7 | Only eligible employees included | BR-PAY-003 |
| 8 | Gross, deductions and net distinct | BR-PAY-004 |
| 9 | Finalized payroll immutable | BR-PAY-005 |
| 10 | Controlled corrections | BR-PAY-006 |
| 11 | Approvals before finalization | BR-PAY-007 |
| 12 | No duplicate payroll runs | BR-PAY-008 |
| 13 | Payment status distinct | BR-PPM-001 |
| 14 | Termination does not delete history | BR-EMP-002 |
| 15 | Salary history preserved | BR-SAL-001 |
| 16 | Precision and rounding policy | BR-PAY-009 |
| 17 | Validated effective-dated statutory rules | BR-STA-001 |
| 18 | No self-approval of restricted requests | BR-SEC-002 |
| 19 | Leave approval separate from payroll | BR-LEV-002 |
| 20 | Document access by classification | BR-DOC-001 |
| 21 | Reports identify period and status | BR-RPT-001 |
| 22 | Totals reconcile | BR-PAY-010 |
| 23 | Bank details protected | BR-SEC-003 |
| 24 | Attendance linked to employee and schedule | BR-ATT-004 |
| 25 | Critical actions audited | BR-AUD-001 |

## 8.1 Security and Confidentiality

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-SEC-001 | Salary information restricted | Salary amounts, salary assignments, payroll results, payslips and grade salary ranges are accessible only to users holding salary or payroll permissions within their data scope, and to the employee for their own records. | Salary is among the most sensitive employee data; disclosure causes harm and conflict. | Separate permissions (salary.view, payroll.view); field-level filtering in API serializers; row-level scope filters; access logging for salary reads. | A user without salary.view receives 403 for salary endpoints and no salary fields in employee responses; each authorised view is logged. |
| BR-SEC-002 | No self-approval of restricted requests | A user cannot approve, finalize or authorise a request or record they initiated, prepared or that concerns themselves (leave, overtime, attendance correction, salary change, payroll run, payment batch, statutory rule, role grant) where separation of duties is required. | Separation of duties prevents error and fraud. | Approval service compares approver with requester, preparer and subject employee; reduced-SoD mode (D-17) only for configured small organisations and flagged in RPT-48. | An attempt to approve one’s own request returns 403 SOD_VIOLATION and is logged. |
| BR-SEC-003 | Bank details protected | Employee bank account details are Restricted: encrypted at rest at field level, visible in full only to authorised payroll and HR users, masked elsewhere (last 4 digits), and changed only through an approved change with notification to the employee. | Prevents payment diversion fraud and data exposure. | Application-level encryption (envelope keys in a KMS/secret store); masking in responses; change-request workflow; notification on change. | Bank account numbers are stored encrypted; an HR Officer without permission sees only the last 4 digits; the employee is notified of every change. |
| BR-SEC-004 | Data scope enforcement | Managers access only employees in their assigned departments or reporting lines; branch-scoped users only their branches; employees only their own records unless additional permissions are granted. | Need-to-know access. | Scope resolution from assignments and user scopes; enforced in queries (not only UI); tests for every endpoint. | A Department Manager requesting an employee outside their department receives 404. |
| BR-SEC-005 | Controlled permission grants | Custom roles and role assignments cannot exceed the granter’s own permissions; grants of restricted permissions require approval by HR Director or Owner and are reviewed periodically. | Prevents privilege escalation. | Permission comparison on grant; approval workflow; quarterly access review (FR-AUTH-014). | An administrator cannot grant payroll.finalize without approval; the grant appears as Pending until approved. |

## 8.2 Employee Records, Organisation, Contracts and Lifecycle

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-EMP-001 | Unique employee identifier | Each employee has a unique employee identifier within the configured scope (company by default); identifiers are never reused. | Unambiguous identification across HR and payroll records. | UNIQUE (company_id, employee_code); sequence-based generation under lock; retired IDs retained. | Creating or importing a second employee with an existing ID in the same scope is rejected. |
| BR-EMP-002 | Termination does not delete history | Ending employment never deletes employee, attendance, leave, payroll, payment or document history; anonymisation occurs only through retention processing after approved retention periods. | Legal, payroll and audit obligations and reproducibility. | No delete endpoints for employees with history; soft-delete only for records created in error; retention job with approval and legal hold. | A terminated employee’s payroll history remains available to authorised users; delete requests return 409. |
| BR-EMP-003 | Data minimisation | Sensitive optional fields are collected only when enabled with a recorded purpose; the system provides no fields for unnecessary special categories of data, and does not store biometric templates. | Privacy by design; reduces exposure. | Field enablement settings with purpose; import validation against enabled fields; review in DPIA (V-10). | With date of birth disabled, the field is absent from forms, API and imports. |
| BR-EMP-004 | Effective-dated assignments | Organisational assignment changes are effective-dated; exactly one primary assignment applies on any date; past assignments are not overwritten. | Accurate historical reporting and cost allocation. | Exclusion constraint on (employee_id, daterange) for primary assignments; history queries by date. | Two overlapping primary assignments for one employee cannot be saved. |
| BR-ORG-001 | Valid hierarchy | Organisational units and reporting lines form a hierarchy without cycles; units with active assignments cannot be closed. | Correct approvals and reporting. | Cycle check on save; referential checks on closure. | Creating a cycle is rejected; closing a department with active employees is blocked. |
| BR-ORG-002 | Cost allocation totals 100 % | Where an employee’s cost is split across cost centres, allocations effective on any date total exactly 100 %. | Complete and non-duplicated cost reporting. | Validation on save; deferred constraint check in transaction. | Allocations of 60 % + 50 % are rejected. |
| BR-CON-001 | One active contract per employment | An employee has at most one active employment contract per employment period on any date; contracts have start dates and, if fixed-term, end dates after the start date. | Unambiguous terms. | Exclusion constraint on date ranges; CHECK end_date ≥ start_date. | Saving an overlapping contract returns CONTRACT_OVERLAP. |
| BR-CON-002 | Contract amendments are versions | Changes to contract terms are recorded as approved, effective-dated versions; previous versions and their salary terms are preserved and immutable. | Historical accuracy and dispute resolution. | contract_versions table; no UPDATE of approved versions; triggers block changes. | An approved contract version cannot be edited; amendments create a new version. |
| BR-CON-003 | Probation within limits | Probation periods and extensions fall within the contract and configured maximums; limits must be confirmed against law (V-08). | Lawful and consistent probation handling. | Configurable maximum; validation on save and on extension. | An extension beyond the configured maximum is rejected or requires HR Director approval per setting. |
| BR-LCY-001 | Valid status transitions | Employment status changes follow the defined state machine with effective dates and reasons; final statuses can be followed only by a rehire. | Predictable lifecycle effects on access and payroll. | Transition table; explicit endpoint; status history. | Changing Terminated to Active is rejected. |
| BR-LCY-002 | Access follows employment | Privileged access is removed when a termination is recorded; all access ends after the last working day unless alumni access is enabled. | Prevents misuse by departing staff. | Lifecycle event handlers; scheduled deactivation; audit. | After the effective date, login fails with ACCOUNT_DEACTIVATED. |
| BR-REC-001 | Hiring requires approval | Vacancies are published only from approved requisitions; offers require approval, with additional approval above grade ranges. | Headcount and cost control. | Workflow state checks. | Publishing from an unapproved requisition is rejected. |
| BR-REC-002 | Applicant data retention | Unsuccessful applicants’ data is retained only for the configured period and then anonymised, unless consent to a talent pool is recorded. | Privacy and data minimisation. | Retention job; consent flag; document deletion. | Applicant data past retention without consent is anonymised by the nightly job. |

## 8.3 Attendance, Schedules and Overtime

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-ATT-001 | Corrections preserve originals | Approved attendance corrections create new record versions referencing the correction; original events and prior versions are preserved with audit history. | Integrity and dispute resolution. | Immutable attendance_events; versioned attendance_records; corrections table. | After a correction, both the original and corrected values are retrievable. |
| BR-ATT-002 | Holidays from configured calendars | Public holidays are applied only from approved holiday calendars entered or imported for the year; no holidays are hard-coded. | Holidays change by announcement each year. | Calendar per company/branch; payroll exception if calendar missing. | Without a calendar for the year, payroll raises HOLIDAY_CALENDAR_MISSING. |
| BR-ATT-003 | Duplicate events ignored | Attendance events duplicated by source ID or within the configured window are stored as duplicates and excluded from calculation. | Devices and integrations resend events. | UNIQUE (source, source_event_id); window check. | Re-sending an event does not change worked hours. |
| BR-ATT-004 | Attendance linked to employee and schedule | Each attendance record is associated with one employee, one work date and the schedule or shift applicable on that date; overnight shifts belong to the start work date. | Correct lateness, overtime and payroll attribution. | Foreign keys to employee and shift_assignment; attribution window logic. | An overnight shift’s hours appear on the start work date only. |
| BR-ATT-005 | Missing data is not assumed | Missing punches and unmapped events are flagged; the system never invents times; unresolved records are payroll exceptions. | Prevents silent pay errors. | Incomplete status; exception generation. | An incomplete record yields an exception in the payroll run. |
| BR-ATT-006 | Attendance locked after cut-off | Attendance approved for a payroll period is locked after the cut-off; later changes require the payroll adjustment workflow. | Stable payroll inputs. | Lock flag by period; API checks. | Editing a locked record is rejected with PERIOD_LOCKED. |
| BR-OVT-001 | Overtime quantities distinct | Recorded, approved, payroll-eligible and paid overtime are separate quantities; only payroll-eligible hours are paid. | Transparency and control. | Separate columns/records; payroll reads eligible hours only. | Unapproved recorded overtime is not paid. |
| BR-OVT-002 | Overtime requires approval | Overtime is paid only after approval by an authorised approver other than the employee. | Cost control. | Approval records; SoD check. | Overtime without approval has zero payroll-eligible hours. |
| BR-OVT-003 | Overtime rounding | Recorded overtime is rounded per the configured threshold and block (default: minimum 30 minutes, then down to 15-minute blocks). | Consistent, explainable calculation. | Rounding rule version stored with record. | Recorded 2 h 10 min becomes 2 h 0 min under the default rule. |
| BR-OVT-004 | No hard-coded overtime multipliers | Overtime rates, multipliers, night-work definitions and holiday treatments are configured, verified (V-04) and versioned; none are hard-coded. | Legal values must be verified and may change. | Rule versions with verification reference; activation control. | With no active rule, overtime pay is blocked with RULE_NOT_ACTIVE. |

## 8.4 Leave

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-LEV-001 | Balances follow policy | Leave balances result only from transactions generated under the employee’s applicable leave policy version (opening, accrual, taken, carry-forward, expiry, adjustment, encashment). | Explainable and auditable balances. | Balance = sum of transactions; policy version on each transaction; no direct balance edits. | The balance shown equals the sum of listed transactions. |
| BR-LEV-002 | Leave approval separate from payroll | Approving leave and calculating payroll are separate, separately authorised steps; payroll reads approved leave and its pay treatment. | Separation of duties. | Distinct permissions; payroll input collection. | A leave approver without payroll permission cannot run payroll; payroll uses only approved leave. |
| BR-LEV-003 | No negative balance unless permitted | Requests exceeding the available balance are rejected unless the policy allows negative balances up to a limit. | Prevents unintended entitlement. | Policy flag and limit; validation including pending requests. | A request exceeding balance under a no-negative policy is rejected. |
| BR-LEV-004 | Duration counting by policy | Leave duration is counted per the policy rule (working days or calendar days; holidays and rest days excluded or included). | Consistent deductions. | Calendar and schedule service. | A week with one holiday counts 4 working days under the working-day rule. |
| BR-LEV-005 | Changes to paid periods via adjustment | Leave approved, cancelled or changed for a period already finalized in payroll results in a payroll adjustment proposal, not a change to the finalized run. | Preserves finalized payroll. | Detection on leave change; adjustment proposal. | Cancelling paid unpaid-leave creates an adjustment in the next run. |

## 8.5 Salary and Payroll Processing

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-SAL-001 | Salary history preserved | Salary changes create new effective-dated, approved assignment versions; previous salary information is preserved and immutable. | Historical accuracy, reproducibility and disputes. | Versioned assignments; no UPDATE of approved rows; trigger protection. | Salary history shows all versions; approved versions cannot be edited. |
| BR-PAY-001 | Effective components used | Payroll calculations use the salary components, values and assignments effective on each day of the applicable payroll period. | Correct pay for changes in the period. | Daily effective resolution; proration. | A change effective mid-period produces two prorated lines. |
| BR-PAY-002 | Versioned formulas and rules | Payroll formulas, components, rounding rules, leave and overtime rules and statutory rule configurations are versioned with effective dates, approval and audit; active versions are immutable. | Reproducibility and control. | Version tables; status workflow; triggers block edits of active/used versions. | Editing an active version is rejected; a new version is required. |
| BR-PAY-003 | Only eligible employees included | Only employees eligible for the period (status, dates, payroll calendar, not on hold) and authorised manual inclusions are included in a payroll run. | Prevents payments to ineligible persons. | Eligibility query; manual inclusion requires reason and permission. | A terminated employee with last day before the period is excluded. |
| BR-PAY-004 | Gross, deductions and net distinct | Payroll stores gross pay, total deductions (by type), employer contributions and net pay separately for each employee and run; net = gross − deductions. | Clarity and reconciliation. | Separate columns; CHECK net_pay = gross_pay − total_deductions. | The database rejects a result row where net ≠ gross − deductions. |
| BR-PAY-005 | Finalized payroll immutable | Finalized payroll runs, results and payslip amounts are never silently edited or deleted. | Integrity of paid and reported amounts. | Status check in services; database triggers blocking UPDATE/DELETE on finalized rows; restricted DB roles; content hash. | Any attempt to update a finalized result fails at API and database levels. |
| BR-PAY-006 | Controlled corrections | Corrections to finalized payroll use adjustment items in later runs, supplemental runs or authorised reversal runs, each linked to the original and approved. | Traceable corrections. | Adjustment and reversal records with references. | A correction for May appears as an adjustment line in June referencing the May run. |
| BR-PAY-007 | Approvals before finalization | A payroll run cannot be finalized without all required approvals recorded by authorised approvers. | Control over payroll release. | Approval chain configuration; finalize precondition. | Finalizing a Submitted run with pending approvals is rejected. |
| BR-PAY-008 | No duplicate payroll runs | Only one regular run may exist per payroll period and scope (calendar and company, optionally branch) in any non-cancelled status; off-cycle and supplemental runs require explicit type, reason and authorisation. | Prevents double payment. | Partial unique index on (company_id, payroll_period_id, scope_key) WHERE run_type = regular AND status <> cancelled; idempotency keys. | Creating a second regular run for the same scope returns 409. |
| BR-PAY-009 | Precision and rounding policy | Calculations use decimal arithmetic with defined intermediate precision; final amounts are rounded per configured currency rules; rounding differences are recorded. | Accuracy and reproducibility. | Python Decimal with context; NUMERIC columns; rounding rule versions. | No float types are used for money; results match expected values to the minor unit. |
| BR-PAY-010 | Totals reconcile | Payroll run totals equal the sum of employee-level results; report totals equal run totals; payment totals reconcile to net pay. | Detects errors and tampering. | Reconciliation checks at submit, finalize and in reports. | A mismatch blocks submission and shows on reports as Fail. |
| BR-PAY-011 | No negative net pay | Negative net pay is never finalized; it is a blocking exception resolved by deferring deductions per policy or other approved action. | Employees cannot owe payroll a negative payment; deduction limits. | Exception; deferral records. | A run with negative net pay cannot be submitted. |
| BR-PAY-012 | Authorised and limited deductions | Non-statutory deductions require a valid authorisation basis and are subject to configured limits; the system does not assume any deduction is lawful (V-07). | Protects employees and the organisation. | Authorisation records; caps; exceptions. | A deduction without authorisation is not applied. |
| BR-PAY-013 | Recalculation only before approval | Payroll may be recalculated only in Draft or Calculated status; submitted or approved runs must be rejected back to Calculated first. | Approvers approve what was reviewed. | Status checks; approvals invalidated on recalculation. | Recalculating an Approved run is rejected. |
| BR-PAY-014 | Traceable inputs | Each payroll result is linked to its input snapshot, salary versions, attendance, overtime, leave, loans and rule versions, calculation time, reviewer and approver. | Reproducibility and audit. | Snapshot and trace tables; foreign keys to versions. | For any result line, the trace shows formula, inputs and versions. |
| BR-PAY-015 | Period close locks inputs | Closing a payroll period locks attendance, leave and payroll inputs for that period. | Stable history. | Period status; lock checks. | Leave changes for a closed period create adjustment proposals only. |
| BR-PAY-016 | Configured proration method | Mid-period changes, joiners and leavers are prorated using the method configured for each component (calendar days, working days or 30-day basis). | Consistent and explainable pay. | Component attribute; engine implementation; tests. | Proration results match the configured method in test cases. |
| BR-PAY-017 | Retroactive changes as adjustments | Changes effective in finalized periods are paid or recovered as retroactive adjustments in an open run, calculated with the rule versions of the original period. | Correct differences without altering history. | Retro engine; adjustment lines with origin period. | A retro increase appears as a separate adjustment line with origin period. |

## 8.6 Statutory Rules

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-STA-001 | Validated effective-dated statutory rules | Statutory deductions and contributions are calculated only with rule versions that are verified, approved and effective for the period. | Correct statutory amounts; no invented rules. | Rule status checks; blocking exceptions. | Payroll with a Draft rule raises RULE_NOT_ACTIVE. |
| BR-STA-002 | Verification before activation | Activation of a statutory rule version requires a verification reference from an authoritative source or qualified adviser, passing test cases and approval by a second user. | Prevents unverified legal logic in production. | Activation endpoint preconditions. | Activation without verification reference returns VERIFICATION_REQUIRED. |
| BR-STA-003 | Historical results keep rule versions | Finalized payroll results retain the rule versions used; new versions never change historical results. | Historical accuracy. | Version foreign keys; no recalculation of finalized runs. | Reprinting an old payslip shows original statutory amounts. |

## 8.7 Payslips, Payments, Loans and Benefits

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-PSL-001 | Payslips show only own data | A payslip contains one employee’s data and is accessible only to that employee and authorised payroll users. | Confidentiality. | Ownership checks; per-employee files. | Requests for another employee’s payslip return 404. |
| BR-PSL-002 | Reissue is versioned | Reissued payslips are new versions marked Reissued; amounts change only via adjustment runs. | Avoids conflicting payslips. | payslip_versions; reissue approval. | Version 1 and 2 coexist and are labelled. |
| BR-PPM-001 | Payment status distinct | Payment status is distinct from payroll approval and finalization status; finalization does not imply payment. | Accurate cash and liability tracking. | Separate status fields and tables. | A finalized run shows payment status Payment Pending until payments are recorded. |
| BR-PPM-002 | Payment batches from finalized runs only | Payment batches are created only from finalized runs; each employee net pay is included in at most one active batch. | Prevents premature or duplicate payment. | Precondition; unique active inclusion. | Creating a batch from an Approved run is rejected. |
| BR-PPM-003 | Failed payments reissued with approval | Failed payments are reissued only after details are corrected and approved; the original failed payment remains recorded. | Prevents diversion and duplicates. | Payment event history; approval. | A reissue references the failed payment. |
| BR-PPM-004 | Payment reconciliation | Paid, failed and outstanding amounts reconcile to run net pay; differences are reported. | Financial control. | Reconciliation report and check. | Reconciliation shows zero difference when all payments recorded. |
| BR-LON-001 | Loan deductions authorised | Advance and loan repayments are deducted only with an approved loan and a recorded deduction authorisation, within configured limits. | Prevents unauthorised deductions. | Authorisation records; payroll input check. | Without authorisation, no instalment is deducted. |
| BR-LON-002 | Loan balance integrity | Outstanding loan balance equals disbursed amount minus repayments and approved adjustments; repayments cannot exceed the outstanding balance. | Accurate balances. | Transaction-based balance; CHECK. | An instalment larger than the outstanding balance is capped to the balance. |
| BR-BEN-001 | Benefits distinct from earnings | Benefits are administered separately from cash earnings; only configured, verified components affect payroll. | Correct pay and reporting. | Separate tables; component link. | Employer benefit cost does not appear as employee earnings. |

## 8.8 Documents, Reporting, Import and Audit

| Rule ID | Rule | Statement | Purpose | Implementation Implications | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- |
| BR-DOC-001 | Document access by classification | Employee document access is restricted according to document classification and type permissions. | Confidentiality of HR documents. | Classification on each document; permission checks; signed URLs. | A user without Restricted permission cannot list or download Restricted documents. |
| BR-DOC-002 | Safe file handling | Uploaded files are validated by type and size, scanned for malware and stored in private encrypted storage. | Security. | Validation pipeline; storage configuration. | Disallowed or infected files are rejected. |
| BR-RPT-001 | Reports identify period and status | Payroll reports state the payroll period, run identifiers and run status (e.g., Calculated – not approved, Finalized) and the generation time. | Prevents misuse of draft figures. | Report header standard; watermark for non-finalized. | A report on a non-finalized run shows a DRAFT watermark and status. |
| BR-RPT-002 | Controlled exports | Exports of personal or payroll data require export permission, are logged and exclude fields the user cannot view. | Prevents data leakage. | Export service; logs; field filtering. | Each export creates a log entry; restricted fields absent without permission. |
| BR-IMP-001 | Imports cannot overwrite controlled data | Imports never silently overwrite approved or finalized payroll records, locked attendance or closed periods; updates to existing records require explicit mode and permission. | Integrity. | Validation; period lock checks; insert-only default. | Rows targeting finalized periods are rejected. |
| BR-AUD-001 | Critical actions audited | All critical HR and payroll actions (create, change, approve, reject, finalize, export, access to Restricted data, configuration changes, role changes) are recorded in an append-only audit trail with user, time, before and after values. | Accountability and investigation. | Audit service in the same transaction; append-only table with hash chain; restricted DB role. | Each listed action produces an audit entry; audit entries cannot be updated or deleted. |
| BR-AUD-002 | Audit trail integrity | Audit records are append-only, hash-chained and retained for the configured period; integrity is verified daily. | Tamper evidence. | Hash chain; verification job; alerts. | Modifying an audit row in the database is detected by the verification job. |

# 9. Business Workflows

Each workflow lists trigger, actors, preconditions, main steps, alternative paths, validation rules, data affected, approval requirements, error handling, audit events and completion criteria, followed by a Mermaid flowchart. Amounts are illustrative.

## 9.1 Workflow Catalogue

| ID | Workflow | Main actors | Payroll impact |
| --- | --- | --- | --- |
| WF-01 | Creating a new employee | HROFF, HRMGR | Eligible from start date |
| WF-02 | Recruiting and hiring a candidate | DEPTMGR, HRMGR, HRDIR | Creates employee and draft contract |
| WF-03 | Completing employee onboarding | HROFF, task owners | None directly |
| WF-04 | Updating employment terms | HROFF, HRMGR | Effective-dated; retro if in finalized period |
| WF-05 | Recording attendance | EMPL, devices, System | Input to payroll after approval |
| WF-06 | Correcting attendance | EMPL, LINEMGR | New record version; adjustment if locked |
| WF-07 | Requesting and approving leave | EMPL, LINEMGR, HROFF | Paid/unpaid days |
| WF-08 | Recording and approving overtime | EMPL, LINEMGR | Payroll-eligible hours |
| WF-09 | Changing salary | HRMGR, PAYMGR, approver | New salary version; proration or retro |
| WF-10 | Calculating payroll | PAYOFF, System | Results |
| WF-11 | Reviewing and approving payroll | PAYMGR, approvers | Approval |
| WF-12 | Finalizing payroll | PAYMGR | Immutable results |
| WF-13 | Generating payslips | System, PAYOFF | Documents |
| WF-14 | Preparing payroll payments | PAYOFF, PAYMGR, FINOFF | Payment batches |
| WF-15 | Recording failed salary payments | PAYOFF, FINOFF | Failed and reissued payments |
| WF-16 | Correcting finalized payroll | PAYOFF, PAYMGR, approvers | Adjustments or supplemental run |
| WF-17 | Processing employee resignation | EMPL, LINEMGR, HROFF, PAYOFF | Final pay |
| WF-18 | Processing employee termination | HRMGR, HRDIR, PAYMGR | Final pay; immediate access changes |
| WF-19 | Closing a payroll period | PAYMGR | Inputs locked |
| WF-20 | Exporting payroll reports | PAYMGR, FINOFF, AUDITOR | None |

## 9.2 Workflow Specifications

### WF-01 Creating a new employee

| Element | Specification |
| --- | --- |
| Trigger | New hire confirmed (manual or from WF-02) |
| Actors | HR Officer (create); HR Manager (approve when configured); System Administrator (account) |
| Preconditions | Organisation, positions, payroll calendar and ID scheme configured |
| Main steps | 1. Enter legal name (EN, optional KM), employment type, hire date, probation end. 2. System generates or validates employee ID. 3. Enter primary assignment (branch, department, position, grade, manager, location, cost centre, payroll calendar). 4. Enter contact, emergency contact and enabled optional fields. 5. Create contract (WF-04 rules) and salary assignment (WF-09 rules). 6. Add bank account if paid by transfer. 7. Upload documents. 8. Submit; HR Manager approves (if configured). 9. Onboarding checklist and user account invitation created. |
| Alternative paths | Import (FR-IMP-001); conversion from candidate; rehire on existing person record |
| Validation rules | Unique employee ID (BR-EMP-001); required fields; dates; duplicate person warning; one primary assignment (BR-EMP-004) |
| Data affected | employees, employee_assignments, employee_contacts, employment_contracts, employee_salary_assignments, employee_bank_accounts, employee_documents, users, employee_checklists |
| Approval requirements | HR Manager approval of the record (configurable); salary and contract approvals per WF-04 and WF-09 |
| Error handling | Validation errors returned per field; duplicate warning requires confirmation; failure to send invitation retried and shown |
| Audit events | employee.created, employee.approved, assignment.created, bank_account.added, user.invited |
| Completion criteria | Employee status Onboarding or Active, approved; contract and salary approved; payroll eligible from start date |

Figure 6. WF-01 Creating a new employee

### WF-02 Recruiting and hiring a candidate

| Element | Specification |
| --- | --- |
| Trigger | Vacancy needed (new position or replacement) |
| Actors | Department Manager; HR Director or Owner (approve); recruiter (HR Officer/Manager); interviewers |
| Preconditions | Recruitment module enabled; position and grade exist |
| Main steps | 1. Raise requisition. 2. Approve requisition. 3. Publish vacancy. 4. Record applications and CVs. 5. Screen and shortlist. 6. Schedule interviews and record feedback. 7. Assessment (optional). 8. Prepare offer within grade range. 9. Approve offer. 10. Send offer letter. 11. Record acceptance. 12. Convert to employee (WF-01). |
| Alternative paths | Candidate withdraws; rejected at any stage; requisition cancelled; offer above range requires extra approval; internal candidate |
| Validation rules | Vacancy only from approved requisition (BR-REC-001); stage transitions per pipeline; duplicate applicant check |
| Data affected | job_requisitions, job_vacancies, applicants, job_applications, interviews, interview_feedback, job_offers, employees |
| Approval requirements | Requisition approval; offer approval (additional above grade maximum) |
| Error handling | Interviewer conflict warning; offer template merge errors shown before sending |
| Audit events | requisition.approved, application.stage_changed, offer.approved, candidate.converted |
| Completion criteria | Candidate status Hired; employee record in Onboarding; other applicants closed with outcome; retention clock started for unsuccessful applicants (BR-REC-002) |

Figure 7. WF-02 Recruiting and hiring a candidate

### WF-03 Completing employee onboarding

| Element | Specification |
| --- | --- |
| Trigger | Employee created with status Onboarding |
| Actors | HR Officer (coordinator); System Administrator; line manager; employee |
| Preconditions | Checklist template applicable to the employee |
| Main steps | 1. Checklist generated with tasks and due dates. 2. Registration and contract documentation completed. 3. Documents verified. 4. User account created and activated. 5. Department assignment confirmed. 6. Equipment assigned (if included). 7. Employee acknowledges policies. 8. Training assigned. 9. Probation review scheduled. 10. HR closes the checklist. |
| Alternative paths | Start date postponed (tasks rescheduled); rehire template |
| Validation rules | Mandatory tasks complete before closure; employee start date reached for status change to Active/Probation |
| Data affected | employee_checklists, employee_checklist_tasks, users, asset_assignments, policy_acknowledgements, employee_training_records |
| Approval requirements | None, except contract and salary approvals (WF-04, WF-09) |
| Error handling | Overdue tasks escalated; missing documents listed in RPT-45 |
| Audit events | checklist.created, task.completed, policy.acknowledged, checklist.closed |
| Completion criteria | All mandatory tasks done; employee status Probation or Active on start date |

Figure 8. WF-03 Completing employee onboarding

### WF-04 Updating employment terms

| Element | Specification |
| --- | --- |
| Trigger | Promotion, transfer, change of hours, contract renewal or amendment |
| Actors | HR Officer (prepare); HR Manager or HR Director (approve); Payroll Manager (informed of salary effects) |
| Preconditions | Active contract |
| Main steps | 1. Select change type and effective date. 2. Edit terms (position, department, hours, salary terms, allowances, end date). 3. System shows payroll impact (proration in open period or retroactive adjustment). 4. Submit for approval. 5. On approval, new contract version and assignment rows created; salary assignment updated (WF-09 rules). 6. Amendment document generated and signed copy uploaded. |
| Alternative paths | Renewal of fixed-term contract; conversion to open-ended; cancellation before effective date |
| Validation rules | No overlapping contracts (BR-CON-001); probation within limits (BR-CON-003); effective date vs. period status |
| Data affected | contract_versions, contract_amendments, employee_assignments, employee_salary_assignments, payroll_adjustments (proposals) |
| Approval requirements | HR Manager; HR Director or Owner above thresholds |
| Error handling | Change into a locked period → retroactive path; conflicting future change → user must resolve |
| Audit events | contract.amended, assignment.changed, retro_adjustment.proposed |
| Completion criteria | New version approved and effective; previous version preserved; payroll impact queued |

Figure 9. WF-04 Updating employment terms

### WF-05 Recording attendance

| Element | Specification |
| --- | --- |
| Trigger | Employee checks in or out (device, self-service, manual) |
| Actors | Employee; device or connector; HR Officer (manual); System |
| Preconditions | Employee active; schedule assigned; device registered and mapped |
| Main steps | 1. Event received with source and source event ID. 2. Authentication of device/user. 3. Duplicate check. 4. Store immutable event. 5. Daily job pairs events to shifts (overnight attribution). 6. Calculate worked hours, breaks, lateness, early departure, overtime candidate. 7. Flag exceptions (missing punch, absence). 8. Notify employee and manager. |
| Alternative paths | File import of device exports; manual entry with reason; unmapped device user → quarantine |
| Validation rules | Not in future; employee active; duplicate window (BR-ATT-003); attribution window (BR-ATT-004) |
| Data affected | attendance_events, attendance_records, payroll inputs (later) |
| Approval requirements | None for capture; manager approval for the period (WF-06 / FR-ATT-011) |
| Error handling | Device clock drift flagged; quarantine for unmapped; incomplete records not assumed (BR-ATT-005) |
| Audit events | attendance.event_received, attendance.duplicate, attendance.manual_entry, attendance.record_calculated |
| Completion criteria | Daily record calculated with status Complete, Incomplete or Absent; exceptions notified |

Figure 10. WF-05 Recording attendance

### WF-06 Correcting attendance

| Element | Specification |
| --- | --- |
| Trigger | Employee or manager identifies a wrong or missing attendance entry |
| Actors | Employee or manager (request); Line or Department Manager (approve); HR (if escalated) |
| Preconditions | Daily record exists; period not closed |
| Main steps | 1. Open record and request correction (times, reason, evidence). 2. Approver reviews original events and request. 3. Approve or reject with comment. 4. On approval, new record version referencing the correction is calculated. 5. Notifications to requester. |
| Alternative paths | Period locked → HR creates payroll adjustment input instead (WF-16 rules); manager-initiated correction approved by the next level |
| Validation rules | Approver ≠ requester and ≠ subject employee (BR-SEC-002); corrected times plausible; within correction window |
| Data affected | attendance_corrections, attendance_records (new version), payroll_adjustments (if locked) |
| Approval requirements | Manager in reporting line |
| Error handling | Conflicting pending corrections → only one pending per record; stale run marked if payroll calculated |
| Audit events | attendance.correction_requested, attendance.correction_approved/rejected, attendance.record_versioned |
| Completion criteria | Record shows corrected version; original preserved (BR-ATT-001) |

Figure 11. WF-06 Correcting attendance

### WF-07 Requesting and approving leave

| Element | Specification |
| --- | --- |
| Trigger | Employee needs leave |
| Actors | Employee; Line Manager; HR Officer (second step when configured) |
| Preconditions | Leave policy assigned; employee status permits leave |
| Main steps | 1. Employee selects type, dates and half days. 2. System calculates duration and projected balance. 3. Attach documents if required. 4. Submit. 5. Approver(s) notified. 6. Approve or reject. 7. On approval: leave transaction, attendance marked Leave, calendar updated. 8. Employee notified. |
| Alternative paths | Cancellation (before start: balance restored; after payroll: adjustment); HR records on behalf; escalation if not decided in time |
| Validation rules | Balance (BR-LEV-003); duration counting (BR-LEV-004); overlap; notice; documentation |
| Data affected | leave_requests, leave_approvals, leave_transactions, leave_balances, attendance_records |
| Approval requirements | Per policy chain; no self-approval |
| Error handling | Insufficient balance → rejected at submission; approver absent → delegation or escalation |
| Audit events | leave.requested, leave.approved, leave.rejected, leave.cancelled, leave.balance_changed |
| Completion criteria | Request decided; balance and attendance updated; payroll sees paid/unpaid days |

Figure 12. WF-07 Requesting and approving leave

### WF-08 Recording and approving overtime

| Element | Specification |
| --- | --- |
| Trigger | Overtime requested in advance or detected from attendance |
| Actors | Employee; Line Manager; HR (above caps) |
| Preconditions | Overtime rule versions active (V-04); employee category eligibility defined |
| Main steps | 1. Request (optional). 2. Attendance processing calculates recorded overtime with rounding. 3. System categorises (ordinary, rest day, holiday, night). 4. Manager approves all, part or none. 5. Approved hours within cut-off become payroll-eligible. 6. Payroll calculates payment with the rule version. |
| Alternative paths | Ineligible employee → informational only; approval after cut-off → next period; above cap → HR approval |
| Validation rules | Approved ≤ recorded (unless manual with reason); caps; SoD |
| Data affected | overtime_requests, overtime_records, overtime_approvals, payroll inputs |
| Approval requirements | Manager; HR above caps |
| Error handling | Rule not active → payroll blocking exception |
| Audit events | overtime.requested, overtime.recorded, overtime.approved, overtime.paid |
| Completion criteria | Each overtime record has recorded, approved, eligible and paid quantities (BR-OVT-001) |

Figure 13. WF-08 Recording and approving overtime

### WF-09 Changing salary

| Element | Specification |
| --- | --- |
| Trigger | Annual review, promotion, correction, mass increase |
| Actors | HR Manager or Payroll Officer (request); Payroll Manager (review); HR Director or Owner (approve above threshold) |
| Preconditions | Employee has an active salary assignment |
| Main steps | 1. Create salary change request (components, new values, effective date, reason). 2. Validation against grade range and minimum wage setting. 3. Impact preview (proration or retroactive). 4. Approval chain. 5. On approval, new assignment version created; previous version closed at effective date − 1. 6. Employee notified (optional letter). |
| Alternative paths | Mass change batch; retroactive change; rejection |
| Validation rules | BR-SAL-001, grade range warning, currency, effective date vs. periods, SoD |
| Data affected | salary_change_requests, employee_salary_assignments, employee_salary_assignment_lines, payroll_adjustments (proposals) |
| Approval requirements | One or two levels by amount/percentage |
| Error handling | Conflict with a pending change → blocked; Stale flag on calculated runs |
| Audit events | salary.change_requested, salary.change_approved, salary.version_created, salary.viewed |
| Completion criteria | New version effective; history intact; payroll impact applied in correct period |

Figure 14. WF-09 Changing salary

### WF-10 Calculating payroll

| Element | Specification |
| --- | --- |
| Trigger | Payroll calendar date or Payroll Officer action |
| Actors | Payroll Officer; System (calculation job) |
| Preconditions | Period open; attendance cut-off passed; required rule versions active; no other regular run for the scope |
| Main steps | 1. Create run (type, period, scope) with idempotency key. 2. Determine eligible employees. 3. Collect inputs and create snapshot. 4. Enqueue calculation job. 5. For each employee: resolve components per day, calculate earnings, statutory bases, deductions, employer contributions, rounding, net pay, trace. 6. Validate and generate exceptions. 7. Compute run totals and reconciliation. 8. Status Calculated; notify Payroll Officer. |
| Alternative paths | Recalculate selected employees after corrections; cancel run in Draft or Calculated |
| Validation rules | BR-PAY-001, BR-PAY-003, BR-PAY-008, BR-PAY-009, BR-PAY-011, BR-PAY-012, BR-STA-001 |
| Data affected | payroll_runs, payroll_run_employees, payroll_input_snapshots, payroll_items, payroll_item_traces, payroll_exceptions |
| Approval requirements | None at this step |
| Error handling | Job failure → transaction rollback per chunk, run back to Draft with error log; retry |
| Audit events | payroll.run_created, payroll.calculation_started, payroll.calculation_completed, payroll.calculation_failed |
| Completion criteria | Run Calculated; all employees with results or exceptions; totals reconcile |

Figure 15. WF-10 Calculating payroll

### WF-11 Reviewing and approving payroll

| Element | Specification |
| --- | --- |
| Trigger | Run Calculated |
| Actors | Payroll Officer (resolve exceptions); Payroll Manager (review, submit); approvers (HR Director, Finance, Owner) |
| Preconditions | No blocking exceptions; run not Stale |
| Main steps | 1. Payroll Officer resolves or justifies exceptions (recalculate as needed). 2. Payroll Manager reviews register, variances vs. previous period, exceptions, totals. 3. Submit. 4. Approver(s) review summary and details; approve or reject with comments. 5. When all levels approve, status Approved. |
| Alternative paths | Reject → back to Calculated; changes after submission require rejection first (BR-PAY-013) |
| Validation rules | BR-PAY-007, BR-PAY-010, BR-SEC-002 |
| Data affected | payroll_runs (status), payroll_approvals, payroll_exceptions (resolution) |
| Approval requirements | Configured chain (e.g., HR Director, then Finance above a total threshold) |
| Error handling | Approver unavailable → delegation; input changes while Submitted → run flagged Stale and must be rejected and recalculated |
| Audit events | payroll.exception_resolved, payroll.submitted, payroll.approved, payroll.rejected |
| Completion criteria | Run Approved with all approvals recorded |

Figure 16. WF-11 Reviewing and approving payroll

### WF-12 Finalizing payroll

| Element | Specification |
| --- | --- |
| Trigger | Run Approved |
| Actors | Payroll Manager (not the preparer) |
| Preconditions | All approvals; reconciliation passes; offboarding pay items resolved |
| Main steps | 1. Finalizer confirms with re-authentication (MFA if enabled). 2. System re-verifies status, approvals and totals in one transaction. 3. Results marked Finalized; content hash computed; database protection active. 4. Loan repayments, leave encashments and adjustments marked as settled in payroll. 5. Payslip generation and payment preparation enabled. |
| Alternative paths | Finalization rejected due to changed inputs → run returned to Calculated |
| Validation rules | BR-PAY-005, BR-PAY-007, BR-PAY-010 |
| Data affected | payroll_runs, payroll_run_employees, employee_loan_repayments, leave_transactions, payroll_adjustments |
| Approval requirements | Finalize permission and SoD |
| Error handling | Transaction failure → nothing finalized; idempotent retry |
| Audit events | payroll.finalized (with hash) |
| Completion criteria | Run Finalized and immutable; payment status Payment Pending |

Figure 17. WF-12 Finalizing payroll

### WF-13 Generating payslips

| Element | Specification |
| --- | --- |
| Trigger | Run Finalized |
| Actors | System; Payroll Officer (monitor, reissue) |
| Preconditions | Approved template version |
| Main steps | 1. Background job renders PDF per employee in language setting. 2. Stores encrypted file with hash. 3. Verifies totals against results. 4. Publishes on release date. 5. Notifies employees. |
| Alternative paths | Reissue (new version with reason and approval); adjustment payslip for supplemental runs |
| Validation rules | Only Finalized runs (BR-PAY-005); own payslip access (BR-PSL-001) |
| Data affected | payslips, payslip_versions, notifications |
| Approval requirements | Reissue approval by Payroll Manager |
| Error handling | Render failure retried 3 times then listed; email failures do not block self-service |
| Audit events | payslip.generated, payslip.published, payslip.downloaded, payslip.reissued |
| Completion criteria | Every employee in the run has a published payslip |

Figure 18. WF-13 Generating payslips

### WF-14 Preparing payroll payments

| Element | Specification |
| --- | --- |
| Trigger | Run Finalized |
| Actors | Payroll Officer (prepare); Payroll Manager or Finance (approve); Finance (release in bank portal) |
| Preconditions | Bank accounts approved; bank file format configured (V-13) |
| Main steps | 1. Create batch(es) by method, bank and currency. 2. Review totals vs. net pay. 3. Approve batch. 4. Export bank file (hash recorded) or cash list. 5. Finance uploads to bank and releases. 6. Status Exported/Sent. |
| Alternative paths | Payment hold for an employee; split payments; cash payments |
| Validation rules | BR-PPM-002; totals; active approved bank accounts |
| Data affected | payroll_payment_batches, payroll_payments, payroll_payment_events |
| Approval requirements | Batch approval (≠ preparer) |
| Error handling | Missing bank details → excluded with exception; re-export warning |
| Audit events | payment.batch_created, payment.batch_approved, payment.file_exported |
| Completion criteria | All net pay included in approved batches or explicitly held |

Figure 19. WF-14 Preparing payroll payments

### WF-15 Recording failed salary payments

| Element | Specification |
| --- | --- |
| Trigger | Bank status file or notice reports a rejected payment |
| Actors | Payroll Officer; Finance Officer; HR (bank details); employee |
| Preconditions | Payment batch Sent |
| Main steps | 1. Import status or record manually. 2. Payment marked Failed with reason. 3. Employee and HR notified. 4. Bank details corrected via approved change. 5. Reissue payment in a new batch (approval). 6. Record success. 7. Reconcile run. |
| Alternative paths | Pay in cash if policy allows; hold pending investigation |
| Validation rules | BR-PPM-003, BR-SEC-003 |
| Data affected | payroll_payments, payroll_payment_events, employee_bank_accounts |
| Approval requirements | Bank detail change approval; reissue batch approval |
| Error handling | Unmatched status rows → error report |
| Audit events | payment.failed, payment.reissued, payment.paid |
| Completion criteria | Each failed payment reissued and paid or explicitly held; run reconciliation updated |

Figure 20. WF-15 Recording failed salary payments

### WF-16 Correcting finalized payroll

| Element | Specification |
| --- | --- |
| Trigger | Error or late change discovered after finalization |
| Actors | Payroll Officer (prepare); Payroll Manager (review); approvers |
| Preconditions | Original run Finalized |
| Main steps | 1. Identify employees, components and origin period. 2. Choose method: adjustment in next regular run (default), supplemental run (urgent payment), or reversal run (wrong run). 3. Calculate difference using original period inputs and rule versions with corrected data. 4. Review and approve like a normal run. 5. Finalize; payslip shows adjustment lines with origin period. |
| Alternative paths | Recovery of overpayment only with authorisation and within limits (BR-PAY-012, V-07) |
| Validation rules | BR-PAY-006, BR-PAY-017, BR-STA-003 |
| Data affected | payroll_adjustments, new payroll_runs, payroll_items |
| Approval requirements | Same as payroll approval; reversal requires Owner or HR Director |
| Error handling | Original run is never modified |
| Audit events | payroll.adjustment_created, payroll.supplemental_created, payroll.reversal_created |
| Completion criteria | Difference paid or recovered; original run unchanged and linked |

Figure 21. WF-16 Correcting finalized payroll

### WF-17 Processing employee resignation

| Element | Specification |
| --- | --- |
| Trigger | Employee submits resignation |
| Actors | Employee; Line Manager; HR Officer; HR Manager; Payroll Officer; System Administrator |
| Preconditions | Employee active or on probation |
| Main steps | 1. Resignation submitted (self-service or HR) with notice date and proposed last day. 2. Manager acknowledges; HR confirms dates against notice rules (V-06). 3. Separation approved. 4. Offboarding checklist generated: exit interview, asset return, handover, leave review, advances review. 5. Final pay review prepared (FR-ONB-010). 6. Access: privileged roles reviewed; self-service until last day. 7. Final payroll approved and paid. 8. Status Resigned on effective date; account deactivated. |
| Alternative paths | Withdrawal before effective date (approval); garden leave; early release |
| Validation rules | Dates; notice; open items before final pay finalization |
| Data affected | separations, employee_status_history, employee_checklists, payroll inputs, users |
| Approval requirements | HR Manager for separation; Payroll Manager for final pay |
| Error handling | Open mandatory items block final pay finalization |
| Audit events | separation.recorded, separation.approved, access.deactivated, final_pay.finalized |
| Completion criteria | Final pay paid; checklist closed; status Resigned; access ended |

Figure 22. WF-17 Processing employee resignation

### WF-18 Processing employee termination

| Element | Specification |
| --- | --- |
| Trigger | Organisation decides to end employment (performance, conduct, redundancy, other) |
| Actors | HR Manager (prepare); HR Director or Owner (approve); System Administrator; Payroll Manager |
| Preconditions | Documented grounds and procedure confirmed with legal adviser as needed (V-06) |
| Main steps | 1. Record termination with reason category, notice, last day, documents. 2. Approval. 3. Immediately remove privileged roles; set access end per decision (immediate or last day). 4. Offboarding checklist (asset return, exit documents). 5. Final pay review including entitlements to be determined per policy and law (V-06). 6. Final payroll approval and payment. 7. Status Terminated; documentation generated. |
| Alternative paths | Termination during probation; contract expiry (non-renewal) handled as Contract Expired |
| Validation rules | Approval; SoD; no deletion of history (BR-EMP-002) |
| Data affected | separations, employee_status_history, users, user_roles, payroll inputs |
| Approval requirements | HR Director or Owner |
| Error handling | Disputed termination: hold final status change; payments continue per decision |
| Audit events | termination.recorded, termination.approved, access.privileges_removed, access.deactivated |
| Completion criteria | Access revoked as decided; final pay processed; documentation stored |

Figure 23. WF-18 Processing employee termination

### WF-19 Closing a payroll period

| Element | Specification |
| --- | --- |
| Trigger | All runs for the period Paid, or Payroll Manager decides to close with outstanding items |
| Actors | Payroll Manager; Finance Officer |
| Preconditions | No runs in Draft, Calculated, Submitted or Approved for the period |
| Main steps | 1. Check runs, payments and reconciliation. 2. List outstanding failed or held payments. 3. Confirm close. 4. System locks attendance, leave and payroll inputs for the period. 5. Accounting journal export generated (optional). |
| Alternative paths | Close with outstanding payments recorded as carried items |
| Validation rules | BR-PAY-015 |
| Data affected | payroll_periods, attendance_records (lock), leave_transactions (lock) |
| Approval requirements | Payroll Manager |
| Error handling | Open runs block closure |
| Audit events | payroll.period_closed |
| Completion criteria | Period Closed; later changes only via adjustments |

Figure 24. WF-19 Closing a payroll period

### WF-20 Exporting payroll reports

| Element | Specification |
| --- | --- |
| Trigger | User needs payroll information (management, finance, audit) |
| Actors | Payroll Manager, Finance Officer, Auditor, Owner |
| Preconditions | Report and export permissions |
| Main steps | 1. Select report, period, run(s), filters. 2. System validates permission and scope. 3. Generates report with header (period, run IDs, status, generated time) and reconciliation checks. 4. User exports PDF, XLSX or CSV. 5. Export logged; file stored temporarily with signed URL. |
| Alternative paths | Large export as background job; scheduled report |
| Validation rules | BR-RPT-001, BR-RPT-002, BR-SEC-001 |
| Data affected | report_jobs, export_logs |
| Approval requirements | None (permission-based); bulk personal data export may require approval (configurable) |
| Error handling | Timeout → background job; reconciliation failure shown prominently |
| Audit events | report.generated, report.exported |
| Completion criteria | File delivered; log entry recorded |

Figure 25. WF-20 Exporting payroll reports

# 10. Use Cases

## 10.1 Use Case Catalogue

| ID | Use case | Primary actor | Workflow |
| --- | --- | --- | --- |
| UC-01 | Sign in and manage own account | Any user | — |
| UC-02 | Manage users, roles and permissions | System Administrator | — |
| UC-03 | Configure organisation structure and calendars | HR Manager | — |
| UC-04 | Create and maintain an employee record | HR Officer | WF-01 |
| UC-05 | Recruit and hire a candidate | HR Manager | WF-02 |
| UC-06 | Onboard a new employee | HR Officer | WF-03 |
| UC-07 | Manage an employment contract | HR Officer | WF-04 |
| UC-08 | Record and correct attendance | Employee / Line Manager | WF-05, WF-06 |
| UC-09 | Plan and publish shifts | Department Manager | — |
| UC-10 | Request and approve leave | Employee / Line Manager | WF-07 |
| UC-11 | Request and approve overtime | Employee / Line Manager | WF-08 |
| UC-12 | Change an employee’s salary | HR Manager | WF-09 |
| UC-13 | Configure payroll components and statutory rules | Payroll Manager | — |
| UC-14 | Run, review and approve payroll | Payroll Officer / Payroll Manager | WF-10, WF-11, WF-12 |
| UC-15 | Generate and access payslips | System / Employee | WF-13 |
| UC-16 | Prepare and reconcile payroll payments | Payroll Officer / Finance Officer | WF-14, WF-15 |
| UC-17 | Correct finalized payroll | Payroll Manager | WF-16 |
| UC-18 | Process a resignation or termination | HR Officer / HR Manager | WF-17, WF-18 |
| UC-19 | Manage an advance or loan | Employee / Payroll Officer | — |
| UC-20 | Generate and export reports | Manager / Payroll Manager / Auditor | WF-19, WF-20 |
| UC-21 | Conduct a performance review | Line Manager | — |
| UC-22 | Manage training and certifications | HR Officer | — |

## 10.2 Use Case Specifications

### UC-01 Sign in and manage own account

| Element | Description |
| --- | --- |
| Primary actor | Any user |
| Supporting actors | Email service (reset, MFA recovery) |
| Preconditions | Active account |
| Main success scenario | 1. User enters username or work email and password. 2. Backend checks lockout, verifies password and MFA if required. 3. Session created; permissions and scopes loaded. 4. Role dashboard displayed. 5. User changes password or preferences when needed. |
| Alternative scenarios | Password reset by link; MFA enrolment; session revocation from profile |
| Exception scenarios | Wrong credentials; locked account; deactivated account; expired reset link |
| Postconditions | Authenticated session; audit events |
| Related requirements | FR-AUTH-001, FR-AUTH-002, FR-AUTH-003, FR-AUTH-005, FR-AUTH-008, FR-AUTH-009, FR-AUTH-010 |
| Business rules | BR-SEC-004, BR-AUD-001 |
| Acceptance criteria | AT-AUTH-01, AT-AUTH-04 |

### UC-02 Manage users, roles and permissions

| Element | Description |
| --- | --- |
| Primary actor | System Administrator |
| Supporting actors | HR Director or Owner (approve restricted grants) |
| Preconditions | user.manage permission |
| Main success scenario | 1. Create account linked to an employee. 2. Assign roles and scopes. 3. Restricted permissions sent for approval. 4. Approver approves. 5. Invitation sent. 6. Quarterly access review completed. |
| Alternative scenarios | Custom role creation; technical account without employee link; deactivation |
| Exception scenarios | Self-grant attempt; second account for the same employee; grant beyond own permissions |
| Postconditions | Access effective after approval; audit |
| Related requirements | FR-AUTH-004, FR-AUTH-006, FR-AUTH-007, FR-AUTH-012, FR-AUTH-014 |
| Business rules | BR-SEC-002, BR-SEC-005 |
| Acceptance criteria | AT-AUTH-02, AT-AUTH-03 |

### UC-03 Configure organisation structure and calendars

| Element | Description |
| --- | --- |
| Primary actor | HR Manager |
| Supporting actors | Payroll Manager (payroll calendars); Owner (company settings) |
| Preconditions | Company exists |
| Main success scenario | 1. Create branches, divisions, departments, units with managers and cost centres. 2. Define grades and positions. 3. Define working-day patterns. 4. Enter or import the year’s public holidays from the official announcement. 5. Payroll Manager generates payroll calendar periods. |
| Alternative scenarios | Future-dated reorganisation; department closure after reassignment |
| Exception scenarios | Hierarchy cycle; closing a unit with employees; missing holiday calendar |
| Postconditions | Structure and calendars effective |
| Related requirements | FR-ORG-001 to FR-ORG-013 |
| Business rules | BR-ORG-001, BR-ORG-002, BR-ATT-002 |
| Acceptance criteria | AT-ORG-01, AT-ORG-02, AT-ORG-03 |

### UC-04 Create and maintain an employee record

| Element | Description |
| --- | --- |
| Primary actor | HR Officer |
| Supporting actors | HR Manager (approve); employee (self-service updates) |
| Preconditions | Organisation and ID scheme configured |
| Main success scenario | As WF-01; later changes recorded as effective-dated assignments or versioned changes; documents uploaded with classification. |
| Alternative scenarios | Import; rehire; employee-initiated contact update |
| Exception scenarios | Duplicate ID; duplicate person; disabled optional field in import |
| Postconditions | Record complete; history preserved |
| Related requirements | FR-EMP-001 to FR-EMP-015, FR-DOC-001 to FR-DOC-008, FR-BEN-003, FR-IMP-001 |
| Business rules | BR-EMP-001, BR-EMP-003, BR-EMP-004, BR-SEC-001, BR-SEC-003 |
| Acceptance criteria | AT-EMP-01, AT-EMP-02, AT-EMP-03, AT-EMP-04 |

### UC-05 Recruit and hire a candidate

| Element | Description |
| --- | --- |
| Primary actor | HR Manager (recruiter) |
| Supporting actors | Department Manager, interviewers, HR Director |
| Preconditions | Recruitment module enabled |
| Main success scenario | As WF-02. |
| Alternative scenarios | Withdrawal; rejection; internal candidate |
| Exception scenarios | Unapproved requisition; offer above range |
| Postconditions | Employee in Onboarding; applicants closed; retention scheduled |
| Related requirements | FR-REC-001 to FR-REC-014 |
| Business rules | BR-REC-001, BR-REC-002 |
| Acceptance criteria | AT-REC-01, AT-REC-02, AT-REC-03 |

### UC-06 Onboard a new employee

| Element | Description |
| --- | --- |
| Primary actor | HR Officer |
| Supporting actors | System Administrator, line manager, employee |
| Preconditions | Employee in Onboarding |
| Main success scenario | As WF-03. |
| Alternative scenarios | Start date change; rehire template |
| Exception scenarios | Overdue tasks; missing documents |
| Postconditions | Checklist closed; status Probation or Active |
| Related requirements | FR-ONB-001 to FR-ONB-005, FR-ONB-013 |
| Business rules | BR-CON-003 |
| Acceptance criteria | AT-ONB-01 |

### UC-07 Manage an employment contract

| Element | Description |
| --- | --- |
| Primary actor | HR Officer |
| Supporting actors | HR Manager, HR Director (approve); employee (acknowledge) |
| Preconditions | Employee exists |
| Main success scenario | Create contract from template; approve; generate document; upload signed copy; amendments and renewals per WF-04. |
| Alternative scenarios | Renewal; conversion to open-ended; retroactive amendment |
| Exception scenarios | Overlap; probation beyond maximum; fixed-term limit warning |
| Postconditions | Approved contract version effective; salary assignment linked |
| Related requirements | FR-CON-001 to FR-CON-012 |
| Business rules | BR-CON-001, BR-CON-002, BR-CON-003 |
| Acceptance criteria | AT-CON-01, AT-CON-02, AT-CON-03 |

### UC-08 Record and correct attendance

| Element | Description |
| --- | --- |
| Primary actor | Employee (record, request correction); Line Manager (approve) |
| Supporting actors | Devices; HR Officer |
| Preconditions | Schedule assigned |
| Main success scenario | As WF-05 and WF-06; managers approve attendance for the period before cut-off. |
| Alternative scenarios | Manual entry; file import; locked period adjustments |
| Exception scenarios | Duplicate events; missing punch; unmapped device user |
| Postconditions | Approved daily records for payroll |
| Related requirements | FR-ATT-001 to FR-ATT-015, FR-ESS-003 |
| Business rules | BR-ATT-001, BR-ATT-003, BR-ATT-004, BR-ATT-005, BR-ATT-006 |
| Acceptance criteria | AT-ATT-01, AT-ATT-02, AT-ATT-03, AT-ATT-04 |

### UC-09 Plan and publish shifts

| Element | Description |
| --- | --- |
| Primary actor | Department Manager |
| Supporting actors | Employees; HR Officer |
| Preconditions | Shift templates exist |
| Main success scenario | 1. Select team and period. 2. Apply pattern or assign shifts. 3. System validates overlaps, rest and weekly rest. 4. Publish roster; employees notified. |
| Alternative scenarios | Shift swap; change after publication with notification |
| Exception scenarios | Overlap; conflict with approved leave; locked period |
| Postconditions | Published roster version |
| Related requirements | FR-SHF-001 to FR-SHF-013 |
| Business rules | BR-ATT-004 |
| Acceptance criteria | AT-SHF-01, AT-SHF-02, AT-SHF-03 |

### UC-10 Request and approve leave

| Element | Description |
| --- | --- |
| Primary actor | Employee; Line Manager |
| Supporting actors | HR Officer |
| Preconditions | Leave policy assigned |
| Main success scenario | As WF-07. |
| Alternative scenarios | Cancellation; HR on behalf; escalation |
| Exception scenarios | Insufficient balance; overlap; missing documentation |
| Postconditions | Balance and attendance updated |
| Related requirements | FR-LEV-001 to FR-LEV-015, FR-ESS-002 |
| Business rules | BR-LEV-001 to BR-LEV-005 |
| Acceptance criteria | AT-LEV-01, AT-LEV-02, AT-LEV-03, AT-LEV-04 |

### UC-11 Request and approve overtime

| Element | Description |
| --- | --- |
| Primary actor | Employee; Line Manager |
| Supporting actors | HR (caps) |
| Preconditions | Active overtime rules |
| Main success scenario | As WF-08. |
| Alternative scenarios | Late approval; ineligible category |
| Exception scenarios | Self-approval; above cap; inactive rule |
| Postconditions | Payroll-eligible hours |
| Related requirements | FR-OVT-001 to FR-OVT-011 |
| Business rules | BR-OVT-001 to BR-OVT-004 |
| Acceptance criteria | AT-OVT-01, AT-OVT-02, AT-OVT-03 |

### UC-12 Change an employee’s salary

| Element | Description |
| --- | --- |
| Primary actor | HR Manager |
| Supporting actors | Payroll Manager; HR Director or Owner |
| Preconditions | Salary assignment exists |
| Main success scenario | As WF-09. |
| Alternative scenarios | Mass change; retroactive change |
| Exception scenarios | Out-of-range; pending conflicting change; self-approval |
| Postconditions | New salary version; payroll impact queued |
| Related requirements | FR-SAL-001 to FR-SAL-012 |
| Business rules | BR-SAL-001, BR-PAY-001, BR-PAY-016, BR-PAY-017 |
| Acceptance criteria | AT-SAL-01, AT-SAL-02, AT-SAL-03 |

### UC-13 Configure payroll components and statutory rules

| Element | Description |
| --- | --- |
| Primary actor | Payroll Manager |
| Supporting actors | External adviser (verification); second approver |
| Preconditions | Verification items available for statutory rules |
| Main success scenario | 1. Create or change a component, formula or statutory rule as a draft version. 2. Run simulation and attached test cases. 3. Record verification reference (statutory). 4. Second user approves. 5. Version activated from effective date. |
| Alternative scenarios | Rule expiry; future-dated version |
| Exception scenarios | Circular formula; overlapping versions; activation without verification |
| Postconditions | Active versions used by future runs only |
| Related requirements | FR-PCF-001 to FR-PCF-013, FR-STA-001 to FR-STA-013 |
| Business rules | BR-PAY-002, BR-STA-001, BR-STA-002, BR-STA-003 |
| Acceptance criteria | AT-PCF-01, AT-PCF-02, AT-PCF-03, AT-STA-01, AT-STA-02, AT-STA-03 |

### UC-14 Run, review and approve payroll

| Element | Description |
| --- | --- |
| Primary actor | Payroll Officer (prepare); Payroll Manager (review, finalize) |
| Supporting actors | Approvers |
| Preconditions | Period open; inputs approved |
| Main success scenario | As WF-10, WF-11 and WF-12. |
| Alternative scenarios | Recalculation; rejection; off-cycle run |
| Exception scenarios | Duplicate run; blocking exceptions; Stale run; SoD violation |
| Postconditions | Finalized, reconciled run |
| Related requirements | FR-PAY-001 to FR-PAY-016, FR-CAL-001 to FR-CAL-016 |
| Business rules | BR-PAY-003 to BR-PAY-014 |
| Acceptance criteria | AT-PAY-01 to AT-PAY-05, AT-CAL-01 to AT-CAL-04 |

### UC-15 Generate and access payslips

| Element | Description |
| --- | --- |
| Primary actor | System (generate); Employee (access) |
| Supporting actors | Payroll Officer |
| Preconditions | Run Finalized |
| Main success scenario | As WF-13; employee signs in, opens Payslips, downloads PDF. |
| Alternative scenarios | Email notification; reissue |
| Exception scenarios | Access to another employee’s payslip; render failure |
| Postconditions | Access logged |
| Related requirements | FR-PSL-001 to FR-PSL-011, FR-ESS-005 |
| Business rules | BR-PSL-001, BR-PSL-002 |
| Acceptance criteria | AT-PSL-01, AT-PSL-02, AT-PSL-03 |

### UC-16 Prepare and reconcile payroll payments

| Element | Description |
| --- | --- |
| Primary actor | Payroll Officer; Finance Officer |
| Supporting actors | Payroll Manager (approve); bank |
| Preconditions | Run Finalized |
| Main success scenario | As WF-14 and WF-15; reconciliation shows zero difference. |
| Alternative scenarios | Cash payments; holds; partial payments |
| Exception scenarios | Bank rejection; unmatched status rows; duplicate inclusion |
| Postconditions | Run Paid or Partially Paid with explained outstanding items |
| Related requirements | FR-PPM-001 to FR-PPM-013 |
| Business rules | BR-PPM-001 to BR-PPM-004 |
| Acceptance criteria | AT-PPM-01, AT-PPM-02, AT-PPM-03 |

### UC-17 Correct finalized payroll

| Element | Description |
| --- | --- |
| Primary actor | Payroll Manager |
| Supporting actors | Payroll Officer; approvers |
| Preconditions | Finalized run |
| Main success scenario | As WF-16. |
| Alternative scenarios | Supplemental or reversal run |
| Exception scenarios | Attempt to edit finalized run (rejected) |
| Postconditions | Linked correction; original unchanged |
| Related requirements | FR-PAY-012, FR-PAY-013, FR-CAL-010, FR-CAL-015 |
| Business rules | BR-PAY-005, BR-PAY-006, BR-PAY-017 |
| Acceptance criteria | AT-PAY-03, AT-CON-03 |

### UC-18 Process a resignation or termination

| Element | Description |
| --- | --- |
| Primary actor | HR Officer (resignation); HR Manager (termination) |
| Supporting actors | Employee, manager, Payroll, System Administrator |
| Preconditions | Employee active or on probation |
| Main success scenario | As WF-17 or WF-18. |
| Alternative scenarios | Withdrawal; immediate access revocation |
| Exception scenarios | Open offboarding items block final pay |
| Postconditions | Final status; access ended; history retained |
| Related requirements | FR-ONB-006 to FR-ONB-012, FR-LCY-001 to FR-LCY-010 |
| Business rules | BR-LCY-001, BR-LCY-002, BR-EMP-002 |
| Acceptance criteria | AT-ONB-02, AT-ONB-03, AT-LCY-01, AT-LCY-02 |

### UC-19 Manage an advance or loan

| Element | Description |
| --- | --- |
| Primary actor | Employee (request); Payroll Officer (administer) |
| Supporting actors | Approvers; Finance |
| Preconditions | Policy configured |
| Main success scenario | Request → approval → authorisation → disbursement → schedule → payroll deductions → closure. |
| Alternative scenarios | Early repayment; deferral |
| Exception scenarios | Missing authorisation; insufficient net pay |
| Postconditions | Balance reconciled |
| Related requirements | FR-LON-001 to FR-LON-010 |
| Business rules | BR-LON-001, BR-LON-002, BR-PAY-012 |
| Acceptance criteria | AT-LON-01, AT-LON-02 |

### UC-20 Generate and export reports

| Element | Description |
| --- | --- |
| Primary actor | Managers, Payroll Manager, Auditor |
| Supporting actors | — |
| Preconditions | Report permissions |
| Main success scenario | As WF-20; period closing reports as WF-19. |
| Alternative scenarios | Scheduled reports; background export |
| Exception scenarios | Insufficient permission; reconciliation failure |
| Postconditions | Export logged |
| Related requirements | FR-RPT-001 to FR-RPT-011, FR-IMP-013 |
| Business rules | BR-RPT-001, BR-RPT-002 |
| Acceptance criteria | AT-RPT-01, AT-RPT-02, AT-RPT-03 |

### UC-21 Conduct a performance review

| Element | Description |
| --- | --- |
| Primary actor | Line Manager |
| Supporting actors | Employee; HR Manager; HR Director |
| Preconditions | Cycle open |
| Main success scenario | Objectives set → self-assessment → manager evaluation → approval → acknowledgement → development plan. |
| Alternative scenarios | Manager change mid-cycle |
| Exception scenarios | Rating outside scale; deadline missed |
| Postconditions | Review completed and confidential |
| Related requirements | FR-PRF-001 to FR-PRF-010 |
| Business rules | BR-SEC-001 |
| Acceptance criteria | AT-PRF-01, AT-PRF-02 |

### UC-22 Manage training and certifications

| Element | Description |
| --- | --- |
| Primary actor | HR Officer |
| Supporting actors | Line Manager; employee |
| Preconditions | Training module enabled |
| Main success scenario | Course and session set up → enrolment → attendance and completion → certification recorded → expiry reminders. |
| Alternative scenarios | Employee-requested external training |
| Exception scenarios | Session full; certification expired |
| Postconditions | Training history updated |
| Related requirements | FR-TRN-001 to FR-TRN-008 |
| Business rules | BR-DOC-001 |
| Acceptance criteria | AT-TRN-01 |

# 11. Database Design

## 11.1 Design Principles

- PostgreSQL 16, normalised to third normal form for transactional data; reporting uses views and materialised views.

- Keys: UUID primary keys (uuid generated by gen_random_uuid()); human-readable codes (employee ID, contract number, run number) are separate unique columns.

- Money and rates: NUMERIC(18,2) for authoritative amounts (KHR stored with zero fractional part when the currency has no minor unit), NUMERIC(18,6) for rates, quantities and intermediate values; never real/double precision. Every amount has a currency column or inherits it from its parent.

- Time: date for business dates (work date, effective dates, periods); timestamptz for events (stored UTC, displayed in Asia/Phnom_Penh); durations in integer minutes.

- Effective dating: history-bearing tables use effective_from date NOT NULL and effective_to date NULL (open-ended) with exclusion constraints (btree_gist) that prevent overlaps.

- Versioning: configuration and rules use *_versions tables with status (Draft, Approved, Active, Superseded, Retired); used or active versions are immutable.

- Isolation: every business table has company_id; branch-scoped tables have branch_id. Row-level security policies are an optional second line of defence (Section 11.11).

- Audit columns: created_at, created_by, updated_at, updated_by, row_version (optimistic locking) on mutable tables; append-only tables have no update columns.

- Soft delete only for records created in error and never used (voided_at, void_reason); no hard deletes of HR or payroll history.

- Sensitive fields (bank account numbers, identification numbers) stored as application-encrypted bytea plus a non-reversible search hash and a masked display value.

## 11.2 Table Catalogue

| Domain | Tables | Business meaning |
| --- | --- | --- |
| Organisation | companies, branches, divisions, departments, org_units, positions, job_grades, cost_centers, work_locations, work_schedules, schedule_patterns, shifts, holiday_calendars, public_holidays, payroll_calendars | Structure and calendars |
| Identity and permissions | users, roles, permissions, user_roles, role_permissions, user_scopes (generalises user_branch_access), user_sessions, mfa_factors, access_reviews, audit_logs | Accounts, RBAC, audit |
| Employee records | employees, employee_contacts, employee_emergency_contacts, employee_assignments, employee_cost_allocations, employee_status_history, employee_employment_history (view over assignments and status), employee_bank_accounts, employee_qualifications, employee_experience, employee_skills, employee_requests | Person and employment data |
| Contracts | contract_templates, employment_contracts, contract_versions, contract_amendments | Contract terms with versions |
| Documents | document_types, employee_documents, document_versions, document_access_logs | Files and metadata |
| Recruitment | job_requisitions, job_vacancies, recruitment_stages, applicants, job_applications, interviews, interview_feedback, job_offers | Hiring |
| Onboarding / offboarding | checklist_templates, checklist_template_tasks, employee_checklists, employee_checklist_tasks, separations, exit_interviews, asset_assignments, policy_acknowledgements | Joiner and leaver processes |
| Attendance | attendance_devices, device_employee_mappings, attendance_events, attendance_records, attendance_corrections, attendance_approvals, shift_assignments, shift_swap_requests, roster_publications | Time capture and daily records |
| Overtime | overtime_categories, overtime_rule_versions, overtime_requests, overtime_records, overtime_approvals | Overtime quantities and approvals |
| Leave | leave_types, leave_policies, leave_policy_versions, employee_leave_policies, leave_balances, leave_transactions, leave_requests, leave_approvals | Leave entitlement and usage |
| Payroll configuration | payroll_frequencies, salary_components, salary_component_versions, payroll_formulas, rounding_rules, salary_structures, salary_structure_components, employee_salary_assignments, employee_salary_assignment_lines, salary_change_requests, gl_mappings | Components and salary |
| Payroll processing | payroll_periods, payroll_runs, payroll_run_employees, payroll_input_snapshots, payroll_items, payroll_item_traces, payroll_deductions (view of deduction items), payroll_exceptions, payroll_approvals, payroll_adjustments | Runs and results |
| Statutory configuration | payroll_rules, payroll_rule_versions, payroll_rule_brackets, payroll_rule_tests, tax_configurations, contribution_configurations, statutory_filings | Tax and contribution rules |
| Payslips and payments | payslip_templates, payslips, payslip_versions, payroll_payment_batches, payroll_payments, payroll_payment_events, bank_file_formats | Documents and money movement |
| Benefits and loans | benefit_types, benefit_plans, employee_benefits, employee_loans, employee_loan_schedules, employee_loan_repayments, loan_authorisations | Benefits and employee loans |
| Performance and training | performance_cycles, performance_forms, performance_reviews, performance_goals, performance_ratings, development_plans, training_providers, training_courses, training_sessions, employee_training_records, certifications | Development |
| Notifications, import, system | notifications, notification_rules, notification_templates, notification_deliveries, import_batches, import_rows, import_errors, export_logs, report_jobs, document_sequences, system_settings, idempotency_keys | Platform services |

## 11.3 Entity Relationship Diagrams

The model is shown in eight diagrams for readability. Only key attributes are shown.

### 11.3.1 Organisation and Employee

Figure 26. Organisation and Employee

### 11.3.2 Identity and Access

Figure 27. Identity and Access

### 11.3.3 Contracts, Documents, Recruitment and Lifecycle

Figure 28. Contracts, Documents, Recruitment and Lifecycle

### 11.3.4 Schedules and Attendance

Figure 29. Schedules and Attendance

### 11.3.5 Overtime and Leave

Figure 30. Overtime and Leave

### 11.3.6 Payroll Configuration and Salary

Figure 31. Payroll Configuration and Salary

### 11.3.7 Payroll Runs and Results

Figure 32. Payroll Runs and Results

### 11.3.8 Payslips, Payments, Loans and Benefits

Figure 33. Payslips, Payments, Loans and Benefits

## 11.4 Data Dictionary (Important Tables)

Common columns (id uuid PK DEFAULT gen_random_uuid(), company_id uuid NOT NULL FK companies, created_at timestamptz NOT NULL DEFAULT now(), created_by uuid FK users, updated_at, updated_by, row_version int NOT NULL DEFAULT 1) are omitted unless relevant.

employees — one row per person employed (rehires add employment periods via status history and assignments).

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| employee_code | varchar(20) | No | generated | UNIQUE (company_id, employee_code) | Employee ID (BR-EMP-001) |
| legal_name_en | varchar(200) | No | — | — | Legal name in English |
| legal_name_km | varchar(200) | Yes | — | — | Khmer name (Unicode) |
| preferred_name | varchar(100) | Yes | — | — | Display name |
| gender | varchar(20) | Yes | — | enabled per setting | Only if purpose recorded (BR-EMP-003) |
| date_of_birth | date | Yes | — | CHECK < hire_date | Only if enabled |
| employment_type | varchar(30) | No | — | CHECK in list | Permanent, fixed-term, probationary, part-time, temporary, intern, casual/hourly |
| employee_category_id | uuid | Yes | — | FK employee_categories | Used by leave, overtime, payroll eligibility |
| hire_date | date | No | — | — | First day of current employment period |
| original_hire_date | date | No | = hire_date | — | Service start for seniority (rehire policy) |
| probation_end_date | date | Yes | — | CHECK ≥ hire_date | Probation end |
| status | varchar(20) | No | ‘ONBOARDING’ | CHECK in states | Current employment status (derived from status history) |
| work_email | citext | Yes | — | UNIQUE (company_id, work_email) | Work contact |
| photo_document_id | uuid | Yes | — | FK employee_documents | Photo if enabled |
| preferred_language | char(2) | No | ‘en’ | CHECK in (‘en’,‘km’) | UI and documents |
| person_key | uuid | No | gen_random_uuid() | — | Links rehires of the same person |
| voided_at, void_reason | timestamptz, text | Yes | — | — | Created-in-error only |

employee_assignments — effective-dated organisational assignment.

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| employee_id | uuid | No | — | FK employees | Employee |
| branch_id, department_id, org_unit_id | uuid | No/No/Yes | — | FKs | Placement |
| position_id, job_grade_id | uuid | No/Yes | — | FKs | Job |
| manager_employee_id | uuid | Yes | — | FK employees | Reporting manager |
| work_location_id | uuid | Yes | — | FK | Location |
| payroll_calendar_id | uuid | No | — | FK payroll_calendars | Payroll grouping |
| is_primary | boolean | No | true | EXCLUDE overlap where is_primary | One primary per date (BR-EMP-004) |
| effective_from | date | No | — | — | Start |
| effective_to | date | Yes | — | CHECK ≥ effective_from | End (null = open) |
| change_reason | varchar(50) | No | — | — | Hire, transfer, promotion, correction |

employee_bank_accounts — Restricted.

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| employee_id | uuid | No | — | FK | Owner |
| bank_code | varchar(20) | No | — | FK banks | Bank |
| account_name | varchar(200) | No | — | — | Name on account |
| account_number_enc | bytea | No | — | — | Encrypted number (BR-SEC-003) |
| account_number_hash | bytea | No | — | INDEX | Duplicate detection without decryption |
| account_number_masked | varchar(20) | No | — | — | e.g., ****4821 |
| currency | char(3) | No | — | CHECK in (‘USD’,‘KHR’) | Account currency |
| split_type, split_value | varchar(10), numeric(18,6) | Yes | — | — | Percentage or amount when several accounts |
| status | varchar(20) | No | ‘PENDING’ | CHECK | Pending approval, Active, Inactive |
| approved_by, approved_at | uuid, timestamptz | Yes | — | — | Approval (≠ created_by) |
| effective_from, effective_to | date | No/Yes | — | — | Validity |

contract_versions

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| contract_id | uuid | No | — | FK employment_contracts | Contract |
| version_no | int | No | — | UNIQUE (contract_id, version_no) | Sequence |
| contract_type | varchar(30) | No | — | — | Fixed-term, open-ended, etc. |
| start_date, end_date | date | No/Yes | — | CHECK end ≥ start | Term |
| probation_end_date | date | Yes | — | — | Probation |
| weekly_hours | numeric(6,2) | Yes | — | — | Contracted hours |
| position_id | uuid | No | — | FK | Position |
| salary_terms | jsonb | No | — | validated schema | Summary of agreed salary components (authoritative values in employee_salary_assignments) |
| effective_from | date | No | — | EXCLUDE overlap per employment | Version effective date |
| status | varchar(20) | No | ‘DRAFT’ | CHECK | Draft, Submitted, Approved, Superseded, Cancelled |
| approved_by, approved_at | uuid, timestamptz | Yes | — | — | Approval |

attendance_events — append-only, partitioned by month on event_time.

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| employee_id | uuid | Yes | — | FK | Null while quarantined |
| event_type | varchar(12) | No | — | CHECK IN, OUT, BREAK_START, BREAK_END | Event |
| event_time | timestamptz | No | — | — | Moment of event (UTC) |
| source | varchar(20) | No | — | CHECK | MANUAL, ESS, DEVICE, IMPORT, API |
| source_event_id | varchar(100) | Yes | — | UNIQUE (company_id, source, device_id, source_event_id) | Idempotency (BR-ATT-003) |
| device_id | uuid | Yes | — | FK attendance_devices | Device |
| status | varchar(15) | No | ‘VALID’ | CHECK | VALID, DUPLICATE, QUARANTINED, REJECTED |
| entered_by, reason | uuid, text | Yes | — | required if MANUAL | Manual entry |

attendance_records — versioned daily record.

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| employee_id | uuid | No | — | FK | Employee |
| work_date | date | No | — | — | Start date of shift (BR-ATT-004) |
| version_no | int | No | 1 | UNIQUE (employee_id, work_date, version_no) | Version |
| is_current | boolean | No | true | UNIQUE (employee_id, work_date) WHERE is_current | One current version |
| shift_assignment_id | uuid | Yes | — | FK | Expected schedule |
| scheduled_minutes, worked_minutes, break_minutes, late_minutes, early_leave_minutes, overtime_candidate_minutes, night_minutes | int | No | 0 | CHECK ≥ 0 | Calculated values |
| status | varchar(15) | No | — | CHECK | PRESENT, ABSENT, LEAVE, HOLIDAY, REST, INCOMPLETE |
| correction_id | uuid | Yes | — | FK attendance_corrections | Correction that produced this version |
| approved_for_payroll_by, approved_at | uuid, timestamptz | Yes | — | — | Manager approval |
| locked_period_id | uuid | Yes | — | FK payroll_periods | Lock after cut-off (BR-ATT-006) |

leave_transactions — append-only ledger; leave_balances is a maintained summary.

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| employee_id, leave_type_id | uuid | No | — | FKs | Whose balance |
| leave_year | int | No | — | — | Leave year |
| txn_type | varchar(15) | No | — | CHECK | OPENING, ACCRUAL, TAKEN, CANCEL, ADJUST, CARRY_IN, EXPIRY, ENCASH |
| quantity | numeric(9,3) | No | — | sign per type | Days or hours (+/−) |
| policy_version_id | uuid | No | — | FK | Policy version applied (BR-LEV-001) |
| leave_request_id | uuid | Yes | — | FK | Source request |
| reason | text | Yes | — | required for ADJUST | Explanation |

salary_component_versions

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| component_id | uuid | No | — | FK salary_components | Component (code, type, names) |
| version_no | int | No | — | UNIQUE (component_id, version_no) | Version |
| calc_method | varchar(20) | No | — | CHECK | FIXED, RATE_X_BASE, HOURS_X_RATE, FORMULA, INPUT, PERCENT_OF |
| formula | text | Yes | — | parsed on save | Restricted expression |
| proration_method | varchar(15) | No | ‘NONE’ | CHECK | NONE, CALENDAR_DAYS, WORKING_DAYS, DAYS_30 |
| statutory_bases | jsonb | No | ‘{}’ | — | Inclusion flags per statutory base (verified values) |
| rounding_rule_id | uuid | Yes | — | FK | Rounding |
| effective_from, effective_to | date | No/Yes | — | EXCLUDE overlap per component | Validity |
| status | varchar(15) | No | ‘DRAFT’ | CHECK | Draft, Approved, Active, Superseded, Retired |
| approved_by | uuid | Yes | — | ≠ created_by | Second-person approval |

employee_salary_assignment_lines

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| assignment_id | uuid | No | — | FK employee_salary_assignments | Version header (employee, effective dates, status, approver) |
| component_id | uuid | No | — | FK | Component |
| amount | numeric(18,2) | Yes | — | — | Fixed amount |
| rate | numeric(18,6) | Yes | — | — | Hourly/daily rate or percentage |
| currency | char(3) | No | — | — | Currency |
| CHECK | — | — | — | amount IS NOT NULL OR rate IS NOT NULL | Value required |

payroll_runs

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| run_number | varchar(30) | No | sequence | UNIQUE (company_id, run_number) | e.g., PR-2027-05-01 |
| payroll_period_id | uuid | No | — | FK | Period |
| scope_key | varchar(100) | No | — | partial UNIQUE (BR-PAY-008) | Canonical scope (calendar + optional branch) |
| run_type | varchar(15) | No | ‘REGULAR’ | CHECK | REGULAR, OFF_CYCLE, SUPPLEMENTAL, ADJUSTMENT, REVERSAL |
| status | varchar(20) | No | ‘DRAFT’ | CHECK | Lifecycle (Section 6.14) |
| payment_status | varchar(20) | No | ‘NOT_STARTED’ | CHECK | NOT_STARTED, PAYMENT_PENDING, PARTIALLY_PAID, PAID |
| is_stale | boolean | No | false | — | Inputs changed after calculation |
| total_gross, total_deductions, total_employer_contrib, total_net | numeric(18,2) | Yes | — | — | Run totals (per currency in payroll_run_totals when multi-currency) |
| calculated_at, calculated_by, submitted_by, finalized_by, finalized_at | timestamptz / uuid | Yes | — | — | Accountability |
| results_hash | bytea | Yes | — | set at finalization | SHA-256 of canonical results |
| reverses_run_id | uuid | Yes | — | FK payroll_runs | For reversal runs |
| idempotency_key | varchar(100) | Yes | — | UNIQUE (company_id, idempotency_key) | Duplicate request protection |

payroll_run_employees

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| run_id, employee_id | uuid | No | — | UNIQUE (run_id, employee_id) | One result per employee per run |
| snapshot_id | uuid | No | — | FK payroll_input_snapshots | Inputs used (BR-PAY-014) |
| currency | char(3) | No | — | — | Payroll currency |
| gross_pay, total_deductions, employer_contributions, net_pay | numeric(18,2) | No | 0 | CHECK net_pay = gross_pay − total_deductions (BR-PAY-004) | Results |
| paid_days, unpaid_days | numeric(6,2) | No | 0 | — | Information |
| exchange_rate, exchange_rate_source | numeric(18,6), varchar(50) | Yes | — | — | Conversion used |
| engine_version | varchar(20) | No | — | — | Calculation engine release |
| status | varchar(15) | No | ‘CALCULATED’ | CHECK | CALCULATED, EXCEPTION, EXCLUDED, FINALIZED |

payroll_items

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| run_employee_id | uuid | No | — | FK | Result |
| component_version_id | uuid | Yes | — | FK | Component version used |
| rule_version_id | uuid | Yes | — | FK payroll_rule_versions | Statutory rule version used |
| item_type | varchar(20) | No | — | CHECK | EARNING, DEDUCTION, EMPLOYER_CONTRIB, INFO, ADJUSTMENT_EARNING, ADJUSTMENT_DEDUCTION |
| quantity, rate | numeric(18,6) | Yes | — | — | e.g., hours, days, rate |
| amount | numeric(18,2) | No | — | — | Rounded amount |
| unrounded_amount | numeric(18,6) | No | — | — | Before rounding |
| currency | char(3) | No | — | — | — |
| origin_period_id | uuid | Yes | — | FK | For adjustments and retro items |
| origin_run_id | uuid | Yes | — | FK | Original run corrected |
| display_order, label_en, label_km | int, text, text | No | — | — | Payslip presentation snapshot |

payroll_rule_versions

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| rule_id | uuid | No | — | FK payroll_rules (code, jurisdiction, type) | Rule |
| version_no | int | No | — | UNIQUE (rule_id, version_no) | Version |
| employee_category_filter | jsonb | No | ‘{}’ | — | Applicable categories |
| basis_definition | jsonb | No | — | — | Base components, exemptions |
| method | varchar(20) | No | — | CHECK | FLAT, BRACKETS, FIXED, FORMULA |
| rate | numeric(18,6) | Yes | — | — | Flat rate |
| min_base, max_base | numeric(18,2) | Yes | — | — | Floors and ceilings |
| calc_currency | char(3) | Yes | — | — | Currency of calculation (V-01) |
| effective_from, expires_on | date | No/Yes | — | EXCLUDE overlap per rule and category | Validity |
| status | varchar(15) | No | ‘DRAFT’ | CHECK | Draft, Verified, Approved, Active, Superseded, Expired |
| verification_reference | text | Yes | — | required for Approved | Source, adviser, date (BR-STA-002) |
| approved_by | uuid | Yes | — | ≠ created_by | Second person |

payroll_payments

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| batch_id | uuid | No | — | FK | Batch |
| run_employee_id | uuid | No | — | FK | Net pay being settled |
| bank_account_id | uuid | Yes | — | FK | Destination (null for cash) |
| method | varchar(15) | No | — | CHECK | BANK_TRANSFER, CASH, OTHER |
| amount | numeric(18,2) | No | — | CHECK > 0 | Amount |
| status | varchar(15) | No | ‘PENDING’ | CHECK | Pending, Exported, Sent, Paid, Failed, Cancelled, Reissued |
| reference, value_date | varchar(100), date | Yes | — | — | Bank reference |
| failure_reason | text | Yes | — | — | Reason |
| reissue_of_payment_id | uuid | Yes | — | FK | Link to failed payment (BR-PPM-003) |
| UNIQUE | — | — | — | (run_employee_id) WHERE status IN active statuses | One active payment per net pay share (BR-PPM-002) |

audit_logs — append-only, partitioned by month.

| Column | Type | Null | Default | Key / constraint | Business meaning |
| --- | --- | --- | --- | --- | --- |
| occurred_at | timestamptz | No | now() | — | Time |
| actor_user_id | uuid | Yes | — | — | User (null for system) |
| action | varchar(80) | No | — | — | e.g., payroll.finalized |
| entity_type, entity_id | varchar(50), uuid | No | — | INDEX | Target |
| before_data, after_data | jsonb | Yes | — | sensitive fields masked | Changes |
| ip_address, user_agent, correlation_id | inet, text, uuid | Yes | — | — | Context |
| prev_hash, row_hash | bytea | No | — | — | Hash chain (BR-AUD-002) |

## 11.5 Representative DDL (Core Tables)

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE EXTENSION IF NOT EXISTS citext;

CREATE TABLE employees (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id          uuid NOT NULL REFERENCES companies(id),
  employee_code       varchar(20) NOT NULL,
  person_key          uuid NOT NULL DEFAULT gen_random_uuid(),
  legal_name_en       varchar(200) NOT NULL,
  legal_name_km       varchar(200),
  preferred_name      varchar(100),
  gender              varchar(20),
  date_of_birth       date,
  employment_type     varchar(30) NOT NULL CHECK (employment_type IN
                      ('PERMANENT','FIXED_TERM','PROBATIONARY','PART_TIME','TEMPORARY','INTERN','CASUAL')),
  employee_category_id uuid REFERENCES employee_categories(id),
  hire_date           date NOT NULL,
  original_hire_date  date NOT NULL,
  probation_end_date  date,
  status              varchar(20) NOT NULL DEFAULT 'ONBOARDING' CHECK (status IN
                      ('ONBOARDING','PROBATION','ACTIVE','ON_LEAVE','SUSPENDED','RESIGNED',
                       'TERMINATED','RETIRED','CONTRACT_EXPIRED')),
  work_email          citext,
  preferred_language  char(2) NOT NULL DEFAULT 'en' CHECK (preferred_language IN ('en','km')),
  voided_at           timestamptz,
  void_reason         text,
  created_at          timestamptz NOT NULL DEFAULT now(),
  created_by          uuid REFERENCES users(id),
  updated_at          timestamptz,
  updated_by          uuid REFERENCES users(id),
  row_version         int NOT NULL DEFAULT 1,
  CONSTRAINT uq_employee_code UNIQUE (company_id, employee_code),
  CONSTRAINT uq_work_email UNIQUE (company_id, work_email),
  CONSTRAINT ck_probation CHECK (probation_end_date IS NULL OR probation_end_date >= hire_date),
  CONSTRAINT ck_dob CHECK (date_of_birth IS NULL OR date_of_birth < hire_date)
);
CREATE INDEX ix_employees_name_trgm ON employees USING gin (legal_name_en gin_trgm_ops);

CREATE TABLE employee_assignments (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id          uuid NOT NULL REFERENCES companies(id),
  employee_id         uuid NOT NULL REFERENCES employees(id),
  branch_id           uuid NOT NULL REFERENCES branches(id),
  department_id       uuid NOT NULL REFERENCES departments(id),
  position_id         uuid NOT NULL REFERENCES positions(id),
  job_grade_id        uuid REFERENCES job_grades(id),
  manager_employee_id uuid REFERENCES employees(id),
  payroll_calendar_id uuid NOT NULL REFERENCES payroll_calendars(id),
  is_primary          boolean NOT NULL DEFAULT true,
  effective_from      date NOT NULL,
  effective_to        date,
  change_reason       varchar(50) NOT NULL,
  created_at          timestamptz NOT NULL DEFAULT now(),
  created_by          uuid REFERENCES users(id),
  CONSTRAINT ck_assign_dates CHECK (effective_to IS NULL OR effective_to >= effective_from),
  CONSTRAINT ex_one_primary EXCLUDE USING gist (
      employee_id WITH =,
      daterange(effective_from, COALESCE(effective_to, 'infinity'::date), '[]') WITH &&)
      WHERE (is_primary)
);

CREATE TABLE salary_components (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id    uuid NOT NULL REFERENCES companies(id),
  code          varchar(30) NOT NULL,
  name_en       varchar(100) NOT NULL,
  name_km       varchar(100),
  component_type varchar(20) NOT NULL CHECK (component_type IN
                 ('EARNING','DEDUCTION','EMPLOYER_CONTRIB','BENEFIT','INFO')),
  CONSTRAINT uq_component_code UNIQUE (company_id, code)
);

CREATE TABLE employee_salary_assignments (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id      uuid NOT NULL REFERENCES companies(id),
  employee_id     uuid NOT NULL REFERENCES employees(id),
  salary_structure_id uuid REFERENCES salary_structures(id),
  currency        char(3) NOT NULL CHECK (currency IN ('USD','KHR')),
  effective_from  date NOT NULL,
  effective_to    date,
  status          varchar(15) NOT NULL DEFAULT 'DRAFT'
                  CHECK (status IN ('DRAFT','SUBMITTED','APPROVED','SUPERSEDED','CANCELLED')),
  change_reason   varchar(100) NOT NULL,
  requested_by    uuid NOT NULL REFERENCES users(id),
  approved_by     uuid REFERENCES users(id),
  approved_at     timestamptz,
  CONSTRAINT ck_sal_dates CHECK (effective_to IS NULL OR effective_to >= effective_from),
  CONSTRAINT ck_sal_sod CHECK (approved_by IS NULL OR approved_by <> requested_by),
  CONSTRAINT ex_sal_overlap EXCLUDE USING gist (
      employee_id WITH =,
      daterange(effective_from, COALESCE(effective_to, 'infinity'::date), '[]') WITH &&)
      WHERE (status = 'APPROVED')
);

CREATE TABLE payroll_periods (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id          uuid NOT NULL REFERENCES companies(id),
  payroll_calendar_id uuid NOT NULL REFERENCES payroll_calendars(id),
  period_code         varchar(20) NOT NULL,            -- e.g. 2027-05
  start_date          date NOT NULL,
  end_date            date NOT NULL,
  cutoff_date         date NOT NULL,
  payment_date        date NOT NULL,
  status              varchar(10) NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN','CLOSED')),
  CONSTRAINT uq_period UNIQUE (payroll_calendar_id, period_code),
  CONSTRAINT ck_period CHECK (end_date >= start_date),
  CONSTRAINT ex_period_overlap EXCLUDE USING gist (
      payroll_calendar_id WITH =, daterange(start_date, end_date, '[]') WITH &&)
);

CREATE TABLE payroll_runs (
  id                 uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id         uuid NOT NULL REFERENCES companies(id),
  run_number         varchar(30) NOT NULL,
  payroll_period_id  uuid NOT NULL REFERENCES payroll_periods(id),
  scope_key          varchar(100) NOT NULL,
  run_type           varchar(15) NOT NULL DEFAULT 'REGULAR' CHECK (run_type IN
                     ('REGULAR','OFF_CYCLE','SUPPLEMENTAL','ADJUSTMENT','REVERSAL')),
  status             varchar(20) NOT NULL DEFAULT 'DRAFT' CHECK (status IN
                     ('DRAFT','CALCULATING','CALCULATED','UNDER_REVIEW','SUBMITTED','APPROVED',
                      'FINALIZED','CANCELLED','REVERSED')),
  payment_status     varchar(20) NOT NULL DEFAULT 'NOT_STARTED' CHECK (payment_status IN
                     ('NOT_STARTED','PAYMENT_PENDING','PARTIALLY_PAID','PAID')),
  is_stale           boolean NOT NULL DEFAULT false,
  reason             text,
  total_gross        numeric(18,2),
  total_deductions   numeric(18,2),
  total_employer_contrib numeric(18,2),
  total_net          numeric(18,2),
  prepared_by        uuid NOT NULL REFERENCES users(id),
  submitted_by       uuid REFERENCES users(id),
  finalized_by       uuid REFERENCES users(id),
  finalized_at       timestamptz,
  results_hash       bytea,
  reverses_run_id    uuid REFERENCES payroll_runs(id),
  idempotency_key    varchar(100),
  created_at         timestamptz NOT NULL DEFAULT now(),
  row_version        int NOT NULL DEFAULT 1,
  CONSTRAINT uq_run_number UNIQUE (company_id, run_number),
  CONSTRAINT uq_run_idem UNIQUE (company_id, idempotency_key),
  CONSTRAINT ck_finalizer_sod CHECK (finalized_by IS NULL OR finalized_by <> prepared_by),
  CONSTRAINT ck_offcycle_reason CHECK (run_type = 'REGULAR' OR reason IS NOT NULL)
);
-- BR-PAY-008: one live regular run per period and scope
CREATE UNIQUE INDEX uq_regular_run_per_scope ON payroll_runs (company_id, payroll_period_id, scope_key)
  WHERE run_type = 'REGULAR' AND status NOT IN ('CANCELLED','REVERSED');

CREATE TABLE payroll_run_employees (
  id                     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  run_id                 uuid NOT NULL REFERENCES payroll_runs(id),
  employee_id            uuid NOT NULL REFERENCES employees(id),
  snapshot_id            uuid NOT NULL REFERENCES payroll_input_snapshots(id),
  currency               char(3) NOT NULL,
  gross_pay              numeric(18,2) NOT NULL DEFAULT 0,
  total_deductions       numeric(18,2) NOT NULL DEFAULT 0,
  employer_contributions numeric(18,2) NOT NULL DEFAULT 0,
  net_pay                numeric(18,2) NOT NULL DEFAULT 0,
  exchange_rate          numeric(18,6),
  exchange_rate_source   varchar(50),
  engine_version         varchar(20) NOT NULL,
  status                 varchar(15) NOT NULL DEFAULT 'CALCULATED',
  CONSTRAINT uq_run_employee UNIQUE (run_id, employee_id),
  CONSTRAINT ck_net CHECK (net_pay = gross_pay - total_deductions),
  CONSTRAINT ck_net_nonneg CHECK (status <> 'FINALIZED' OR net_pay >= 0)
);

CREATE TABLE payroll_items (
  id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  run_employee_id       uuid NOT NULL REFERENCES payroll_run_employees(id),
  component_version_id  uuid REFERENCES salary_component_versions(id),
  rule_version_id       uuid REFERENCES payroll_rule_versions(id),
  item_type             varchar(25) NOT NULL CHECK (item_type IN ('EARNING','DEDUCTION',
                        'EMPLOYER_CONTRIB','INFO','ADJUSTMENT_EARNING','ADJUSTMENT_DEDUCTION')),
  quantity              numeric(18,6),
  rate                  numeric(18,6),
  unrounded_amount      numeric(18,6) NOT NULL,
  amount                numeric(18,2) NOT NULL,
  currency              char(3) NOT NULL,
  origin_period_id      uuid REFERENCES payroll_periods(id),
  origin_run_id         uuid REFERENCES payroll_runs(id),
  display_order         int NOT NULL,
  label_en              varchar(100) NOT NULL,
  label_km              varchar(100),
  CONSTRAINT ck_item_source CHECK (component_version_id IS NOT NULL OR rule_version_id IS NOT NULL)
);
CREATE INDEX ix_items_run_employee ON payroll_items (run_employee_id);

-- Protection of finalized payroll (BR-PAY-005): reject changes to results of finalized runs
CREATE FUNCTION trg_protect_finalized_items() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE v_status text;
BEGIN
  SELECT r.status INTO v_status
    FROM payroll_run_employees e JOIN payroll_runs r ON r.id = e.run_id
   WHERE e.id = COALESCE(OLD.run_employee_id, NEW.run_employee_id);
  IF v_status IN ('FINALIZED','REVERSED') THEN
    RAISE EXCEPTION 'RUN_FINALIZED: payroll items of a finalized run cannot be changed'
      USING ERRCODE = 'P0001';
  END IF;
  RETURN COALESCE(NEW, OLD);
END $$;
CREATE TRIGGER protect_finalized_items BEFORE INSERT OR UPDATE OR DELETE ON payroll_items
  FOR EACH ROW EXECUTE FUNCTION trg_protect_finalized_items();

-- On payroll_runs, after finalization only payment_status may change
CREATE FUNCTION trg_protect_finalized_run() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'DELETE' THEN
    RAISE EXCEPTION 'RUN_DELETE_NOT_ALLOWED' USING ERRCODE = 'P0001';
  END IF;
  IF OLD.status IN ('FINALIZED','REVERSED') AND (
       NEW.total_gross IS DISTINCT FROM OLD.total_gross OR
       NEW.total_deductions IS DISTINCT FROM OLD.total_deductions OR
       NEW.total_net IS DISTINCT FROM OLD.total_net OR
       NEW.results_hash IS DISTINCT FROM OLD.results_hash OR
       NEW.finalized_by IS DISTINCT FROM OLD.finalized_by OR
       NEW.payroll_period_id IS DISTINCT FROM OLD.payroll_period_id OR
       (NEW.status IS DISTINCT FROM OLD.status AND NOT (OLD.status = 'FINALIZED' AND NEW.status = 'REVERSED'))
     ) THEN
    RAISE EXCEPTION 'RUN_FINALIZED: only payment status may change' USING ERRCODE = 'P0001';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER protect_finalized_run BEFORE UPDATE OR DELETE ON payroll_runs
  FOR EACH ROW EXECUTE FUNCTION trg_protect_finalized_run();

CREATE TABLE payroll_rule_versions (
  id                     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  rule_id                uuid NOT NULL REFERENCES payroll_rules(id),
  version_no             int NOT NULL,
  employee_category_key  varchar(50) NOT NULL DEFAULT 'ALL',
  basis_definition       jsonb NOT NULL,
  method                 varchar(20) NOT NULL CHECK (method IN ('FLAT','BRACKETS','FIXED','FORMULA')),
  rate                   numeric(18,6),
  formula                text,
  min_base               numeric(18,2),
  max_base               numeric(18,2),
  calc_currency          char(3),
  rounding_rule_id       uuid REFERENCES rounding_rules(id),
  effective_from         date NOT NULL,
  expires_on             date,
  status                 varchar(15) NOT NULL DEFAULT 'DRAFT' CHECK (status IN
                         ('DRAFT','VERIFIED','APPROVED','ACTIVE','SUPERSEDED','EXPIRED')),
  verification_reference text,
  created_by             uuid NOT NULL REFERENCES users(id),
  approved_by            uuid REFERENCES users(id),
  CONSTRAINT uq_rule_version UNIQUE (rule_id, version_no),
  CONSTRAINT ck_rule_verified CHECK (status IN ('DRAFT') OR verification_reference IS NOT NULL),
  CONSTRAINT ck_rule_sod CHECK (approved_by IS NULL OR approved_by <> created_by),
  CONSTRAINT ex_rule_overlap EXCLUDE USING gist (
      rule_id WITH =, employee_category_key WITH =,
      daterange(effective_from, COALESCE(expires_on, 'infinity'::date), '[]') WITH &&)
      WHERE (status IN ('APPROVED','ACTIVE'))
);

CREATE TABLE payroll_payments (
  id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  batch_id              uuid NOT NULL REFERENCES payroll_payment_batches(id),
  run_employee_id       uuid NOT NULL REFERENCES payroll_run_employees(id),
  bank_account_id       uuid REFERENCES employee_bank_accounts(id),
  method                varchar(15) NOT NULL CHECK (method IN ('BANK_TRANSFER','CASH','OTHER')),
  amount                numeric(18,2) NOT NULL CHECK (amount > 0),
  currency              char(3) NOT NULL,
  status                varchar(15) NOT NULL DEFAULT 'PENDING' CHECK (status IN
                        ('PENDING','EXPORTED','SENT','PAID','FAILED','CANCELLED','REISSUED')),
  reference             varchar(100),
  value_date            date,
  failure_reason        text,
  reissue_of_payment_id uuid REFERENCES payroll_payments(id),
  split_seq             smallint NOT NULL DEFAULT 1
);
-- BR-PPM-002: a net-pay share can be in only one live payment
CREATE UNIQUE INDEX uq_live_payment ON payroll_payments (run_employee_id, split_seq)
  WHERE status IN ('PENDING','EXPORTED','SENT','PAID');

CREATE TABLE audit_logs (
  id              bigint GENERATED ALWAYS AS IDENTITY,
  company_id      uuid NOT NULL,
  occurred_at     timestamptz NOT NULL DEFAULT now(),
  actor_user_id   uuid,
  action          varchar(80) NOT NULL,
  entity_type     varchar(50) NOT NULL,
  entity_id       uuid,
  before_data     jsonb,
  after_data      jsonb,
  ip_address      inet,
  correlation_id  uuid,
  prev_hash       bytea NOT NULL,
  row_hash        bytea NOT NULL,
  PRIMARY KEY (id, occurred_at)
) PARTITION BY RANGE (occurred_at);
-- Application role has INSERT and SELECT only on audit_logs
REVOKE UPDATE, DELETE, TRUNCATE ON audit_logs FROM hrms_app;

The DDL is representative: tables referenced but not shown (companies, branches, users, payroll_input_snapshots and others) follow the same conventions. Trigger logic is illustrative and will be finalised with the database designer.

## 11.6 History and Effective Dating

| Data | History mechanism | Query pattern |
| --- | --- | --- |
| Organisation assignment | effective-dated rows, exclusion constraint | WHERE daterange(effective_from, coalesce(effective_to,'infinity'), '[]') @> :date |
| Status | employee_status_history (effective_date, from, to, reason) | Latest row ≤ date |
| Contract | contract_versions | Approved version effective on date |
| Salary | employee_salary_assignments (+ lines) with status APPROVED | Approved version(s) overlapping the period, split per day |
| Configuration and rules | *_versions tables with status | Active version effective on the work date or period |
| Attendance | attendance_records versions with is_current | Current version; previous via version_no |
| Leave | leave_transactions ledger | Sum by employee, type, year |
| Personal and contact fields | audit_logs before/after values | Audit history view per employee |

## 11.7 Reproducibility of Payroll Results

A payroll result is reproducible because: (1) the input snapshot stores the resolved inputs per employee (assignment segments, salary lines per day segment, attendance totals, approved overtime by category, leave days by pay treatment, one-off inputs, loan instalments, exchange rate); (2) every item stores the component or rule version ID and the unrounded and rounded amounts; (3) the engine version is stored; (4) the engine is deterministic (fixed evaluation order, Decimal context, no current-date dependencies — the period dates are inputs); (5) a nightly verification job re-runs a sample of finalized employees in verification mode and compares results and the results_hash (NFR-ACC-004). Calculation traces (payroll_item_traces) store formula text, variable values and intermediate results.

## 11.8 Protection of Finalized Payroll

| Layer | Control |
| --- | --- |
| API | State-transition endpoints only; services reject changes when status is Finalized (BR-PAY-005) |
| Database constraints | ck_net, ck_net_nonneg, ck_finalizer_sod; unique regular run index |
| Triggers | Block insert/update/delete on items and results of finalized runs; on runs, only payment status changes |
| Database roles | The application role cannot disable triggers; schema changes only by a migration role used in CI/CD; no interactive production access without break-glass procedure and audit |
| Content hash | SHA-256 of canonical JSON of employee results stored at finalization and verified daily |
| Audit | payroll.finalized event with hash; any break-glass access logged and reviewed |

## 11.9 Integrity Rules: Database versus Application

| Rule | Database | Application (transactional service) |
| --- | --- | --- |
| Unique employee ID (BR-EMP-001) | UNIQUE constraint | Generation under advisory lock; friendly error |
| One primary assignment per date (BR-EMP-004) | EXCLUDE constraint | Closing previous assignment in the same transaction |
| Contract overlap (BR-CON-001) | EXCLUDE constraint | Validation with message |
| Salary history (BR-SAL-001) | EXCLUDE on approved versions; SoD CHECK; immutability trigger on approved rows | Approval workflow; closing previous version |
| No duplicate regular run (BR-PAY-008) | Partial unique index | Idempotency key handling; 409 response |
| Net = gross − deductions (BR-PAY-004) | CHECK | Engine computes totals from items |
| Finalized immutability (BR-PAY-005) | Triggers; role privileges | Status checks; transition endpoints |
| Approvals before finalization (BR-PAY-007) | CHECK finalizer ≠ preparer | Approval chain evaluation |
| Totals reconcile (BR-PAY-010) | — | Reconciliation in finalize transaction |
| Effective rule versions (BR-STA-001) | EXCLUDE overlap; verified CHECK | Version resolution; exceptions |
| Attendance duplicates (BR-ATT-003) | UNIQUE source event | Window-based detection |
| Leave balance (BR-LEV-001) | Ledger table append-only (no UPDATE grant) | Balance check under row lock on leave_balances |
| Payment uniqueness (BR-PPM-002) | Partial unique index | Batch preparation logic |
| Audit append-only (BR-AUD-001/002) | REVOKE UPDATE/DELETE; hash chain | Audit written in same transaction |

Multi-step operations — finalization, leave approval with balance update, salary approval closing the previous version, payment status import — run in single database transactions with row locks (SELECT … FOR UPDATE) on the run, balance or assignment rows concerned.

## 11.10 Indexing

| Table | Index | Purpose |
| --- | --- | --- |
| employees | (company_id, status); GIN trigram on names (EN, KM) | Directory and search |
| employee_assignments | (employee_id, effective_from); (department_id) WHERE effective_to IS NULL | Current and historical lookups; manager scope |
| attendance_events | (employee_id, event_time) per partition | Daily processing |
| attendance_records | (employee_id, work_date) WHERE is_current; (locked_period_id) | Payroll input, reports |
| leave_transactions | (employee_id, leave_type_id, leave_year) | Balances |
| payroll_run_employees | (employee_id, run_id) | Employee payroll history |
| payroll_items | (run_employee_id); (component_version_id) | Payslips, component reports |
| payroll_payments | (batch_id, status) | Reconciliation |
| audit_logs | (entity_type, entity_id, occurred_at); (actor_user_id, occurred_at) | Audit trail queries |

## 11.11 Company and Branch Isolation

Every query is filtered by company_id from the authenticated context and by the user’s data scope (branches, departments, reporting line). Scope filters are applied in a shared repository layer, never in controllers alone. Optional PostgreSQL row-level security (SET app.company_id per transaction, policies on business tables) provides defence in depth when additional companies are added (Phase 6). Cross-company reports are available only to users with explicit multi-company scope.

## 11.12 Retention and Archiving

Retention periods per data category (employee records after separation, payroll records, attendance raw events, applicant data, audit logs, documents) are configuration items (D-18) that must reflect legal record-keeping requirements (V-10). Attendance events older than the configured online period are moved to archive partitions; payroll and audit data are kept online for at least the configured period. Anonymisation replaces personal identifiers while keeping aggregated payroll totals for statutory and financial history.

## 11.13 Migrations

Alembic migrations are versioned in the repository, reviewed, tested against a production-like copy (masked data) in CI, and applied by the deployment pipeline with a backup taken immediately before. Data migrations that touch payroll history are prohibited except through documented, approved procedures with before/after reconciliation.

# 12. System Architecture

## 12.1 Approach

Recommended: a modular monolith. One FastAPI backend application deployed as an API process and one or more worker processes from the same codebase, one PostgreSQL database, a Next.js frontend, and S3-compatible object storage for files. Module boundaries are enforced in code (separate packages, service interfaces, no cross-module table writes, import-linter rules). This keeps payroll transactions simple (one database, ACID transactions) and operations affordable for the target organisations. There is no strong reason for microservices at the expected scale (NFR-SCL-001); Section 12.11 lists conditions that would justify extracting a service later.

## 12.2 Technology Stack and Supporting Components

| Layer / concern | Recommended technology | Responsibility |
| --- | --- | --- |
| Frontend | Next.js (App Router), React, TypeScript, Tailwind CSS, shadcn/ui | Web UI for back office and self-service; server components for initial page loads; no payroll or permission logic |
| Forms and validation | React Hook Form, Zod (schemas generated from OpenAPI where possible) | Client-side validation for usability only; server validation is authoritative |
| Tables and charts | TanStack Table; Recharts (or Apache ECharts) | Data grids with server-side pagination; dashboard charts |
| Internationalisation | next-intl (UI); ICU message format; Babel (backend) | English and Khmer labels, dates and numbers |
| API client | openapi-typescript generated types; fetch wrapper with CSRF and retry for idempotent calls | Typed REST calls |
| Backend API | Python 3.12, FastAPI, Pydantic v2, Uvicorn/Gunicorn | REST API, validation, authorisation, transactions |
| ORM and migrations | SQLAlchemy 2.0, Alembic | Data access, migrations |
| Database | PostgreSQL 16 (pgcrypto, btree_gist, pg_trgm, citext) | System of record |
| Authentication | In-application auth module: argon2-cffi, PyJWT (short-lived access tokens), opaque rotating refresh tokens stored hashed, pyotp for TOTP MFA. Alternative: Keycloak or another OIDC provider if single sign-on is required (D-19) | Identity, sessions, MFA |
| Authorisation | Application RBAC module with permission catalogue, data-scope resolver and policy checks in service layer | Permissions and scopes on every request |
| Background jobs | Procrastinate (PostgreSQL-based task queue) — recommended because jobs are enqueued in the same transaction as data changes; alternative Celery + Redis at larger scale | Payroll calculation, payslip rendering, imports, exports, notifications, attendance processing |
| Scheduled tasks | Procrastinate periodic tasks (cron syntax), with single-run locks | Daily attendance processing, leave accrual, reminders, retention, audit hash verification, nightly reproducibility checks |
| PDF generation | WeasyPrint (HTML/CSS → PDF via Pango/HarfBuzz for Khmer shaping) with embedded Noto Sans Khmer / Noto Serif Khmer fonts; Jinja2 templates | Payslips, contracts, letters, PDF reports |
| Excel and CSV | XlsxWriter (export), openpyxl (import); Python csv with UTF-8 BOM | Exports and imports |
| Email | Transactional email provider via SMTP or API (e.g., Amazon SES, Mailgun, or local provider), Jinja2 templates; SPF/DKIM/DMARC | Notifications (no salary amounts in email bodies) |
| Document storage | S3-compatible object storage (AWS S3, or MinIO when self-hosted) with server-side encryption, versioning, private buckets; ClamAV for malware scanning | HR documents, payslips, generated files |
| Field encryption | Envelope encryption with keys in a KMS or secret manager (AWS KMS, HashiCorp Vault) | Bank and identification numbers |
| Audit logging | Audit service writing to audit_logs (append-only, hash-chained) in the same transaction | Accountability |
| Monitoring and logging | OpenTelemetry instrumentation; Prometheus + Grafana (or a managed APM); Sentry for errors; structured JSON logs to Loki/CloudWatch | Health, performance, alerts |
| Backups | pgBackRest or WAL-G (continuous WAL archiving + daily full) to encrypted off-site storage; object storage versioning and replication | RPO/RTO targets (Section 7.9) |
| Deployment and CI/CD | Docker images; GitHub Actions (or GitLab CI) with lint, type-check, tests, SAST, dependency scan, migrations test; Terraform for infrastructure; blue-green or rolling deploy | Repeatable releases |
| Hosting | Managed cloud (e.g., a regional AWS/Azure/GCP region close to Cambodia) or a local data centre; decision D-20 considering data-residency (V-10) | Runtime environment |

## 12.3 High-Level Architecture

Figure 34. High-Level Architecture

## 12.4 Module Responsibilities

| Backend module | Responsibilities | Owns tables (examples) |
| --- | --- | --- |
| Authentication | Login, sessions, MFA, password reset, account lifecycle | users, user_sessions, mfa_factors |
| Authorization (part of Authentication) | Roles, permissions, scopes, approval of grants, access reviews | roles, permissions, user_roles, user_scopes |
| Organization Management | Company, branches, departments, positions, grades, cost centres, calendars | companies … payroll_calendars |
| Employee Management | Employee records, assignments, contracts, lifecycle, bank accounts, onboarding/offboarding | employees, employee_assignments, contracts, separations |
| Recruitment | Requisitions, vacancies, applicants, interviews, offers | job_* , applicants, interviews |
| Attendance | Events, daily records, corrections, devices, overtime records | attendance_, overtime_ |
| Shift Management | Shifts, schedules, assignments, swaps, rosters | shifts, shift_assignments |
| Leave Management | Types, policies, balances, requests, accruals | leave_* |
| Payroll | Configuration, salary, runs, calculation engine, statutory rules, payslips, payments, loans | salary_, payroll_, payslips, employee_loans |
| Benefits | Benefit plans and enrolments | benefit_*, employee_benefits |
| Performance | Cycles, reviews, goals | performance_* |
| Training | Courses, sessions, certifications | training_*, certifications |
| Document Management | Upload, storage, access control, versions, retention | employee_documents, document_versions |
| Reporting | Report definitions, generation jobs, exports | report_jobs, export_logs |
| Notifications | Rules, templates, delivery | notifications, notification_* |
| Audit Logging | Audit write API, hash chain, verification, audit queries | audit_logs |
| System Configuration | Settings, feature flags, sequences, imports | system_settings, document_sequences, import_* |

Modules call each other only through service interfaces (e.g., Payroll calls LeaveService.get_period_leave(employee, period)); cross-module reads for reporting use read-only views.

## 12.5 Request Flow

Figure 35. Request Flow

## 12.6 Payroll Processing Flow

Figure 36. Payroll Processing Flow

If a chunk fails, the job marks the run Draft and deletes results of that calculation attempt (allowed because the run is not finalized); the attempt and error are logged and the job can be retried.

## 12.7 Authentication and Authorization Flow

Figure 37. Authentication and Authorization Flow

Authorisation decisions combine: permission (role grants), data scope (company, branch, department, reporting line, own), record state (e.g., run status) and separation-of-duties checks. Field filtering removes Confidential/Restricted fields the caller may not see.

## 12.8 Report Generation Flow

Figure 38. Report Generation Flow

## 12.9 Frontend–Backend Communication

The frontend calls the FastAPI REST API under /api/v1 over HTTPS. Browser calls use the access token in memory and the refresh token in an HttpOnly cookie; state-changing calls include a CSRF token header. Server components fetch data on behalf of the signed-in user with the same token. Types are generated from the OpenAPI document. The frontend never calculates payroll, balances or permissions; it only displays what the API returns (FR-AUTH-013, BR-PAY-004).

## 12.10 Environments

| Environment | Purpose | Data |
| --- | --- | --- |
| Development | Developer work | Synthetic |
| Test / CI | Automated tests | Synthetic, payroll test fixtures |
| Staging (UAT) | User acceptance, parallel payroll runs | Masked copy of production or synthetic (NFR-PRV-009) |
| Production | Live use | Real |

Parallel runs (old process versus HRMS) for at least two payroll periods are recommended before go-live (Section 20).

## 12.11 When to Add Services

Extract a separate service only if: payroll calculation for very large employers exceeds worker capacity on the shared database (then a calculation service reading snapshots), attendance ingestion from many devices requires independent scaling (ingestion service with queue), or a multi-tenant SaaS model is adopted (tenant routing, per-tenant databases). Until then, scaling is achieved with more API and worker replicas and a read replica for reporting.

# 13. API Specification

All endpoints are proposed and may be refined during design; the FastAPI-generated OpenAPI document becomes the contract. Payroll calculations, permission checks and state transitions are performed only in the backend.

## 13.1 Conventions

| Topic | Specification |
| --- | --- |
| Authentication | Bearer access token (15 min) issued at login; refresh through rotating HttpOnly cookie; device connectors use per-device API credentials with HMAC request signing |
| Authorization | Permission per endpoint plus data scope (company, branch, department, reporting line, own) and record state; out-of-scope IDs return 404 (no existence disclosure); Restricted fields removed unless permitted |
| Versioning | URI versioning /api/v1; additive changes within a version; breaking changes in /api/v2 with a deprecation period |
| Idempotency | Idempotency-Key header required on: create payroll run, calculate, submit, approve, reject, finalize, create adjustments, create payment batch, export bank file, import commit, payment status import, device event ingestion. Same key + same body → stored response; same key + different body → 409 IDEMPOTENCY_KEY_REUSED; in progress → 409 REQUEST_IN_PROGRESS |
| State transitions | High-risk changes use explicit action endpoints (/submit, /approve, /finalize, /activate, /status-changes); status, totals, balances and approval fields are read-only in PATCH bodies (422 READ_ONLY_FIELD) |
| Concurrency | If-Match: <row_version> on PATCH of mutable records; stale → 409 VERSION_CONFLICT |
| Validation errors | 422 with details[] of {field, code, message}; messages in the user’s language (EN/KM) |
| Standard error | {"error": {"code": "…", "message": "…", "details": [], "correlation_id": "…"}} |
| Pagination | Cursor pagination (limit ≤ 200, cursor); response {"items": [], "next_cursor": "…"}; offset allowed for small lists |
| Filtering and sorting | Query parameters such as department_id, branch_id, status, date_from, date_to, q, sort=-created_at (whitelisted fields only) |
| Money | Decimal strings with currency ({"amount": "660.00", "currency": "USD"}); clients never submit calculated amounts |
| Dates | ISO 8601; dates as YYYY-MM-DD; timestamps UTC with offset |
| Transaction boundaries | One command = one database transaction including audit rows and job enqueueing; long operations return 202 with job resource |
| Rate limiting | Per user, IP and credential (NFR-SEC-008); 429 with Retry-After |
| Audit logging | All commands on HR and payroll records, restricted reads and exports write audit events |
| OpenAPI | /api/v1/openapi.json; Swagger UI only in non-production or behind authentication |

| HTTP | Typical error codes |
| --- | --- |
| 400 | MALFORMED_REQUEST |
| 401 | NOT_AUTHENTICATED, SESSION_EXPIRED, MFA_REQUIRED, ACCOUNT_LOCKED, ACCOUNT_DEACTIVATED |
| 403 | FORBIDDEN, SOD_VIOLATION, APPROVAL_REQUIRED |
| 404 | NOT_FOUND (also out-of-scope) |
| 409 | INVALID_STATE_TRANSITION, DUPLICATE_PAYROLL_RUN, RUN_FINALIZED, RUN_STALE, PERIOD_LOCKED, PERIOD_FINALIZED, VERSION_CONFLICT, IDEMPOTENCY_KEY_REUSED, REQUEST_IN_PROGRESS, CONTRACT_OVERLAP, SHIFT_OVERLAP |
| 422 | VALIDATION_ERROR, DUPLICATE_EMPLOYEE_ID, INSUFFICIENT_LEAVE_BALANCE, BLOCKING_EXCEPTIONS, RULE_NOT_ACTIVE, VERIFICATION_REQUIRED, OVERLAPPING_VERSION, CIRCULAR_REFERENCE, READ_ONLY_FIELD, INVALID_FILE_TYPE |
| 429 | RATE_LIMITED |
| 500 | INTERNAL_ERROR (with correlation ID; no stack trace) |

## 13.2 Endpoint Catalogue

| Method | URL | Purpose | Request parameters | Request body | Response | Permission | Validation | Possible errors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| POST | /api/v1/auth/login | Sign in | — | username or email, password | access token or mfa challenge, user summary | Public | Lockout; rate limit | 401, 429 |
| POST | /api/v1/auth/mfa/verify | Complete MFA | — | challenge_id, code | access token | Challenge | TOTP window | 401, 429 |
| POST | /api/v1/auth/logout | Sign out | — | — | 204 | Authenticated | — | 401 |
| POST | /api/v1/auth/refresh | Refresh access token | refresh cookie | — | access token | Session | Rotation and reuse detection | 401 |
| POST | /api/v1/auth/password-reset | Request reset link | — | email | 202 (always) | Public | Rate limit | 429 |
| GET | /api/v1/me | Own profile, permissions, scopes | — | — | user, employee summary, permissions | Authenticated | — | 401 |
| GET | /api/v1/users | List users | q, status, role | — | page of users | user.view | Scope | 403 |
| POST | /api/v1/users | Create user linked to employee | — | employee_id, username, roles, scopes | user (status Invited) | user.manage | Unique; one per employee; no self-grant | 409, 422, 403 |
| POST | /api/v1/users/{id}/roles | Assign roles | — | role_id, scope, valid_to | grant (Active or Pending approval) | user.manage | Grant ≤ own permissions | 403 SOD_VIOLATION |
| POST | /api/v1/role-grants/{id}/approve | Approve restricted grant | — | comment | grant | access.approve | Approver ≠ requester | 403 |
| GET | /api/v1/roles | List roles and permissions | — | — | roles | role.view | — | 403 |
| POST | /api/v1/roles | Create custom role | — | code, name, permission codes | role | role.manage | Known permissions | 422 |
| GET | /api/v1/departments | Organisation units | parent_id, active_on | — | units | org.view | Scope | — |
| POST | /api/v1/departments | Create unit | — | code, names, parent_id, manager, cost_center, effective_from | unit | org.manage | No cycles | 422 HIERARCHY_CYCLE |
| GET | /api/v1/holiday-calendars/{id}/holidays | Holidays | year | — | holidays | org.view | — | 404 |
| POST | /api/v1/holiday-calendars/{id}/holidays | Add or import holidays | — | date, names, paid, source | holiday | org.manage | Unique date | 409 |
| GET | /api/v1/employees | Search employees | q, department_id, branch_id, status, cursor | — | page (fields by permission) | employee.view | Scope | 403 |
| POST | /api/v1/employees | Create employee | — | personal, employment, assignment | employee | employee.create | BR-EMP-001, required fields | 422 DUPLICATE_EMPLOYEE_ID |
| GET | /api/v1/employees/{employee_id} | Employee detail | expand | — | employee (scoped fields) | employee.view | Scope; field filter | 404 |
| PATCH | /api/v1/employees/{employee_id} | Update non-controlled fields | If-Match | changed fields | employee | employee.edit | Read-only fields rejected | 409, 422 |
| POST | /api/v1/employees/{employee_id}/assignments | New effective-dated assignment | — | unit, position, manager, effective_from, reason | assignment | employee.edit | BR-EMP-004 | 409 |
| POST | /api/v1/employees/{employee_id}/status-changes | Change employment status | — | to_status, effective_date, reason | status change (Pending or Applied) | employee.status | State machine | 409 INVALID_STATE_TRANSITION |
| GET | /api/v1/employees/{employee_id}/bank-accounts | Bank accounts | — | — | accounts (masked unless permitted) | employee.bank.view | Scope | 403 |
| POST | /api/v1/employees/{employee_id}/bank-accounts | Add/change bank account | — | bank, name, number, currency, split | account (Pending) | employee.bank.edit | Format; approval | 422 |
| POST | /api/v1/employees/{employee_id}/contracts | Create contract | — | type, dates, terms | contract version (Draft) | contract.manage | BR-CON-001 | 409 CONTRACT_OVERLAP |
| POST | /api/v1/contracts/{id}/amendments | Amend contract | — | changes, effective_from, reason | new version (Draft) | contract.manage | Effective date rules | 422 |
| POST | /api/v1/contracts/{id}/approve | Approve contract version | — | comment | version (Approved) | contract.approve | SoD | 403 |
| GET | /api/v1/employees/{employee_id}/documents | List documents | type | — | documents (by classification) | document.view | Classification | 403 |
| POST | /api/v1/employees/{employee_id}/documents | Upload document | — | multipart file, type, dates | document | document.upload | Type, size, malware | 422 INVALID_FILE_TYPE |
| GET | /api/v1/documents/{id}/download | Download | — | — | 302 to signed URL (5 min) | document.view | Classification | 404 |
| GET | /api/v1/attendance | List daily records | employee_id, date_from, date_to, status, department_id | — | records | attendance.view | Scope | 403 |
| POST | /api/v1/attendance | Manual attendance entry | — | employee_id, event_type, time, reason | event, recalculated record | attendance.manual_entry | Not future; active employee; period not locked | 409 PERIOD_LOCKED |
| POST | /api/v1/attendance/events/device | Device event ingestion | device signature | events[] with source_event_id | accepted/duplicate per event | Device credential | Duplicate detection | 401, 422 |
| POST | /api/v1/attendance/{record_id}/correction-requests | Request correction | — | corrected times, reason, attachment | correction (Pending) | attendance.correction.request | One pending per record | 409 |
| POST | /api/v1/attendance-corrections/{id}/approve | Approve correction | — | comment | new record version | attendance.correction.approve | SoD; period open | 403, 409 |
| POST | /api/v1/attendance/approvals | Approve attendance for period | — | employee_ids or team, period_id | approval summary | attendance.approve | Incomplete records listed | 422 |
| GET | /api/v1/shift-assignments | Roster | team, date_from, date_to | — | assignments | schedule.view | Scope | — |
| POST | /api/v1/shift-assignments | Assign shifts | — | employee, shift, dates | assignments | schedule.manage | No overlap; rest rules | 409 SHIFT_OVERLAP |
| POST | /api/v1/rosters/{id}/publish | Publish roster | — | — | publication | schedule.publish | — | 409 |
| GET | /api/v1/leave-requests | List leave requests | employee_id, status, date range | — | requests | leave.view | Scope | — |
| POST | /api/v1/leave-requests | Submit leave request | — | leave_type, start, end, half days, reason, attachment | request with duration and projected balance | leave.request (own) or leave.manage | Balance, overlap, eligibility | 422 INSUFFICIENT_LEAVE_BALANCE |
| POST | /api/v1/leave-requests/{request_id}/approve | Approve | — | comment | request, transaction | leave.approve | SoD; approver in chain | 403, 409 |
| POST | /api/v1/leave-requests/{request_id}/reject | Reject | — | reason (required) | request | leave.approve | — | 403, 409 |
| POST | /api/v1/leave-requests/{request_id}/cancel | Cancel | — | reason | request, reversal txn, adjustment proposal | leave.request or leave.manage | Period status | 409 |
| GET | /api/v1/leave-balances | Balances | employee_id, year | — | balances with transactions link | leave.view | Scope | — |
| POST | /api/v1/overtime-requests | Request overtime | — | date, hours, reason | request | overtime.request | — | 422 |
| POST | /api/v1/overtime-records/{id}/approve | Approve overtime | — | approved_minutes, comment | record | overtime.approve | ≤ recorded; SoD; caps | 403, 422 |
| GET | /api/v1/payroll/periods | List periods | calendar_id, year, status | — | periods | payroll.view | — | — |
| GET | /api/v1/payroll/components | Components and versions | type, status | — | components | payroll.config.view | — | — |
| POST | /api/v1/payroll/components/{id}/versions | Draft component version | — | method, formula, proration, bases, effective_from | version (Draft) | payroll.config.manage | Formula parse; circularity | 422 CIRCULAR_REFERENCE |
| POST | /api/v1/payroll/component-versions/{id}/approve | Approve and activate | — | comment | version (Active from date) | payroll.config.approve | Approver ≠ author | 403 |
| GET | /api/v1/payroll/statutory-rules | Rules and versions | type, status | — | rules | statutory.view | — | — |
| POST | /api/v1/payroll/statutory-rules/{id}/versions | Draft rule version | — | basis, method, brackets, dates, currency | version (Draft) | statutory.manage | No overlap | 422 OVERLAPPING_VERSION |
| POST | /api/v1/payroll/statutory-rule-versions/{id}/activate | Approve and activate | — | verification_reference, comment | version (Active) | statutory.rule.activate | Verification; tests pass; SoD | 422 VERIFICATION_REQUIRED, 403 |
| GET | /api/v1/employees/{employee_id}/salary-assignments | Salary history | — | — | versions with lines | employee.salary.view | Scope; logged | 403 |
| POST | /api/v1/salary-change-requests | Request salary change | — | employee, lines, effective_from, reason | request with impact preview | salary.request | Range; currency | 422 |
| POST | /api/v1/salary-change-requests/{id}/approve | Approve salary change | — | comment | assignment version | salary.approve | SoD; thresholds | 403 |
| POST | /api/v1/payroll/runs | Create payroll run | Idempotency-Key | period_id, scope, run_type, reason | run (Draft) | payroll.run.create | BR-PAY-008 | 409 DUPLICATE_PAYROLL_RUN |
| GET | /api/v1/payroll/runs/{run_id} | Run detail | include=totals,exceptions | — | run with totals, statuses, approvals | payroll.view | Scope | 404 |
| GET | /api/v1/payroll/runs/{run_id}/employees | Employee results | department_id, has_exception, cursor | — | results page | payroll.view | Scope | — |
| GET | /api/v1/payroll/runs/{run_id}/employees/{employee_id}/calculation | Calculation trace | — | — | items with formulas, inputs, versions | payroll.view | — | 404 |
| POST | /api/v1/payroll/runs/{run_id}/calculate | Calculate or recalculate | Idempotency-Key | employee_ids (optional) | 202 job | payroll.run.calculate | Status Draft/Calculated (BR-PAY-013) | 409 |
| POST | /api/v1/payroll/runs/{run_id}/submit | Submit for approval | Idempotency-Key | comment | run (Submitted) | payroll.run.submit | No blocking exceptions; not stale; reconciled | 422 BLOCKING_EXCEPTIONS, 409 RUN_STALE |
| POST | /api/v1/payroll/runs/{run_id}/approve | Approve (current level) | Idempotency-Key | comment | run with approval | payroll.run.approve | SoD; level | 403 SOD_VIOLATION |
| POST | /api/v1/payroll/runs/{run_id}/reject | Reject to Calculated | Idempotency-Key | reason | run | payroll.run.approve | — | 409 |
| POST | /api/v1/payroll/runs/{run_id}/finalize | Finalize | Idempotency-Key; re-auth token | — | run (Finalized, hash) | payroll.run.finalize | All approvals; totals; SoD | 409, 403 |
| POST | /api/v1/payroll/runs/{run_id}/adjustments | Create adjustments for a later run or supplemental run | Idempotency-Key | employee, component, amount or recalculation request, origin period, reason | adjustment(s) | payroll.adjust | Target run open; authorisation | 409 RUN_FINALIZED (if target finalized) |
| POST | /api/v1/payroll/runs/{run_id}/cancel | Cancel draft/calculated run | — | reason | run (Cancelled) | payroll.run.create | Status | 409 |
| POST | /api/v1/payroll/periods/{id}/close | Close period | — | comment | period (Closed) | payroll.period.close | No open runs | 409 |
| GET | /api/v1/payslips | List payslips | employee_id, period, run_id | — | payslips (own unless permitted) | payslip.view or own | Ownership | — |
| GET | /api/v1/payslips/{payslip_id} | Payslip detail | — | — | payslip data | payslip.view or own | Ownership | 404 |
| GET | /api/v1/payslips/{payslip_id}/download | Download PDF | — | — | 302 signed URL | payslip.view or own | Ownership; logged | 404 |
| POST | /api/v1/payslips/{payslip_id}/reissue | Reissue payslip | — | reason | new version | payslip.reissue | Approval | 403 |
| POST | /api/v1/payroll/payment-batches | Create payment batch | Idempotency-Key | run_id, method, bank, currency | batch with totals | payment.prepare | Finalized run; no double inclusion | 409 |
| POST | /api/v1/payroll/payment-batches/{id}/approve | Approve batch | — | comment | batch | payment.approve | SoD | 403 |
| POST | /api/v1/payroll/payment-batches/{id}/export | Export bank file | Idempotency-Key | format | file link, hash | payment.export | Approved batch | 409 |
| POST | /api/v1/payroll/payments/import | Import payment status | Idempotency-Key | file | preview/commit result | payment.record | Matching | 422 |
| PATCH | /api/v1/payroll/payments/{id} | Record payment result manually | If-Match | status, reference, value_date, failure_reason | payment | payment.record | Allowed transitions | 409 |
| GET | /api/v1/employee-loans | Loans | employee_id, status | — | loans | loan.view | Scope | — |
| POST | /api/v1/employee-loans | Request loan or advance | — | type, amount, instalments | loan (Pending) | loan.request | Policy limits | 422 |
| GET | /api/v1/reports/headcount | Headcount report | as_of, group_by, filters, format | — | report or file | report.hr | Scope | 403 |
| GET | /api/v1/reports/attendance | Attendance reports | report, date range, filters, format | — | report or file | report.attendance | Scope | 403 |
| GET | /api/v1/reports/leave | Leave reports | report, year, filters, format | — | report or file | report.leave | Scope | 403 |
| GET | /api/v1/reports/payroll | Payroll reports | report, period, run_ids, filters, format | — | report with header and reconciliation | report.payroll | Salary permission | 403 |
| POST | /api/v1/imports | Upload import file | — | type, file | batch (Validating) | import.{type} | Size, format | 422 |
| GET | /api/v1/imports/{batch_id}/preview | Preview validation | — | — | rows with errors and warnings | import.{type} | — | — |
| POST | /api/v1/imports/{batch_id}/commit | Commit import | Idempotency-Key | mode | result counts | import.{type} | No errors (or partial allowed) | 422, 409 PERIOD_FINALIZED |
| POST | /api/v1/imports/{batch_id}/rollback | Roll back import | — | reason | batch (Rolled Back) | import.{type} | No dependent records | 409 |
| GET | /api/v1/audit-logs | Audit trail | entity, actor, action, date range | — | entries | audit.log.view | — | 403 |
| GET | /api/v1/notifications | Own notifications | unread | — | notifications | Authenticated | — | — |

## 13.3 Representative Examples

Create a payroll run

POST /api/v1/payroll/runs
Idempotency-Key: 4f2a8c1e-77b1-4c38-9d2b-0d9d61e5a311

{"payroll_period_id": "0193…", "scope": {"payroll_calendar_id": "…", "branch_id": null}, "run_type": "REGULAR"}

{"id": "0194…", "run_number": "PR-2027-05-01", "status": "DRAFT", "payment_status": "NOT_STARTED",
 "period": {"code": "2027-05", "start_date": "2027-05-01", "end_date": "2027-05-31"},
 "eligible_employee_count": 118, "excluded": [{"employee_id": "…", "reason": "TERMINATED_BEFORE_PERIOD"}]}

Duplicate run attempt

{"error": {"code": "DUPLICATE_PAYROLL_RUN", "message": "A regular payroll run already exists for period 2027-05 and this scope.",
 "details": [{"existing_run_id": "0194…", "status": "CALCULATED"}], "correlation_id": "…"}}

Employee calculation trace (excerpt, illustrative amounts, fictitious rule)

{"employee_code": "E-00125", "currency": "USD", "gross_pay": "760.00", "total_deductions": "38.00", "net_pay": "722.00",
 "items": [
  {"code": "BASIC", "type": "EARNING", "amount": "660.00", "segments": [
     {"from": "2027-06-01", "to": "2027-06-15", "rate": "600.00", "days": 15, "basis_days": 30, "amount": "300.00"},
     {"from": "2027-06-16", "to": "2027-06-30", "rate": "720.00", "days": 15, "basis_days": 30, "amount": "360.00"}],
   "component_version": "BASIC v1"},
  {"code": "TRANSPORT", "type": "EARNING", "amount": "100.00", "component_version": "TRANSPORT v2"},
  {"code": "ILL-FLAT-01", "type": "DEDUCTION", "amount": "38.00", "rule_version": "ILL-FLAT-01 v1 (fictitious, 5 % flat)",
   "base": "760.00"}]}

Submit with blocking exceptions

{"error": {"code": "BLOCKING_EXCEPTIONS", "message": "3 blocking exceptions must be resolved before submission.",
 "details": [{"employee_code": "E-00311", "code": "MISSING_BANK_ACCOUNT"},
             {"employee_code": "E-00402", "code": "NEGATIVE_NET_PAY"},
             {"employee_code": "E-00419", "code": "INCOMPLETE_ATTENDANCE"}], "correlation_id": "…"}}

## 13.4 Backend Enforcement

Clients send identifiers, dates, requested values and comments only. The backend resolves effective data, calculates durations, balances, overtime, payroll results, totals and statuses; validates permissions, scopes, separation of duties and record states; and changes status only through action endpoints. Attempts to send read-only fields (e.g., status, net_pay, balance, approved_by) are rejected with 422 READ_ONLY_FIELD and logged.

# 14. User Interface Requirements

## 14.1 Design Principles

- Professional HR dashboard layout built with shadcn/ui and Tailwind CSS: collapsible left sidebar, top bar (company/branch switcher where permitted, search, language EN/ខ្មែរ, notifications, profile), content area with page header, breadcrumbs and primary actions.

- Consistent components: data tables (TanStack Table) with server-side pagination, column visibility and saved filters; forms (React Hook Form + Zod) with inline validation; dialogs for confirmations; side sheets for quick views; toasts for success; status badges with text (not colour alone).

- Sensitive data: salary and bank values hidden by default behind a “Show” control that is available only with permission and logged; Restricted documents shown with a lock icon.

- High-risk actions (submit, approve, finalize, activate rule, export bank file) require confirmation dialogs summarising the effect; finalization requires re-authentication.

- States: every screen defines loading (skeletons), empty (explanation and next action), error (message with correlation ID and retry) and success (toast plus updated status).

- Responsive: self-service and approvals usable at 360 px width; payroll configuration and review optimised for desktop.

- Khmer typography: Noto Sans Khmer (or Kantumruy Pro) at ≥ 14 px with increased line height; labels never truncated mid-cluster.

## 14.2 Navigation by Role

Legend: ● visible · ○ visible with limited content · — hidden. Menu visibility follows permissions; custom roles derive visibility automatically.

| Menu item | SYSADMIN | OWNER | HRDIR | HRMGR | HROFF | PAYMGR | PAYOFF | DEPTMGR | LINEMGR | FINOFF | EMPL | AUDITOR | READONLY |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Dashboard | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● (ESS) | ● | ● |
| 2. Employee Directory | ○ | ● | ● | ● | ● | ○ | ○ | ○ dept | ○ team | ○ | — | ● | ○ |
| Employee Profile | ○ | ● | ● | ● | ● | ○ payroll | ○ payroll | ○ dept | ○ team | — | ○ own (My Profile) | ● | ○ |
| Employment Contracts | — | ● | ● | ● | ● | ○ view | — | — | — | — | ○ own | ○ | — |
| Employee Documents | — | ● | ● | ● | ● | ○ payroll | ○ payroll | — | — | — | ○ own | ○ | — |
| Onboarding / Offboarding | ○ tasks | ● | ● | ● | ● | ○ final pay | ○ final pay | ○ tasks | ○ tasks | — | ○ own tasks | ○ | — |
| 3. Recruitment (Vacancies, Applicants, Interviews, Job Offers) | — | ● | ● | ● | ● | — | — | ○ own requisitions | ○ interviews | — | — | ○ | — |
| 4. Attendance: Daily Attendance | — | ● | ● | ● | ● | ○ | ○ | ○ dept | ○ team | — | ○ own | ● | ○ |
| Attendance Corrections | — | ○ | ● | ● | ● | — | — | ● | ● | — | ○ own | ○ | — |
| Shift Schedules | — | ○ | ● | ● | ● | — | — | ● | ● | — | ○ own | ○ | ○ |
| Overtime | — | ○ | ● | ● | ○ | ○ | ○ | ● | ● | — | ○ own | ○ | — |
| 5. Leave: Requests | — | ○ | ● | ● | ● | — | — | ● | ● | ○ own | ○ own | ○ | — |
| Leave Balances | — | ● | ● | ● | ● | ○ | ○ | ○ dept | ○ team | — | ○ own | ● | — |
| Leave Calendar | — | ● | ● | ● | ● | — | — | ● | ● | — | ○ team | ○ | ○ |
| Leave Policies | — | ○ | ● | ● | ○ view | ○ view | ○ view | — | — | — | — | ○ | — |
| 6. Payroll: Payroll Periods | — | ● | ○ | — | — | ● | ● | — | — | ○ | — | ○ | — |
| Salary Structures | — | ● | ○ | ○ request | — | ● | ● | — | — | — | — | ○ | — |
| Payroll Runs | — | ● | ○ | — | — | ● | ● | — | — | ○ | — | ○ | — |
| Payroll Approvals | — | ● | ○ approver | — | — | ● | — | — | — | ○ approver | — | — | — |
| Payroll Payments | — | ○ | — | — | — | ● | ● | — | — | ● | — | ○ | — |
| Payslips | — | ● | ○ | — | — | ● | ● | — | — | — | ○ own (My Payslips) | ○ | — |
| Statutory Rules (under Payroll) | — | ○ approve | ○ approve | — | — | ● | ○ view | — | — | ○ approve | — | ○ | — |
| 7. Benefits | — | ● | ● | ● | ● | ○ | ○ | — | — | — | ○ own | ○ | — |
| 8. Employee Loans and Advances | — | ● | ○ | ○ | — | ● | ● | ○ approve | ○ approve | ● | ○ own | ○ | — |
| 9. Performance | — | ● | ● | ● | ○ | — | — | ● | ● | — | ○ own | — | — |
| 10. Training | — | ● | ● | ● | ● | — | — | ○ | ○ | — | ○ own | ○ | ○ |
| 11. Reports | ○ technical | ● | ● | ● | ○ | ● payroll | ● payroll | ○ dept | ○ team | ○ payments | — | ● | ○ |
| 12. Users and Permissions | ● | ○ approve | ○ approve | — | — | — | — | — | — | — | — | ○ view | — |
| 13. System Settings (incl. Audit Trail, Imports, Notifications) | ● technical | ● | ○ HR | ○ HR | ○ imports | ○ payroll | ○ imports | — | — | — | — | ○ audit | — |

## 14.3 Screen Catalogue

| ID | Screen | Primary users | Detailed in |
| --- | --- | --- | --- |
| SCR-01 | Login | All | 14.4 |
| SCR-02 | HR dashboard (role variants) | HR, payroll, managers | 14.4 |
| SCR-03 | Employee directory | HR, managers | 14.4 |
| SCR-04 | Employee profile | HR, managers, employee (own) | 14.4 |
| SCR-05 | Employee creation and editing | HR Officer | 14.4 |
| SCR-06 | Employment contract | HR Officer, HR Manager | 14.4 |
| SCR-07 | Recruitment pipeline | Recruiters | 14.4 |
| SCR-08 | Attendance register | HR, managers | 14.4 |
| SCR-09 | Shift schedule | Department managers | 14.4 |
| SCR-10 | Leave request | Employees | 14.4 |
| SCR-11 | Leave approval | Managers, HR | 14.4 |
| SCR-12 | Overtime approval | Managers | 14.4 |
| SCR-13 | Salary structure | Payroll Manager | 14.4 |
| SCR-14 | Payroll run | Payroll Officer | 14.4 |
| SCR-15 | Payroll calculation results | Payroll Officer, Manager | 14.4 |
| SCR-16 | Payroll review and approval | Payroll Manager, approvers | 14.4 |
| SCR-17 | Payslip viewer | Employees, payroll | 14.4 |
| SCR-18 | Payroll payment reconciliation | Payroll Officer, Finance | 14.4 |
| SCR-19 | Employee self-service dashboard | Employees | 14.4 |
| SCR-20 | HR reports | Report users | 14.4 |
| SCR-21 | User and permission management | System Administrator | 14.4 |
| SCR-22 | Audit trail | Auditor, Owner | 14.4 |
| SCR-23 | Organisation settings (structure, calendars, holidays) | HR Manager | Catalogue (standard list/form pattern) |
| SCR-24 | Leave policies | HR Manager | Catalogue |
| SCR-25 | Payroll components and statutory rules | Payroll Manager | Catalogue; version list, draft form, simulation, verification panel |
| SCR-26 | Onboarding and offboarding checklists | HR Officer | Catalogue |
| SCR-27 | Employee loans and advances | Payroll Officer | Catalogue |
| SCR-28 | Performance reviews | Managers | Catalogue |
| SCR-29 | Training and certifications | HR Officer | Catalogue |
| SCR-30 | Import wizard | HR, payroll | Catalogue: upload → preview → commit → result |
| SCR-31 | Notification settings | Administrator | Catalogue |
| SCR-32 | Attendance correction requests queue | Managers | Catalogue (as SCR-11 pattern) |

## 14.4 Screen Specifications

### SCR-01 Login

| Element | Specification |
| --- | --- |
| Purpose | Authenticate users |
| Components | Logo, language switch, username/email field, password field with show toggle, “Sign in” button, “Forgot password” link, MFA step |
| Table columns | — |
| Form fields | Username or work email (required); password (required); MFA code (6 digits) |
| Filters | — |
| Actions | Sign in; request reset; verify MFA; use recovery code |
| Validation messages | “Enter your username or email”; “Incorrect username or password” (generic); “Account locked. Try again after 15 minutes or contact HR”; “Invalid code” |
| Permission requirements | Public |
| States | Loading: button spinner; Error: inline banner; Success: redirect to role dashboard |

### SCR-02 HR dashboard

| Element | Specification |
| --- | --- |
| Purpose | Role-specific overview (HR Director, HR Officer, Payroll Manager, Department Manager; employee variant is SCR-19) |
| Components | KPI cards, charts (headcount by department/branch, turnover trend, leave trend), task lists (pending approvals, onboarding tasks, exceptions), upcoming events (contract expirations, probation reviews, payroll dates) |
| Table columns | Task lists: item, employee, due date, status, action |
| Form fields | — |
| Filters | Branch, department (within scope), period |
| Actions | Drill down to lists; open approval; start payroll run (Payroll Manager) |
| Validation messages | — |
| Permission requirements | Widgets per FR-DSH-001 to FR-DSH-006; payroll amounts only with salary permission |
| States | Loading: card skeletons; Empty: “No pending items”; Error: per-widget “Data temporarily unavailable” |

### SCR-03 Employee directory

| Element | Specification |
| --- | --- |
| Purpose | Find employees within scope |
| Components | Search bar, filter panel, data table, export button, “New employee” button |
| Table columns | Photo (if enabled), employee ID, name (EN/KM), position, department, branch, manager, employment type, status, hire date |
| Form fields | — |
| Filters | Status, department, branch, position, employment type, hire date range, manager |
| Actions | Open profile; create employee; export (permission); bulk actions (assign checklist, change manager) for HR |
| Validation messages | — |
| Permission requirements | employee.view (scope); export requires data.export.personal |
| States | Loading: table skeleton; Empty: “No employees match these filters”; Error banner with retry |

### SCR-04 Employee profile

| Element | Specification |
| --- | --- |
| Purpose | Single view of an employee |
| Components | Header (photo, name, ID, position, status badge, actions); tabs: Overview, Personal, Employment (assignments history), Contracts, Salary (restricted), Bank (restricted), Attendance, Leave, Payroll (payslips), Documents, Benefits, Performance, Training, History, Audit |
| Table columns | History tab: effective date, change type, from, to, reason, by |
| Form fields | Inline edit for permitted fields (opens SCR-05 sections) |
| Filters | Tab-specific date filters |
| Actions | Edit; change status; new assignment; new contract; upload document; request salary change; reset access (admin) |
| Validation messages | As SCR-05 |
| Permission requirements | Tabs shown only with permission; salary and bank values masked until “Show” (logged) |
| States | Loading per tab; Empty tabs show guidance; Error per tab |

### SCR-05 Employee creation and editing

| Element | Specification |
| --- | --- |
| Purpose | Create or edit an employee |
| Components | Multi-step form: Identity → Employment and assignment → Contact → Contract and salary (links) → Bank → Documents → Review |
| Table columns | — |
| Form fields | Employee ID (auto/manual), legal name EN, name KM, preferred name, enabled optional fields, employment type, category, hire date, probation end, branch, department, position, grade, manager, location, cost centre(s), payroll calendar*, work email, phones, address, emergency contacts, preferred language |
| Filters | — |
| Actions | Save draft; submit for approval; cancel |
| Validation messages | “Employee ID already exists in this company”; “Hire date cannot be more than 90 days ahead”; “Probation end must be on or after hire date”; “Possible duplicate: Sok Dara, born 12/03/1994 (E-00087). Confirm to continue”; “Cost allocation must total 100 %” |
| Permission requirements | employee.create / employee.edit; Restricted sections require specific permissions |
| States | Saving spinner; field errors inline; success toast “Employee E-00125 created” |

### SCR-06 Employment contract

| Element | Specification |
| --- | --- |
| Purpose | Create, amend, approve and view contracts |
| Components | Version timeline, contract form, payroll impact panel, document preview, approval panel |
| Table columns | Versions: version, effective from, type, position, salary summary (permission), status, approved by |
| Form fields | Type, contract number (auto), start, end, probation end, position*, weekly hours, salary terms (component lines), benefits, allowances, template, attachments |
| Filters | — |
| Actions | Save draft; submit; approve/reject; generate document; upload signed copy; renew; amend |
| Validation messages | “Contract overlaps with contract C-2026-0045”; “Probation exceeds the configured maximum”; “Effective date is in a finalized payroll period — a retroactive adjustment will be proposed” |
| Permission requirements | contract.manage; contract.approve; salary lines need salary permission |
| States | Draft/Submitted/Approved badges; loading previews; error on template merge |

### SCR-07 Recruitment pipeline

| Element | Specification |
| --- | --- |
| Purpose | Manage applications through stages |
| Components | Vacancy selector, Kanban board by stage, candidate side sheet (CV viewer, feedback, history), interview scheduler |
| Table columns | List view: candidate, vacancy, stage, source, applied date, rating, next interview |
| Form fields | Applicant: name, email, phone, source, consent; Interview: date, time, interviewers, location/link; Feedback: criteria scores, comments, recommendation |
| Filters | Vacancy, stage, source, date |
| Actions | Move stage; schedule interview; record feedback; reject; prepare offer; convert to employee |
| Validation messages | “Vacancy is not approved”; “Interviewer has a conflict at this time”; “Offer exceeds grade maximum — additional approval required” |
| Permission requirements | recruitment.*; feedback visible to recruiting team only |
| States | Empty board: “No applications yet”; drag-and-drop optimistic update with rollback on error |

### SCR-08 Attendance register

| Element | Specification |
| --- | --- |
| Purpose | Review and approve daily attendance |
| Components | Period/team selector, grid (employees × days) with status codes, day detail sheet (events, shift, calculations, versions), exception summary |
| Table columns | Employee, date, shift, check-in, check-out, worked, late, early, overtime candidate, status, source, version |
| Form fields | Manual entry dialog: employee, date, event type, time, reason* |
| Filters | Department, branch, status (Absent, Incomplete, Late), date range |
| Actions | Approve attendance for period; manual entry; open correction; export |
| Validation messages | “Period locked — use payroll adjustment”; “Time cannot be in the future”; “3 incomplete records must be resolved before approval” |
| Permission requirements | attendance.view (scope); attendance.approve; attendance.manual_entry |
| States | Grid skeleton; empty “No schedule for this period”; error banner |

### SCR-09 Shift schedule

| Element | Specification |
| --- | --- |
| Purpose | Plan and publish rosters |
| Components | Week/month calendar by employee, shift palette, pattern generator, conflict panel, publish button |
| Table columns | Conflicts: employee, date, issue (overlap, rest, leave) |
| Form fields | Assign: employee(s), shift, date range, pattern; Swap approval: requester, colleague, dates |
| Filters | Team, department, week |
| Actions | Assign; apply pattern; publish; approve swap; copy previous week |
| Validation messages | “Shift overlaps with existing shift”; “Less than configured rest between shifts”; “Employee on approved leave” |
| Permission requirements | schedule.manage, schedule.publish (scope) |
| States | Draft vs Published badge; loading; publish success toast |

### SCR-10 Leave request

| Element | Specification |
| --- | --- |
| Purpose | Employee submits leave |
| Components | Balance cards per type, request form, duration and balance preview, my requests list |
| Table columns | Requests: type, dates, duration, status, approver, submitted |
| Form fields | Leave type, start date, end date*, half-day options, reason, attachment (when required) |
| Filters | Status, year |
| Actions | Submit; cancel; view details |
| Validation messages | “Insufficient balance: 3.0 days available, 5.0 requested”; “Overlaps with your approved leave 12–13 May”; “Medical certificate required for more than 2 days” |
| Permission requirements | leave.request (own) |
| States | Preview updates as dates change; success “Request submitted to Sophea Chan” |

### SCR-11 Leave approval

| Element | Specification |
| --- | --- |
| Purpose | Approve or reject leave |
| Components | Pending list, request detail with team calendar overlap, balance impact, attachments |
| Table columns | Employee, type, dates, duration, balance after, submitted, waiting time |
| Form fields | Comment; rejection reason* |
| Filters | Team, type, date range |
| Actions | Approve; reject; bulk approve (non-documented types); delegate |
| Validation messages | “You cannot approve your own request”; “Request already decided by another approver” |
| Permission requirements | leave.approve (scope) |
| States | Empty “No pending requests”; optimistic removal from list |

### SCR-12 Overtime approval

| Element | Specification |
| --- | --- |
| Purpose | Approve recorded overtime |
| Components | Pending list, detail with attendance and schedule, category, cap usage |
| Table columns | Employee, work date, category, recorded, requested, approved, payroll period |
| Form fields | Approved minutes; comment |
| Filters | Team, category, period |
| Actions | Approve all; approve part; reject |
| Validation messages | “Approved time cannot exceed recorded time”; “Monthly cap exceeded — HR approval required” |
| Permission requirements | overtime.approve (scope) |
| States | Empty, loading, error standard |

### SCR-13 Salary structure

| Element | Specification |
| --- | --- |
| Purpose | Manage structures, components and employee salary assignments |
| Components | Structures list, component lines editor, employee salary history timeline, change request form with impact preview |
| Table columns | Lines: component, method, amount/rate, currency, proration, taxable/base flags (verified), payslip label |
| Form fields | Component, amount or rate, currency, effective from, reason* |
| Filters | Grade, position, department |
| Actions | Create structure; request change; approve; mass change |
| Validation messages | “Outside grade range — exception approval required”; “Effective date in finalized period — retroactive adjustment will be proposed”; “You cannot approve your own request” |
| Permission requirements | employee.salary.view; salary.request; salary.approve |
| States | Values masked until permitted; standard states |

### SCR-14 Payroll run

| Element | Specification |
| --- | --- |
| Purpose | Create and progress a payroll run |
| Components | Run header (period, scope, type, status stepper Draft → Paid), eligible employees panel, inputs readiness checklist (attendance approved, leave, overtime, rules active, holiday calendar), job progress bar, action bar |
| Table columns | Readiness: check, status, count, link |
| Form fields | Create: period, scope, type*, reason (off-cycle) |
| Filters | — |
| Actions | Create; calculate; recalculate; cancel; mark under review; submit; finalize (after approval) |
| Validation messages | “A regular run already exists for May 2027 (PR-2027-05-01)”; “Run is stale — recalculate before submission”; “Resolve 3 blocking exceptions” |
| Permission requirements | payroll.run.*; buttons by status and SoD |
| States | Calculating progress with percentage; failure banner with error log link |

### SCR-15 Payroll calculation results

| Element | Specification |
| --- | --- |
| Purpose | Inspect results and exceptions |
| Components | Totals cards (gross, deductions, employer contributions, net, headcount), register table, exception list, employee drawer with items and calculation trace |
| Table columns | Employee ID, name, department, paid days, gross, deductions, net, variance vs previous, exceptions |
| Form fields | Exception resolution: action, comment |
| Filters | Department, branch, exception type, variance threshold |
| Actions | Recalculate selected; resolve/accept exception; export draft register (watermarked) |
| Validation messages | “Blocking exceptions cannot be accepted” |
| Permission requirements | payroll.view |
| States | Large tables virtualised; empty filter result message |

### SCR-16 Payroll review and approval

| Element | Specification |
| --- | --- |
| Purpose | Review submitted run and decide |
| Components | Summary (totals, headcount, changes vs previous: joiners, leavers, salary changes, top variances), reconciliation status, exception summary, approval history, decision panel |
| Table columns | Variances: employee, previous net, current net, difference, reason |
| Form fields | Comment; rejection reason* |
| Filters | — |
| Actions | Approve; reject; download review pack (PDF) |
| Validation messages | “You prepared this run and cannot approve it”; “Run changed after submission — review again” |
| Permission requirements | payroll.run.approve |
| States | Decision confirmation dialog; success toast; error with correlation ID |

### SCR-17 Payslip viewer

| Element | Specification |
| --- | --- |
| Purpose | View and download payslips |
| Components | Period list, payslip preview (HTML of PDF content), download button, language toggle (EN/KM/bilingual), payment status |
| Table columns | Period, run, net pay, payment status, version |
| Form fields | — |
| Filters | Year |
| Actions | Download PDF; (payroll) reissue |
| Validation messages | — |
| Permission requirements | Own payslips; payslip.view for others |
| States | Empty “No payslips yet”; error if file unavailable with retry |

### SCR-18 Payroll payment reconciliation

| Element | Specification |
| --- | --- |
| Purpose | Prepare batches and reconcile payments |
| Components | Run selector, batch list, batch detail, export panel, status import wizard, reconciliation summary (net pay vs paid vs failed vs outstanding) |
| Table columns | Employee, method, bank (masked), amount, status, reference, value date, failure reason |
| Form fields | Batch: method, bank, currency; Manual result: status, reference, value date, reason |
| Filters | Status, bank, method |
| Actions | Create batch; approve; export file; import status; record result; reissue failed |
| Validation messages | “Batch total 85,420.00 USD does not equal included net pay 85,380.00 USD”; “Employee already in batch B-0012” |
| Permission requirements | payment.prepare, payment.approve, payment.export, payment.record |
| States | Standard; export download link expiry shown |

### SCR-19 Employee self-service dashboard

| Element | Specification |
| --- | --- |
| Purpose | Employee home |
| Components | Profile summary, leave balance cards, this week’s schedule, attendance summary, latest payslip card, pending requests, notifications, quick actions |
| Table columns | Pending requests: type, submitted, status |
| Form fields | — |
| Filters | — |
| Actions | Request leave; request correction; view payslip; update contact; request document |
| Validation messages | — |
| Permission requirements | Own data only |
| States | Mobile layout single column; empty states for new employees |

### SCR-20 HR reports

| Element | Specification |
| --- | --- |
| Purpose | Run and export reports |
| Components | Report catalogue grouped by category, parameter form, result viewer with header (period, status), reconciliation badge, export menu, saved filters, job list |
| Table columns | Report-specific (Section 16) |
| Form fields | Report parameters (period, run, as-of date, grouping) |
| Filters | Report-specific |
| Actions | Run; export PDF/XLSX/CSV; save filter; schedule |
| Validation messages | “Select a payroll period”; “Your role cannot export personal data” |
| Permission requirements | Report permissions; export permission |
| States | Background job notice; error with retry |

### SCR-21 User and permission management

| Element | Specification |
| --- | --- |
| Purpose | Manage accounts and roles |
| Components | Users table, user detail (roles, scopes, sessions, MFA, activity), roles editor (permission tree with restricted marker), pending grants, access review |
| Table columns | User, employee link, roles, scopes, status, MFA, last sign-in |
| Form fields | User: employee, username, roles, scopes, valid until; Role: code, name, permissions |
| Filters | Role, status, unlinked accounts, restricted permissions |
| Actions | Invite; deactivate; reset MFA; revoke sessions; create role; approve grant; complete access review |
| Validation messages | “You cannot grant permissions you do not hold”; “Employee already has an active account” |
| Permission requirements | user.manage, role.manage, access.approve |
| States | Standard |

### SCR-22 Audit trail

| Element | Specification |
| --- | --- |
| Purpose | Search audit events |
| Components | Filter bar, results table, event detail with before/after diff (sensitive values masked unless permitted), integrity status indicator (hash chain verification) |
| Table columns | Time, user, action, entity, entity ID, IP, correlation ID |
| Form fields | — |
| Filters | Date range, user, action, entity type/ID, employee |
| Actions | View detail; export (logged) |
| Validation messages | “Date range limited to 12 months per query” |
| Permission requirements | audit.log.view |
| States | Standard; integrity warning banner if verification failed |

# 15. Payroll Calculation Design

This chapter is the technical design of the payroll calculation engine. It complements modules PCF, SAL, PAY, CAL and STA (Sections 6.12 to 6.16). All formulas are illustrative structures; the components included, their treatment and all statutory values depend on approved payroll policies and applicable laws (Section 21.4). Statutory rules in examples are fictitious (ILL-…).

## 15.1 Design Principles

- Deterministic: the same input snapshot, component versions, rule versions and engine version always give the same result. The engine has no hidden dependencies (current date, random values, external calls).

- Pure calculation core: the engine is a set of pure Python functions taking an immutable EmployeePeriodInput and returning an EmployeePeriodResult (items, traces, exceptions). Database reads and writes happen outside the core.

- Decimal everywhere: Python decimal.Decimal with a fixed context (precision 28, ROUND_HALF_UP unless a rule specifies otherwise); intermediate values quantised to 6 decimal places; final amounts quantised per currency rule.

- Effective dating by day segments: each employee period is split into segments in which all inputs are constant; each component is evaluated per segment and summed.

- Configured, versioned, approved: components, formulas, rounding, overtime, leave pay and statutory rules come from approved versions effective for the dates concerned (BR-PAY-002, BR-STA-001).

- Explainable: every amount has a trace (formula, inputs, versions, intermediate values, rounding).

- Safe failure: missing or inconsistent inputs produce exceptions; the engine never guesses.

## 15.2 Calculation Pipeline

Figure 39. Calculation Pipeline

## 15.3 Input Collection and Eligibility

| Input | Source | Rules |
| --- | --- | --- |
| Eligible employees | Status history, assignments to the payroll calendar, hire and last working dates | Included if employed on at least one day of the period and not on payroll hold; leavers included up to the last paid day (BR-PAY-003) |
| Assignment segments | employee_assignments | Department, branch, cost centre per day (allocation) |
| Salary values | Approved employee_salary_assignments and lines | Values per day; multiple versions produce segments |
| Schedule and calendar | Shift assignments, working-day patterns, holiday calendar | Scheduled working days and hours per segment |
| Attendance | Approved attendance records within cut-off | Worked days, absences (unauthorised), incomplete records (exception) |
| Overtime | Payroll-eligible overtime by category and work date | Hours and category per work date (BR-OVT-001) |
| Leave | Approved leave days by pay treatment | Paid leave (full or partial rate), unpaid leave |
| One-off inputs | Bonuses, commissions, other earnings/deductions entered or imported with approval | Linked to approval records |
| Loan instalments | Due instalments with authorisation | BR-LON-001 |
| Benefit contributions | Enrolments | Authorised deductions; taxable values if configured |
| Adjustments | Retro and correction proposals approved for this run | Origin period and run |
| Exchange rate | Configured source and date rule | Stored in snapshot |

The snapshot is stored per employee (payroll_input_snapshots) as canonical JSON plus foreign keys to the source records and versions.

## 15.4 Effective Dates, Segments and Proration

Segments. The period is split at every date on which any input changes (assignment, salary version, component version, rule version, employment start or end, employee category). Example: June 2027 with a salary change on 16 June → segments 1–15 and 16–30.

Proration methods (configured per component, BR-PAY-016, decision D-13):

| Method | Formula for a fixed monthly amount A in a segment | Notes |
| --- | --- | --- |
| Calendar days | A × (calendar days in segment ÷ calendar days in period) | Simple; varies by month length |
| Working days | A × (scheduled working days in segment ÷ scheduled working days in period) | Depends on the employee’s schedule and holidays |
| 30-day basis | A × (days in segment ÷ 30), with configured conventions for 31-day months and February | Common convention; conventions must be documented |
| None | A in full if the component is active on any day in the period | For components paid in full by policy |

Joiners and leavers: days outside employment are excluded from segments, so proration handles partial periods automatically. Hourly and daily workers: pay = hours or days worked (from approved attendance) × rate in force on each work date.

## 15.5 Earnings Calculation

| Earning type | Calculation (illustrative structure) |
| --- | --- |
| Basic salary | Σ over segments of prorated monthly basic (or hours × hourly rate for hourly workers) |
| Fixed allowances | Σ prorated amounts per component method (some allowances may be configured as “None” proration) |
| Attendance-based allowances | Rate × qualifying days (e.g., meal allowance × days worked) |
| Overtime | Σ over work dates and categories: eligible hours × hourly base × multiplier of the active rule version; hourly base = configured formula (e.g., monthly basic ÷ configured monthly hours) |
| Bonuses | Approved one-off or recurring amounts; formula-based bonuses evaluated from approved inputs |
| Commissions | Approved imported or entered amounts |
| Paid leave | Normally included in basic salary (no separate item) unless the policy pays leave at a different rate; then leave days × daily rate of configured components |
| Unpaid leave and unauthorised absence | Reduction of earnings: days × daily rate of configured components (daily rate per proration method) |
| Leave encashment | Days × daily rate per policy, approved |
| Retro adjustments | Differences calculated per origin period (Section 15.12) |

Gross pay = Σ cash earning items (including earning adjustments and earnings reductions). Benefits in kind are not cash earnings; a taxable value enters a statutory base only through a configured, verified component (BR-BEN-001).

## 15.6 Precision and Rounding

| Aspect | Default (configurable) |
| --- | --- |
| Intermediate precision | 6 decimal places (Decimal.quantize(Decimal('0.000001'))) |
| Final item amounts | Currency minor unit: USD 0.01; KHR 1 (optionally rounded to 100 riel for cash or presentation if configured) |
| Rounding method | Half-up (alternatives: half-even, down, up per rule) |
| Order | Each item rounded once at the end of its calculation; totals are sums of rounded items (never re-rounded) |
| Statutory items | Rounding as specified by the verified rule version (may differ, e.g., to whole riel or 100 riel) |
| Currency conversion | Converted amount = amount × rate, rounded per target currency; rate stored with source and date |
| Rounding difference | When a rule rounds totals rather than items, the difference is stored as an INFO item for traceability |

## 15.7 Statutory Bases, Taxes and Contributions

- Bases. For each statutory rule version, the base = Σ items whose component version is flagged for that base, minus configured exemptions/deductions defined in the rule’s basis definition; then floors and ceilings (min_base, max_base) apply.

- Currency. If the rule requires calculation in a specific currency (V-01), the base is converted with the configured rate source; the result is converted back for the payslip if needed; both values are stored.

- Methods. Flat: base × rate. Brackets: progressive — Σ over brackets of (min(base, upper) − lower) × bracket rate for the part of the base in each bracket, or the “rate × base − deduction amount” equivalent if the rule specifies it. Fixed: amount. Formula: restricted expression.

- Employee versus employer. Employee items are deductions; employer items are EMPLOYER_CONTRIB items reported but not deducted.

- Order. Rules declare dependencies (e.g., a tax base that excludes employee contributions requires the contribution to be calculated first); the engine topologically sorts rules and fails with an exception on cycles.

- No defaults. If a required rule has no Active version for the period, the employee gets the blocking exception RULE_NOT_ACTIVE.

## 15.8 Deductions, Controls and Net Pay

Default deduction priority (configurable, confirm with V-07): (1) statutory employee items; (2) court-ordered or legally mandated deductions (if any are configured); (3) employee benefit contributions; (4) loan and advance instalments; (5) other authorised deductions.

Controls.

- Only deductions with an authorisation basis are applied (BR-PAY-012).

- Caps: per deduction and in total, as an amount or percentage of gross or of net-after-statutory; minimum net pay protection if configured.

- When caps or insufficient pay prevent a deduction, the lowest-priority deductions are reduced first; the unapplied amount is recorded as deferred (loan schedule extended after approval).

- Negative net pay cannot be finalized (BR-PAY-011). The engine raises NEGATIVE_NET_PAY; the Payroll Manager approves deferral of deductions or another documented action, and the employee is recalculated.

Net pay = gross pay − total deductions, stored with the CHECK constraint (BR-PAY-004). Split payments to several bank accounts are derived from net pay in payment preparation, not in the engine.

## 15.9 Validation and Exceptions

| Code | Severity | Condition | Typical resolution |
| --- | --- | --- | --- |
| RULE_NOT_ACTIVE | Blocking | Required statutory, overtime or leave pay rule missing for a date | Activate verified version |
| HOLIDAY_CALENDAR_MISSING | Blocking | No calendar for the period’s year | Enter calendar |
| INCOMPLETE_ATTENDANCE | Blocking (configurable) | Incomplete or unapproved records for hourly/attendance-dependent pay | Correct and approve |
| NO_SALARY_ASSIGNMENT | Blocking | No approved salary for employed days | Approve salary |
| NEGATIVE_NET_PAY | Blocking | Net < 0 | Defer deductions with approval |
| MISSING_BANK_ACCOUNT | Blocking for transfer method | No active approved account | Add and approve account or change method |
| OPEN_OFFBOARDING_ITEMS | Blocking for leavers | Final pay review incomplete | Complete review |
| CURRENCY_RATE_MISSING | Blocking | No exchange rate for required conversion | Enter rate |
| MISSING_DEDUCTION_AUTHORISATION | Warning | Deduction skipped | Obtain authorisation |
| LARGE_VARIANCE | Warning | Net differs > configured % from previous period | Review and accept with comment |
| ZERO_PAY | Warning | Employee included with zero gross | Confirm or exclude |
| BELOW_MINIMUM_WAGE_SETTING | Warning | Basic below configured minimum (values to confirm, V-12) | Review |
| CAP_APPLIED | Information | Deduction reduced by cap | — |

## 15.10 Approval, Finalization, Payslips and Payment Preparation

Figure 40. Approval, Finalization, Payslips and Payment Preparation

Payment status (Payment Pending → Partially Paid → Paid) is tracked separately once the run is Finalized (BR-PPM-001). Payslips are generated only from Finalized results (FR-PSL-004). Payment preparation creates batches from net pay of Finalized results (BR-PPM-002).

## 15.11 Traceability

Every employee result links to: employee and employment period; payroll period and run; input snapshot (salary structure and component values per segment, attendance and overtime inputs, leave days, one-offs, loans); component versions and statutory rule versions per item; engine version; calculation timestamp and user; exceptions and their resolutions; reviewer, approvers and finalizer with timestamps; finalization status and results hash; payslip version(s); payments and their statuses; adjustments referencing this run.

## 15.12 Handling of Special Cases

| Case | Handling |
| --- | --- |
| New employee starting mid-period | Segments start on hire date; fixed components prorated by method; attendance-based items from start date; probation status does not change pay unless configured |
| Employee leaving mid-period | Segments end on last paid day; final pay review items (leave balance treatment, loans, other entitlements per policy and law, V-06) added as approved inputs; off-cycle final run if payment is needed before the regular date |
| Salary increase effective mid-period | Two segments with different rates (BR-PAY-001); payslip shows segment lines or a combined line with trace |
| Unpaid leave | Days × daily rate of configured components as an earnings reduction; daily rate follows the component’s proration basis |
| Missing attendance | Salaried employees: paid as scheduled unless absence is recorded and approved as unauthorised; hourly employees: unpaid hours are not assumed — INCOMPLETE_ATTENDANCE blocks until resolved |
| Retroactive adjustments | For each affected finalized period, re-run the calculation in retro mode using that period’s original snapshot with the corrected inputs and the rule versions effective in that period; difference per component = retro result − original result; differences become ADJUSTMENT items in the current run with origin period (BR-PAY-017). Statutory treatment of retro amounts follows the verified rule (attribution to origin or payment period, V-01) |
| Negative net pay | Blocking; deferral approval (Section 15.8) |
| Duplicate payroll requests | Unique regular run per period and scope (database index) and idempotency keys on create and calculate; a second calculate request while Calculating returns REQUEST_IN_PROGRESS |
| Recalculation before approval | Allowed in Draft/Calculated; previous calculation attempt is replaced (kept in attempt history); approvals cleared if the run had been rejected back |
| Corrections after finalization | Never by editing; adjustment items in the next run, supplemental run or reversal run (WF-16) |

## 15.13 Why Finalized Payroll Is Never Recalculated With New Rules

A finalized payroll is the record of what the organisation calculated, approved, reported and paid under the rules in force for that period. If a later rule version or configuration were applied to it, payslips already issued would no longer match stored results, statutory filings and accounting entries made from them would no longer reconcile, payments made would differ from recorded net pay, and auditors could not reproduce the approved figures. New rule versions therefore apply only from their effective date (BR-STA-003). When a correction is genuinely required for a past period (e.g., a rule was configured wrongly), the original stays unchanged and the difference is calculated and paid or recovered as a documented, approved adjustment that references the original (BR-PAY-006).

## 15.14 Worked Example (illustrative)

All amounts and rules are illustrative. ILL- rules are fictitious and are not Cambodian rates.

Employee E-00125, payroll currency USD, June 2027 (30 calendar days, 21 scheduled working days), calendar-day proration.

| Input | Value |
| --- | --- |
| Basic salary | 600.00 to 15 June; 720.00 from 16 June |
| Transport allowance (fixed, calendar-day proration) | 100.00 |
| Meal allowance | 2.50 per day worked; 20 days worked |
| Unpaid leave | 1 day (22 June) |
| Approved ordinary-day overtime | 6 hours on 24 June |
| Hourly base for overtime (configured) | basic in force ÷ 208 hours |
| ILL-OT-ORD (fictitious multiplier) | 1.5 |
| ILL-SSC-EE / ILL-SSC-ER (fictitious contributions) | 2 % / 3 % of gross, base ceiling 1,000.00 |
| ILL-TAX-01 (fictitious progressive tax) | Base = gross − ILL-SSC-EE; 0–500: 0 %; 500–1,000: 5 %; above 1,000: 10 % |
| Loan instalment (authorised) | 50.00 |

| Step | Calculation | Amount (USD) |
| --- | --- | --- |
| Basic, segment 1 | 600.00 × 15/30 | 300.00 |
| Basic, segment 2 | 720.00 × 15/30 | 360.00 |
| Transport | 100.00 × 30/30 | 100.00 |
| Meal allowance | 2.50 × 20 | 50.00 |
| Overtime | 720.00 ÷ 208 × 1.5 × 6 h = 31.153846 → | 31.15 |
| Unpaid leave (earnings reduction) | 720.00 ÷ 30 × 1 | −24.00 |
| Gross pay | 300.00 + 360.00 + 100.00 + 50.00 + 31.15 − 24.00 | 817.15 |
| ILL-SSC-EE (employee) | 817.15 × 2 % = 16.343 → | 16.34 |
| ILL-TAX-01 base | 817.15 − 16.34 | 800.81 |
| ILL-TAX-01 | (800.81 − 500.00) × 5 % = 15.0405 → | 15.04 |
| Loan instalment | Authorised | 50.00 |
| Total deductions | 16.34 + 15.04 + 50.00 | 81.38 |
| Net pay | 817.15 − 81.38 | 735.77 |
| ILL-SSC-ER (employer, not deducted) | 817.15 × 3 % = 24.5145 → | 24.51 |

Reconciliation: gross − deductions = net (817.15 − 81.38 = 735.77). Employer cost = gross + employer contributions = 841.66.

## 15.15 Implementation Notes

- Structure: payroll/engine/ with segments.py, components.py, formulas.py (restricted expression parser — e.g., a small Lark grammar or an AST whitelist; no eval), statutory.py, deductions.py, rounding.py, validation.py, trace.py. The engine version string is part of each result.

- Performance: employees processed in chunks (e.g., 200) within separate transactions; configuration and rule versions loaded once per run and cached immutably; NFR-PERF-006 targets.

- Testing: expert-validated test cases (NFR-ACC-010) as data files (inputs → expected items); property-based tests (e.g., net = gross − deductions, proration sums equal full amount for full periods); retro-mode tests; rule version change tests (TC-017). Code coverage is monitored but does not prove correctness; correctness is demonstrated by validated cases and parallel runs.

- Verification mode: re-calculation of finalized results from snapshots for reproducibility checks without writing results.

# 16. Reporting Requirements

## 16.1 Measure Definitions

| Measure | Definition |
| --- | --- |
| Headcount (as at date) | Employees whose employment status on the date is Probation, Active, On Leave or Suspended (configurable inclusion of Onboarding) |
| Average headcount (period) | (Headcount at period start + headcount at period end) ÷ 2, or daily average if configured |
| New hires | Employees whose current employment period started within the period (rehires counted) |
| Separations | Employees whose final status (Resigned, Terminated, Retired, Contract Expired) is effective within the period, by category |
| Turnover rate | Separations in period ÷ average headcount × 100 (voluntary and involuntary shown separately) |
| Scheduled minutes / worked minutes | From current versions of attendance records |
| Absence rate | Unauthorised absence days ÷ scheduled working days × 100 |
| Leave taken | Sum of TAKEN transactions minus CANCEL transactions in the period |
| Gross pay | Sum of cash earning items (including earning adjustments) of finalized results |
| Total deductions | Sum of deduction items |
| Employer contributions | Sum of EMPLOYER_CONTRIB items |
| Net pay | Gross pay − total deductions |
| Employer cost | Gross pay + employer contributions (+ benefit employer cost when included) |

Payroll reports default to Finalized runs; including non-finalized runs requires explicit selection and adds a DRAFT watermark (BR-RPT-001).

## 16.2 Report Catalogue — Purpose, Data Source, Filters and Permissions

| ID | Report | Purpose | Data source | Filters | Permissions |
| --- | --- | --- | --- | --- | --- |
| RPT-01 | Employee directory | Contact list for operations | employees, assignments (Public/Internal fields) | Status, branch, department, position | employee.view (scope) |
| RPT-02 | Employee headcount | Total headcount at a date | status history, assignments | As-at date, branch, category | report.hr |
| RPT-03 | Headcount by department | Distribution by department | same | As-at date, department level | report.hr |
| RPT-04 | Headcount by branch | Distribution by branch | same | As-at date | report.hr |
| RPT-05 | Employee status | Employees by status and employment type | status history | As-at date, status, type | report.hr |
| RPT-06 | New hires | Joiners in a period | employees, status history | Period, branch, department | report.hr |
| RPT-07 | Resignations and terminations | Leavers with reason categories | separations | Period, reason, branch | report.hr (reasons Confidential) |
| RPT-08 | Employee turnover | Turnover rates and trend | status history, separations | Period, grouping | report.hr |
| RPT-09 | Contract expiration | Contracts ending soon | contract_versions | Days ahead, type, branch | contract.view |
| RPT-10 | Probation review | Probations ending and review outcomes | employees, onboarding reviews | Days ahead, department | report.hr |
| RPT-11 | Employee history | Changes for one or more employees | assignments, status, contracts (salary only if permitted) | Employee, date range, change type | employee.view; salary.view for salary rows |
| RPT-12 | Daily attendance | Attendance for a day | attendance_records | Date, department, status | attendance.view (scope) |
| RPT-13 | Monthly attendance | Monthly summary per employee | attendance_records | Month, department | attendance.view |
| RPT-14 | Late arrivals | Lateness occurrences and minutes | attendance_records | Period, threshold | attendance.view |
| RPT-15 | Early departures | Early leave occurrences | attendance_records | Period | attendance.view |
| RPT-16 | Absences | Unauthorised absences | attendance_records | Period, department | attendance.view |
| RPT-17 | Overtime hours | Recorded, approved, eligible and paid hours | overtime_records, payroll_items | Period, category, department | overtime.view |
| RPT-18 | Missing attendance records | Incomplete and missing records | attendance_records, schedules | Period, status | attendance.view |
| RPT-19 | Attendance corrections | Corrections with approvers | attendance_corrections | Period, approver, status | attendance.view; audit for originals |
| RPT-20 | Attendance by department | Rates by department | attendance_records | Period | attendance.view |
| RPT-21 | Leave balances | Current balances | leave_balances, transactions | As-at date, type, department | leave.view |
| RPT-22 | Leave taken | Leave taken per employee | leave_transactions | Period, type | leave.view |
| RPT-23 | Leave by type | Totals by leave type | leave_transactions | Period | leave.view |
| RPT-24 | Leave by department | Totals by department | leave_transactions, assignments | Period | leave.view |
| RPT-25 | Pending leave requests | Requests awaiting decision and age | leave_requests | Approver, department | leave.approve or leave.view |
| RPT-26 | Leave trends | Monthly trend by type | leave_transactions | Years | report.hr |
| RPT-27 | Payroll register | Employee-level results with all components | payroll_run_employees, payroll_items | Period, run(s), department, branch | payroll.view + salary.view |
| RPT-28 | Payroll summary | Totals by component and run | payroll_items | Period, run(s) | payroll.view |
| RPT-29 | Gross salary | Gross pay per employee and totals | payroll_run_employees | Period, department | payroll.view |
| RPT-30 | Allowances | Allowance components per employee | payroll_items (earning allowances) | Period, component | payroll.view |
| RPT-31 | Deductions | Deduction totals by component | payroll_items (deductions) | Period, component | payroll.view |
| RPT-32 | Net salary | Net pay per employee | payroll_run_employees | Period, payment method | payroll.view |
| RPT-33 | Payroll by department | Cost by department/cost centre | payroll_items with allocation | Period, cost centre | payroll.view |
| RPT-34 | Payroll by branch | Cost by branch | same | Period | payroll.view |
| RPT-35 | Overtime payments | Overtime amounts by category | payroll_items (overtime) | Period, category, department | payroll.view |
| RPT-36 | Employer contributions | Employer statutory and benefit contributions | payroll_items (EMPLOYER_CONTRIB) | Period, rule | payroll.view |
| RPT-37 | Employee deductions | Per-employee deduction detail (statutory and other) | payroll_items (DEDUCTION) | Period, type | payroll.view |
| RPT-38 | Payroll payment status | Paid, failed, outstanding by run | payroll_payments | Run, status, bank | payment.view |
| RPT-39 | Payroll adjustment history | Adjustments, supplemental and reversal runs | payroll_items (adjustments), runs | Period, origin period, employee | payroll.view |
| RPT-40 | Recruitment pipeline | Applications by stage, time-to-hire, source | job_applications | Vacancy, period | recruitment.view |
| RPT-41 | Training participation | Enrolment, completion and cost | employee_training_records | Period, course | training.view |
| RPT-42 | Performance review status | Completion of reviews by stage | performance_reviews | Cycle, department | performance.view (no ratings unless permitted) |
| RPT-43 | Employee loan balances | Outstanding balances and schedules | employee_loans, repayments | As-at date, status | loan.view |
| RPT-44 | Benefits enrolment | Enrolments and costs | employee_benefits | Plan, period | benefit.view |
| RPT-45 | HR document expiration and missing documents | Expiring documents and missing mandatory types | employee_documents, document_types | Days ahead, type | document.view (metadata) |
| RPT-46 | Payroll variance | Period-over-period changes per employee and component | payroll_items (two periods) | Periods, threshold | payroll.view |
| RPT-47 | Statutory contributions summary | Summaries by rule and filing period to support filing preparation (no official format until confirmed, V-11) | payroll_items with rule versions | Filing period, rule | statutory.view |
| RPT-48 | Access and control exceptions | Restricted grants, unlinked accounts, reduced-SoD self-approvals, break-glass access, failed integrity checks | users, grants, approvals, audit_logs | Period | audit.log.view or OWNER |

## 16.3 Report Catalogue — Calculations, Grouping, Exports and Reconciliation

| ID | Calculations | Grouping / sorting | Exports | Reconciliation checks |
| --- | --- | --- | --- | --- |
| RPT-01 | — | Department, name | PDF, XLSX, CSV | Count = active headcount in scope |
| RPT-02 | Headcount as at date | Category | PDF, XLSX | Equals sum of RPT-03 and of RPT-04 |
| RPT-03 | Headcount; % of total | Department hierarchy | PDF, XLSX | Total = RPT-02 |
| RPT-04 | Headcount; % | Branch | PDF, XLSX | Total = RPT-02 |
| RPT-05 | Counts by status/type | Status | PDF, XLSX | Total = all employees in scope |
| RPT-06 | Count; list | Month, department | PDF, XLSX, CSV | Opening + hires − separations = closing headcount |
| RPT-07 | Count by reason category | Month, reason | PDF, XLSX | Same movement reconciliation |
| RPT-08 | Turnover rate (voluntary/involuntary) | Month, department | PDF, XLSX | Uses RPT-06/07 counts |
| RPT-09 | Days to expiry | Expiry date | PDF, XLSX, CSV | — |
| RPT-10 | Days to probation end | Date | PDF, XLSX | — |
| RPT-11 | — | Employee, date | PDF, XLSX | — |
| RPT-12 | Worked, late, early minutes | Department, employee | PDF, XLSX, CSV | Scheduled employees = present + absent + leave + rest/holiday + incomplete |
| RPT-13 | Days present/absent/leave; minutes | Employee | PDF, XLSX, CSV | Day counts = scheduled days |
| RPT-14 | Occurrences, total minutes | Employee | XLSX, CSV | — |
| RPT-15 | Occurrences, minutes | Employee | XLSX, CSV | — |
| RPT-16 | Days; absence rate | Department | PDF, XLSX | — |
| RPT-17 | Recorded, approved, eligible, paid hours | Category, employee | XLSX, CSV | Paid hours ≤ eligible ≤ approved ≤ recorded (except manual) |
| RPT-18 | Count by issue | Department | XLSX, CSV | — |
| RPT-19 | Original vs corrected values | Approver, date | XLSX, CSV | Each correction linked to an approved record version |
| RPT-20 | Attendance and absence rates | Department | PDF, XLSX | — |
| RPT-21 | Balance = Σ transactions | Type, employee | PDF, XLSX, CSV | Balance equals transaction sum (BR-LEV-001) |
| RPT-22 | Days taken | Employee, type | XLSX, CSV | Equals TAKEN − CANCEL transactions |
| RPT-23 | Days by type | Type | PDF, XLSX | Total = RPT-22 total |
| RPT-24 | Days by department | Department | PDF, XLSX | Total = RPT-22 total |
| RPT-25 | Waiting days | Approver | XLSX | — |
| RPT-26 | Monthly totals | Month, type | PDF, XLSX | — |
| RPT-27 | All components; gross, deductions, net | Department, employee ID | PDF, XLSX, CSV | Column totals = run totals; gross − deductions = net per row (BR-PAY-010) |
| RPT-28 | Totals by component | Component type, component | PDF, XLSX | Earnings total = Σ gross; deductions = Σ deductions; equals RPT-27 |
| RPT-29 | Gross per employee | Department | XLSX, CSV | Total = RPT-27 gross |
| RPT-30 | Amount per allowance | Component, employee | XLSX, CSV | Equals RPT-28 allowance lines |
| RPT-31 | Amount per deduction component | Component | PDF, XLSX | Equals RPT-28 deduction lines |
| RPT-32 | Net per employee | Payment method, bank | XLSX, CSV | Total = run net |
| RPT-33 | Cost by allocation | Cost centre, department | PDF, XLSX | Total = run employer cost |
| RPT-34 | Cost by branch | Branch | PDF, XLSX | Total = run employer cost |
| RPT-35 | Amount by category | Category, employee | XLSX, CSV | Equals overtime items in RPT-28 |
| RPT-36 | Amount by rule | Rule, filing period | PDF, XLSX | Equals EMPLOYER_CONTRIB in RPT-28 |
| RPT-37 | Amount by type and employee | Employee | XLSX, CSV | Total = RPT-31 |
| RPT-38 | Paid, failed, outstanding | Run, batch | PDF, XLSX, CSV | Paid + failed + outstanding + held = net pay (BR-PPM-004) |
| RPT-39 | Adjustment amounts with origin | Origin period, employee | XLSX, CSV | Each adjustment linked to origin run |
| RPT-40 | Counts per stage; days to hire | Vacancy, stage | PDF, XLSX | — |
| RPT-41 | Enrolments, completions, cost | Course, department | PDF, XLSX | — |
| RPT-42 | Counts per stage | Department | PDF, XLSX | — |
| RPT-43 | Outstanding = disbursed − repaid ± adjustments | Employee | XLSX, CSV | Equals loan transaction totals (BR-LON-002) |
| RPT-44 | Enrolments; employer cost; employee contribution | Plan | PDF, XLSX | Employee contributions = deduction items |
| RPT-45 | Days to expiry; missing count | Type, employee | XLSX, CSV | — |
| RPT-46 | Difference and % change | Employee, component | XLSX | — |
| RPT-47 | Base and amount per rule version | Rule, filing period | PDF, XLSX, CSV | Equals statutory items in RPT-28 and RPT-36 |
| RPT-48 | Counts and lists | Control type | PDF, XLSX | — |

## 16.4 Report Output Requirements

- Header on every report: company, report name and ID, filters, as-at date or period, payroll run IDs and run status (payroll), generated by and at (BR-RPT-001); footer with page numbers and confidentiality marking for Confidential/Restricted content.

- Payroll reports on non-finalized runs carry a diagonal “DRAFT — NOT FINAL” watermark.

- XLSX: one header row, typed numeric cells (not text) with currency formats, frozen header, filter enabled; CSV: UTF-8 with BOM for Khmer compatibility in spreadsheet software.

- Reconciliation indicator (Pass/Fail with details) on payroll and payment reports.

- Exports respect field permissions; exports of Restricted data are logged and optionally watermarked with user and time (BR-RPT-002).

## 16.5 Document Generation

| Document | Format | Content source | Protection |
| --- | --- | --- | --- |
| Employee lists | PDF, XLSX, CSV | RPT-01 | Export permission; logging |
| Employee profiles | PDF | SCR-04 data within permission | Generated on demand; watermark user/time |
| Employment contracts and amendments | PDF (DOCX optional) | Contract template version + contract version | Restricted document; signed copy uploaded |
| Attendance reports | PDF, XLSX, CSV | RPT-12 to RPT-20 | Scope |
| Leave reports | PDF, XLSX, CSV | RPT-21 to RPT-26 | Scope |
| Payroll register | PDF, XLSX, CSV | RPT-27 | Salary permission; logging |
| Payslips | PDF | Finalized results + payslip template version | Owner-only access; signed URLs; optional password for emailed PDFs |
| Payroll summaries | PDF, XLSX | RPT-28 | Payroll permission |
| Payroll payment lists and bank files | PDF, XLSX, CSV / bank format | Payment batches | Payment permission; file hash recorded; download once by default |
| Employee loan schedules | PDF | Loans | Loan permission; employee own |
| Performance reports | PDF | RPT-42 and review forms | Confidential |
| Training reports | PDF, XLSX | RPT-41 | Scope |
| HR dashboards | PDF snapshot | DSH widgets | Same as widgets |

Recommended generation solution: HTML/CSS templates (Jinja2) rendered with WeasyPrint, which uses Pango and HarfBuzz for complex-script shaping, with embedded Khmer Unicode fonts (Noto Sans Khmer, Noto Serif Khmer or Khmer OS, subject to licence review). Templates are versioned and approved; each generated document stores the template version and data hash. Spreadsheets with XlsxWriter. Khmer rendering is verified by native-speaker review of sample documents (NFR-LOC-005).

Protection of generated documents: stored in private, encrypted object storage; access only through API permission checks and short-lived signed URLs; temporary export files expire (default 24 hours); every generation and download logged; documents never placed in public folders or sent as unprotected attachments containing salary data.

# 17. Security and Privacy

## 17.1 Control Summary

| Area | Controls | References |
| --- | --- | --- |
| Identity | Argon2id passwords, lockout, MFA (mandatory for payroll, HR director, finance and admin roles recommended), session timeouts, single-use reset links | FR-AUTH-001 to FR-AUTH-010; NFR-SEC-001, NFR-SEC-004 |
| Authorisation | RBAC with data scopes, server-side checks on every endpoint, field-level filtering, approval of restricted grants, quarterly access review | FR-AUTH-006, FR-AUTH-007, FR-AUTH-013, FR-AUTH-014; BR-SEC-004, BR-SEC-005 |
| Separation of duties | Preparer ≠ approver ≠ finalizer; no self-approval of own requests; reduced-SoD mode flagged | BR-SEC-002; Section 4.4 |
| Transport and storage | TLS 1.2+, HSTS, encrypted database storage and backups, field-level encryption of bank and ID numbers, private encrypted object storage | NFR-SEC-002, NFR-SEC-009, NFR-SEC-010 |
| Application security | Pydantic validation, ORM parameterisation, CSP, CSRF protection, rate limiting, file validation and malware scanning | NFR-SEC-005 to NFR-SEC-008; BR-DOC-002 |
| Payroll integrity | Versioned rules, snapshots, immutability triggers, content hash, reconciliation | BR-PAY-002, BR-PAY-005, BR-PAY-010 |
| Audit | Append-only, hash-chained audit trail; access logging for Restricted data | BR-AUD-001, BR-AUD-002; NFR-PRV-003 |
| Privacy | Data minimisation, classification, retention and anonymisation, export controls, masked non-production data | BR-EMP-003; NFR-PRV-001 to NFR-PRV-010 |
| Operations | Least-privilege infrastructure access, break-glass procedure, vulnerability management, penetration test, backups and restore tests | NFR-SEC-011 to NFR-SEC-013; Section 7.9 |

## 17.2 Data Classification

| Class | Examples | Default visibility | Handling |
| --- | --- | --- | --- |
| Public (internal directory) | Name, position, department, branch, work email, work phone, photo (if enabled and consented) | All authenticated employees | Directory only; no bulk export without permission |
| Internal | Hire date, employment type, manager, location, schedule, leave status (“Away” without type) | HR, managers in scope, employee own | Scoped access |
| Confidential | Personal contact, home address, emergency contacts, date of birth, gender, leave type and reasons, attendance details, performance reviews, exit interviews, training records, recruitment feedback | HR roles, managers for their scope where needed (e.g., attendance), employee own | Scoped; access to performance and exit data limited to HR and reviewers |
| Restricted | Salary and salary history, payroll results, payslips, bank details, identification, tax and social security numbers, medical certificates, disciplinary records, contracts | Explicitly permitted roles only; employee own (configurable for salary/bank) | Field encryption (bank, ID), access logging on every read, masked by default in UI, export logged and watermarked |

## 17.3 Restricted Fields and Role Visibility (default)

| Field / data | HRDIR | HRMGR | HROFF | PAYMGR | PAYOFF | DEPTMGR | LINEMGR | FINOFF | EMPL (own) | AUDITOR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Salary and payroll results | ○ config | ○ config | — | ● | ● | — | — | ○ totals | ● | ○ granted |
| Bank account number | — | ○ masked | ○ masked | ● | ● | — | — | ○ payment files | ○ masked + request change | — |
| Identification numbers | ● | ● | ○ type | ○ statutory | ○ statutory | — | — | — | ● | ○ |
| Medical documents | ○ | ● | ○ leave admin | — | — | — | — | — | ● | — |
| Disciplinary records | ● | ● | — | — | — | — | — | — | ● (where required) | ○ |
| Performance reviews | ● | ● | — | — | — | ○ own reports | ○ own reports | — | ● | — |

Legend: ● full · ○ limited or configurable · — none. Final matrix requires approval (D-17).

## 17.4 Access Logging and Monitoring

- Every read of Restricted data (salary view, bank view, payslip download, Restricted document download, payroll register export) is logged with user, record, purpose context (screen/endpoint), time and IP.

- Alerts (to Owner or HR Director) for: bulk exports of Restricted data, salary views outside normal scope patterns, repeated 403/404 on employee IDs (enumeration), privilege grants, break-glass database access, failed audit integrity verification, changes of bank details shortly before payroll payment.

- Logs exclude secrets and sensitive values (NFR-PRV-010).

## 17.5 Retention, Correction and Deactivation

| Topic | Requirement |
| --- | --- |
| Retention policies | Per category (employee master after separation, payroll records, attendance raw events, applicants, documents by type, audit logs, backups); periods set in configuration after legal confirmation (D-18, V-10); legal hold suspends disposal |
| Disposal | Automated job anonymises or deletes per policy, records an audit entry and a disposal report |
| Correction | Employees request corrections via self-service (FR-ESS-008); HR decides; changes and decisions audited |
| Employee data export | Employee may request a copy of own data; HR generates a package (profile, contracts, payslips) — process to be aligned with V-10 |
| Account deactivation | Automatic on separation (BR-LCY-002); dormant accounts (no sign-in for 90 days) flagged in access review |
| Backup protection | Encrypted, access limited to named roles, restore tests (Section 7.9) |

## 17.6 Audited Events

Authentication events; user, role, permission and scope changes; employee create/update/status change; assignment, contract and salary changes and approvals; bank detail changes and approvals; document upload, view, download, deletion; attendance manual entry, correction and approval; leave decisions and balance adjustments; overtime approvals; configuration and rule version creation, approval and activation; payroll run create, calculate, submit, approve, reject, finalize, cancel, reverse; adjustments; payslip generation, download and reissue; payment batch create, approve, export, status import and manual changes; imports and rollbacks; report exports; retention disposals; break-glass access.

## 17.7 Fraud and Error Scenarios

| Scenario | Prevention | Detection |
| --- | --- | --- |
| Ghost employee added to payroll | Employee creation approval; payroll inclusion only for eligible employees; bank account approval | New-employee and first-payment report; variance report (RPT-46) |
| Bank details changed to divert salary | Approval by second person; employee notification; change freeze near payment date (configurable) | Alert on bank change within N days of payment; RPT-48 |
| Unauthorised salary increase | Salary change approval with SoD; thresholds | Salary change log; variance report |
| Payroll officer approves own run | SoD checks in API and database (finalizer ≠ preparer) | Control exceptions report |
| Overtime inflated | Approval required; caps; recorded vs approved distinction | RPT-17 trends |
| Attendance manipulated | Immutable events; corrections approved and versioned | RPT-19 corrections report |
| Finalized payroll altered in database | Triggers, role privileges, no interactive production access | Daily hash verification; audit integrity |
| Duplicate payment | Unique live payment index; batch reconciliation | RPT-38 |
| Data exfiltration via export | Export permissions, logging, watermarking, rate limits | Export alerts |
| Unverified statutory rule activated | Verification reference, tests and second approval required | Rule activation log reviewed by Owner |

# 18. Testing Strategy

The test plan combines automated tests at several levels with expert-validated payroll cases, user acceptance testing and parallel payroll runs. No test has been executed; all statuses are “Not run”. Code coverage is monitored but does not prove payroll correctness: correctness is demonstrated by validated expected results, reconciliation and parallel runs against the existing payroll.

## 18.1 Test Levels

| Level | Scope | Tools (recommended) | Entry / exit criteria |
| --- | --- | --- | --- |
| Unit testing | Services, validators, payroll engine functions (segments, proration, rounding, statutory methods, deductions), formula parser | pytest, hypothesis (property-based), Vitest for frontend utilities | Exit: all pass; engine branch coverage ≥ 95 % (NFR-MNT-002) |
| API integration testing | Endpoints with real PostgreSQL: validation, permissions, scopes, state transitions, idempotency, errors | pytest + httpx, testcontainers | Exit: permission matrix tests 100 % endpoints (NFR-SEC-003) |
| Database testing | Constraints, exclusion constraints, triggers, migrations up/down, row-level policies | pytest + SQL fixtures, Alembic test | Exit: all integrity tests pass on clean and migrated databases |
| Payroll calculation testing | ≥ 150 validated cases (NFR-ACC-010) covering components, proration, joiners/leavers, overtime categories, leave, retro, negative net, caps, currencies, rule version changes | Data-driven pytest suite; expected values signed off by payroll specialist | Exit: 100 % pass; differences explained |
| End-to-end testing | Key journeys in browser: hire → attendance → leave → payroll → payslip → payment; self-service; approvals | Playwright | Exit: critical journeys pass in Chrome, Edge, Safari (mobile viewport for ESS) |
| Security testing | SAST, dependency and container scanning, DAST, authorisation tests, penetration test | Semgrep, Bandit, Trivy, OWASP ZAP, external tester | Exit: no open critical/high findings (NFR-SEC-013) |
| Performance testing | Workload W1 targets | k6, Locust, database benchmarks | Exit: NFR-PERF targets met or accepted |
| Backup and recovery testing | Restore to point in time; payroll verification after restore; document storage recovery | pgBackRest/WAL-G drills | Exit: RPO/RTO met; payroll totals and audit hash chain verified |
| User acceptance testing | Business scenarios by HR, payroll and finance staff | Staging with masked data | Exit: sign-off by HR Director, Payroll Manager, Finance |
| Parallel payroll runs | At least two periods calculated in HRMS and the existing process; differences explained | Staging | Exit: all differences explained and resolved; sign-off |

## 18.2 Test Cases

| Test ID | Objective | Preconditions | Test data | Steps | Expected result | Requirements covered |
| --- | --- | --- | --- | --- | --- | --- |
| TC-001 | Employee creation | HR Officer signed in; department D-SALES, position P-SALES-REP, calendar MONTHLY | Name “Sok Dara”, type Permanent, hire 2027-07-01, probation end 2027-09-30 | 1. Open SCR-05. 2. Enter data and assignment. 3. Submit; HR Manager approves | Employee created with next ID (e.g., E-00125), status Onboarding, assignment effective 2027-07-01, onboarding checklist and account invitation created; audit events written | FR-EMP-001, FR-EMP-002, FR-EMP-006, FR-ONB-002, FR-AUTH-012 |
| TC-002 | Duplicate employee ID | E-00125 exists in company C1 | Manual ID E-00125; import file containing E-00125 | 1. Create via UI with E-00125. 2. Import file | Both rejected with DUPLICATE_EMPLOYEE_ID; nothing created; database UNIQUE constraint also rejects direct insert | FR-EMP-002, FR-IMP-001 |
| TC-003 | Unauthorised salary access | Line Manager without salary permission; employee in their team | Employee E-00125 | 1. GET /employees/E-00125. 2. GET /employees/E-00125/salary-assignments. 3. GET /reports/payroll | 1 returns no salary or bank fields; 2 and 3 return 403; attempts logged | FR-SAL-006, FR-EMP-012, FR-RPT-008 |
| TC-004 | Leave request and approval | Annual leave policy (illustrative 18 days/year), balance 10; holiday on 2027-08-11 (Wed) | Request 2027-08-09 to 2027-08-13 | 1. Employee submits. 2. Line Manager approves | Duration 4 days; balance 6 after approval; transactions listed; attendance shows Leave 9, 10, 12, 13; payroll input shows 4 paid leave days | FR-LEV-004, FR-LEV-005, FR-LEV-006, FR-LEV-007, FR-LEV-014 |
| TC-005 | Attendance correction | Device check-in 08:20 on 2027-08-02 | Correction to 08:00 with reason “device queue” | 1. Employee requests. 2. Manager approves | Record version 2 with 08:00 and correction link; version 1 and raw event unchanged; late minutes recalculated; audit events | FR-ATT-008, FR-ATT-009 |
| TC-006 | Overtime calculation | Fictitious rule ILL-OT-ORD multiplier 1.5 active; hourly base = basic ÷ 208; basic 720.00 USD | 2 h 10 min recorded on ordinary day; 15-min rounding down; manager approves 2 h | 1. Process attendance. 2. Approve. 3. Calculate payroll | Recorded 2 h 0 min; approved 2 h; payroll-eligible 2 h; overtime item = 720 ÷ 208 × 1.5 × 2 = 10.38 USD with rule version trace | FR-OVT-002, FR-OVT-005, FR-OVT-006, FR-OVT-007, FR-OVT-008 |
| TC-007 | Salary change effective mid-period | Basic 600.00; calendar-day proration; June 2027 | New basic 720.00 effective 2027-06-16 approved | 1. Calculate June payroll | Basic items 300.00 + 360.00 = 660.00; two segments in trace; salary history shows both versions | FR-SAL-002, FR-SAL-005, FR-SAL-008, FR-CAL-005 |
| TC-008 | New employee joining mid-period | Hire date 2027-06-11; basic 900.00; calendar-day proration | June 2027 run | 1. Calculate | Basic = 900 × 20/30 = 600.00; employee included; attendance expected from 11 June only | FR-PAY-002, FR-CAL-006, FR-LCY-008 |
| TC-009 | Employee termination mid-period | Last working day 2027-06-15; basic 900.00; outstanding items reviewed | June 2027 run | 1. Record termination (approved). 2. Calculate | Basic = 900 × 15/30 = 450.00; employee excluded from July; final pay review items applied only as approved; access deactivated after effective date | FR-LCY-008, FR-ONB-006, FR-ONB-010, FR-CAL-006 |
| TC-010 | Payroll calculation | Worked example inputs (Section 15.14) with fictitious rules ILL-SSC-EE/ER and ILL-TAX-01 | Employee E-00125 June 2027 | 1. Create run. 2. Calculate | Gross 817.15; deductions 81.38; net 735.77; employer contributions 24.51; traces show versions; totals reconcile | FR-PAY-001, FR-PAY-005, FR-CAL-001, FR-CAL-002, FR-CAL-014, FR-STA-003, FR-STA-010 |
| TC-011 | Payroll approval | Run Calculated with no blocking exceptions; two-level approval (HR Director, Finance above 50,000 USD) | Run total net 85,380.00 | 1. Payroll Manager submits. 2. HR Director approves. 3. Finance approves | Status Submitted → Approved after both levels; approvals recorded; preparer cannot approve (403) | FR-PAY-008, FR-PAY-009 |
| TC-012 | Prevention of duplicate payroll runs | Regular run for 2027-05, calendar MONTHLY exists (Calculated) | 50 parallel POST /payroll/runs requests with different idempotency keys | 1. Send requests concurrently | Exactly one regular run exists; others receive 409 DUPLICATE_PAYROLL_RUN; database partial unique index enforced | FR-PAY-001 |
| TC-013 | Payroll finalization | Run Approved | Finalizer = Payroll Manager who did not prepare | 1. Finalize with re-authentication | Status Finalized; results hash stored; payment status Payment Pending; payslip job queued; subsequent edits rejected | FR-PAY-010, FR-PAY-011, FR-PPM-006 |
| TC-014 | Recalculation before finalization | Run Calculated; attendance correction approved after calculation | Employee E-00419 | 1. Observe Stale flag. 2. Try submit. 3. Recalculate employee. 4. Submit | Step 2 rejected (RUN_STALE); after recalculation submit succeeds; attempt history kept | FR-PAY-007 |
| TC-015 | Adjustment after finalization | May run Finalized; error: transport allowance omitted (100.00) for E-00125 | Adjustment in June run, origin May | 1. Try to edit May item. 2. Create adjustment. 3. Approve and finalize June | Step 1 rejected (RUN_FINALIZED); June payslip shows “Transport (adjustment for 2027-05) 100.00”; May unchanged; RPT-39 lists adjustment | FR-PAY-012, FR-CAL-015 |
| TC-016 | Payslip access restrictions | Payslips for employees A and B published | Employee A session; HR Officer without payslip permission | 1. A requests B’s payslip ID. 2. HR Officer requests A’s payslip. 3. A downloads own | 1 and 2 return 404/403 and are logged; 3 succeeds with signed URL expiring in ≤ 5 minutes; download logged | FR-PSL-005, FR-PSL-006, FR-PSL-010 |
| TC-017 | Statutory rule version changes | ILL-TAX-01 v1 active from 2027-01-01; May finalized | v2 (different brackets) effective 2027-06-01 verified and approved | 1. Activate v2. 2. Calculate June. 3. Reissue May payslip | June uses v2; May results and payslip unchanged and show v1; overlapping v3 effective 2027-05-01 rejected | FR-STA-004, FR-STA-008, FR-STA-009 |
| TC-018 | Payroll payment failure | Batch of 50 exported; status file marks 2 rejected | Rejection reason “account closed” | 1. Import status. 2. Correct bank account (approved). 3. Reissue | Run Partially Paid; failed payments recorded with reason; reissue linked; after success run Paid; reconciliation zero difference | FR-PPM-006, FR-PPM-007, FR-PPM-009, FR-PPM-010 |
| TC-019 | Branch data isolation | HR Officer scoped to Branch A; employee E-00900 in Branch B | — | 1. Search directory. 2. GET /employees/E-00900. 3. Export RPT-01 | E-00900 not listed; 404 on direct access; export contains Branch A only | FR-AUTH-013, FR-EMP-014, FR-RPT-008 |
| TC-020 | Audit trail integrity | Audit chain populated | — | 1. Perform finalize, salary change, export. 2. Attempt UPDATE on audit_logs as app role. 3. Tamper a row as superuser in test. 4. Run verification | Events recorded with before/after; UPDATE denied; verification job detects tampered row and alerts | FR-AUTH-011, FR-DOC-007 |
| TC-021 | Overnight shift attribution | Shift 22:00–06:00; period ends 2027-05-31 | Check-in 2027-05-31 21:55, check-out 2027-06-01 06:05 | 1. Process attendance | Work date 2027-05-31; 8 h in May period; night minutes calculated | FR-SHF-012, FR-ATT-002 |
| TC-022 | Duplicate attendance event | Event DEV7-1001 received | Same payload resent 3 times | 1. Send events | One valid event; duplicates stored as Duplicate; worked hours unchanged | FR-ATT-007, FR-ATT-012 |
| TC-023 | Negative net pay | Gross 200.00; authorised deductions 260.00 | — | 1. Calculate. 2. Approve deferral of loan instalment | NEGATIVE_NET_PAY blocks submission; after deferral net ≥ 0 and loan schedule extended | FR-CAL-011, FR-PAY-006 |
| TC-024 | Loan deduction authorisation | Approved loan without authorisation | Instalment 50.00 | 1. Calculate. 2. Record authorisation. 3. Recalculate | First calculation: no deduction, warning; after authorisation: deduction applied | FR-LON-003, FR-LON-005, FR-CAL-013 |
| TC-025 | Retroactive salary adjustment | April and May finalized; basic 800.00 | Increase to 880.00 effective 2027-04-01 approved 2027-06-05 | 1. Calculate June | Adjustment items +80.00 (April) and +80.00 (May) with origin periods; statutory items recalculated per verified retro treatment using original rule versions | FR-SAL-012, FR-CAL-010, FR-CON-010 |
| TC-026 | Leave cancellation after finalization | 2 unpaid leave days deducted in finalized May | Cancellation approved in June | 1. Cancel leave | May unchanged; adjustment proposal +2 days pay in June; balance restored if applicable | FR-LEV-011 |
| TC-027 | Khmer payslip PDF | Bilingual template; employee with Khmer name and Khmer component labels | — | 1. Generate payslip. 2. Extract text. 3. Native-speaker review | Text extractable; correct shaping of subscripts and vowels; layout within one A4 page | FR-PSL-002, FR-PSL-003 |
| TC-028 | Import cannot overwrite finalized payroll | May finalized | Salary input import rows effective May | 1. Upload and validate | Rows rejected with PERIOD_FINALIZED; no changes | FR-IMP-012, FR-IMP-003 |
| TC-029 | Self-approval prevention | Line Manager with own leave, overtime and salary change request | — | 1. Attempt approvals | All rejected with SOD_VIOLATION; routed to next approver | FR-LEV-006, FR-OVT-005, FR-SAL-007 |
| TC-030 | Finalized immutability in database | Finalized run | Direct SQL UPDATE/DELETE as application role | 1. Execute statements | Trigger raises RUN_FINALIZED; no change; hash verification passes | FR-PAY-010, FR-PAY-011 |
| TC-031 | Payroll reconciliation and reports | Finalized run of 120 employees | — | 1. Generate RPT-27, RPT-28, RPT-38 | Totals equal run totals; reconciliation Pass; any injected mismatch shows Fail | FR-PAY-014, FR-RPT-009, FR-PPM-010 |
| TC-032 | Rounding and precision | USD and KHR employees; amounts producing .005 and riel fractions | — | 1. Calculate | Half-up rounding to 0.01 USD and 1 riel (or 100 riel if configured); no float artefacts; rounding traced | FR-CAL-003, FR-CAL-004, FR-PCF-009 |
| TC-033 | Idempotent payroll actions | Run Draft | Same calculate request sent twice with same key; finalize retried after timeout | 1. Send requests | One job; second returns stored response; finalize retry returns original result | FR-PAY-007, FR-PAY-010 |
| TC-034 | Access revocation on termination | Payroll Officer terminated effective in 14 days | — | 1. Record termination. 2. Check roles. 3. Advance clock to effective date | Payroll roles removed immediately; self-service until last day; login fails after | FR-ONB-009, FR-LCY-006, FR-AUTH-004 |
| TC-035 | Department manager scope | Manager of D-SALES | Employees in D-SALES and D-OPS | 1. List attendance, leave, profiles | Only D-SALES (and sub-units) visible; no salary fields | FR-ESS-012, FR-AUTH-013 |
| TC-036 | Backup restore with payroll verification | Production-like staging with finalized runs | Point-in-time target | 1. Restore. 2. Run verification | RTO ≤ 4 h; RPO ≤ 15 min; payroll totals and hashes match; audit chain valid | FR-PAY-016 |
| TC-037 | Bank details change control | Employee requests new account 3 days before payment date | — | 1. Submit change. 2. Approve by Payroll Manager | Change pending until approval; employee notified; alert raised for change near payment; payment uses approved account only | FR-EMP-008, FR-EMP-013, FR-ESS-008 |
| TC-038 | Statutory rule activation control | Draft rule version without verification reference | — | 1. Request activation. 2. Add reference and tests. 3. Same user approves. 4. Second user approves | Steps 1 and 3 rejected; activation succeeds at step 4 | FR-STA-005, FR-STA-006, FR-STA-007 |

## 18.3 Payroll Coverage Check

| Critical area | Test cases | Acceptance tests |
| --- | --- | --- |
| Run lifecycle, duplicates, SoD, finalization, immutability | TC-011, TC-012, TC-013, TC-014, TC-030, TC-033 | AT-PAY-01 to AT-PAY-05 |
| Calculation (gross, deductions, net, proration, joiners, leavers, rounding, negative net, retro) | TC-007, TC-008, TC-009, TC-010, TC-023, TC-025, TC-032 | AT-CAL-01 to AT-CAL-04, AT-SAL-01 |
| Statutory rules | TC-010, TC-017, TC-038 | AT-STA-01 to AT-STA-03 |
| Inputs (attendance, overtime, leave) | TC-004, TC-005, TC-006, TC-021, TC-022, TC-026 | AT-ATT-, AT-OVT-, AT-LEV-* |
| Corrections after finalization | TC-015, TC-025, TC-026 | AT-CON-03 |
| Payslips | TC-016, TC-027 | AT-PSL-01 to AT-PSL-03 |
| Payments and reconciliation | TC-018, TC-031 | AT-PPM-01 to AT-PPM-03 |
| Confidentiality | TC-003, TC-016, TC-019, TC-035, TC-037 | AT-EMP-02, AT-SAL-02, AT-DOC-01 |
| Audit and recovery | TC-020, TC-036 | — |

Every requirement in modules PAY, CAL, STA, SAL, PSL and PPM has at least one acceptance test (Section 19.2) or test case; the traceability matrix (Section 22.2) shows the mapping per requirement.

# 19. Acceptance Criteria

## 19.1 Overall Acceptance Criteria

| ID | Criterion | Measurable condition | Verification method |
| --- | --- | --- | --- |
| AC-01 | Employee identifiers cannot be duplicated within their configured scope | 0 duplicates accepted through UI, API, import or direct insert | TC-002; database constraint test |
| AC-02 | Unauthorized users cannot access salary information | 100 % of salary endpoints and fields denied without permission; attempts logged | TC-003; automated permission matrix |
| AC-03 | Employees can view only their own payslips unless additional permissions are granted | 0 cross-employee payslip access | TC-016; AT-PSL-01 |
| AC-04 | Leave balances update according to approved leave policies | Balance equals transaction sum; durations per policy counting | TC-004; AT-LEV-02, AT-LEV-03; RPT-21 check |
| AC-05 | Attendance corrections preserve the original values and audit history | Original events and prior versions retrievable after every correction | TC-005; AT-ATT-01 |
| AC-06 | Payroll calculations use the correct effective-dated salary components | Mid-period change, joiner and leaver cases match expected values | TC-007, TC-008, TC-009; payroll case suite |
| AC-07 | Payroll totals reconcile with employee-level payroll results | 0 differences between run totals, register and payments | TC-031; AT-PAY-05; AT-RPT-01 |
| AC-08 | Finalized payroll cannot be silently edited or deleted | All API and database modification attempts rejected; hash unchanged | TC-013, TC-030; AT-PAY-03 |
| AC-09 | Payroll adjustments preserve the original finalized payroll | Corrections appear as linked adjustments; original unchanged | TC-015, TC-025 |
| AC-10 | Payroll rules have effective dates and version history | Every rule and component has versions; overlap rejected; history intact | TC-017; AT-PCF-01, AT-STA-03 |
| AC-11 | Payroll payment status is distinct from payroll finalization | Finalized runs show Payment Pending until payments recorded | TC-013, TC-018; AT-PPM-01 |
| AC-12 | Payroll reports use the correct payroll period and show run status | Header shows period, run IDs and status; draft watermark for non-finalized | AT-RPT-02; report review |
| AC-13 | Khmer text renders correctly in supported PDFs | Native-speaker review passes for payslip, contract and report samples; text extractable | TC-027; AT-PSL-02 |
| AC-14 | Critical HR and payroll actions are recorded in the audit trail | 100 % of listed events (Section 17.6) produce entries; tampering detected | TC-020 |
| AC-15 | Duplicate payroll runs are prevented | 0 duplicate regular runs under 50 concurrent requests | TC-012; AT-PAY-01 |
| AC-16 | Separation of duties is enforced for payroll and approvals | 0 self-approvals outside reduced-SoD mode; reduced-SoD cases listed in RPT-48 | TC-011, TC-029; AT-PAY-02 |
| AC-17 | Statutory rules are used only after verification and approval | Activation impossible without verification reference, tests and second approver | TC-038; AT-STA-01 |
| AC-18 | Branch and department data isolation is enforced | 0 out-of-scope records returned | TC-019, TC-035 |
| AC-19 | Payroll calculations are reproducible | Nightly verification of finalized sample shows 100 % identical results | NFR-ACC-004 verification job report |
| AC-20 | Parallel payroll runs reconcile with the existing process | Two consecutive periods with all differences explained and accepted | Parallel run report signed by Payroll Manager and Finance |

## 19.2 Module Acceptance Criteria

Given-When-Then criteria per module. They are specifications for future tests; none has been executed. Amounts and rates are illustrative.

### 19.2.1 Authentication and User Management (AUTH)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-AUTH-01 | Lockout after failures | a lockout threshold of 5 failures in 15 minutes | a user enters a wrong password 5 times | the account is locked for the configured period, a lockout event is logged and the user is notified | FR-AUTH-009, FR-AUTH-011 |
| AT-AUTH-02 | No self-grant | an administrator without the payroll.approve permission | the administrator assigns the Payroll Manager role to their own account | the request is rejected with 403 and a security alert is logged | FR-AUTH-006, FR-AUTH-007 |
| AT-AUTH-03 | Single account per employee | employee E-0001 already linked to an active account | an administrator creates another account linked to E-0001 | the request is rejected with a validation error | FR-AUTH-012 |
| AT-AUTH-04 | Deactivation revokes access | a user with two active sessions | the account is deactivated | both sessions are revoked and the next API call returns 401 | FR-AUTH-004, FR-AUTH-008 |

### 19.2.2 Company and Organization Management (ORG)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-ORG-01 | Cycle prevention | department D1 reports to D2 | a user sets D2 to report to D1 | the change is rejected with HIERARCHY_CYCLE | FR-ORG-003, FR-ORG-006 |
| AT-ORG-02 | Holiday not hard-coded | no holiday calendar for next year | payroll for January of next year is calculated | an exception “holiday calendar missing” is raised and the run cannot be submitted | FR-ORG-010 |
| AT-ORG-03 | Cost allocation total | an employee allocated 60 % to CC-A | a user adds 50 % to CC-B | the save is rejected because allocations exceed 100 % | FR-ORG-007 |

### 19.2.3 Employee Management (EMP)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-EMP-01 | Duplicate employee ID | employee ID E-00125 exists in company C1 | a user creates another employee with ID E-00125 in C1 | the save is rejected with DUPLICATE_EMPLOYEE_ID | FR-EMP-002 |
| AT-EMP-02 | Salary and bank hidden from manager | a Department Manager with directory permission only | the manager opens a team member’s profile through the API | the response contains no salary or bank fields | FR-EMP-012, FR-EMP-008 |
| AT-EMP-03 | Effective-dated transfer | an employee in department D1 | a transfer to D2 effective 16 March is saved | reports for 10 March show D1 and for 20 March show D2; history shows both | FR-EMP-006, FR-EMP-010 |
| AT-EMP-04 | Disabled optional field | date of birth disabled for the company | an employee import file contains a date-of-birth column | the column is rejected and nothing is stored | FR-EMP-005 |

### 19.2.4 Recruitment and Applicant Tracking (REC)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-REC-01 | Vacancy requires approval | a requisition in status Submitted | a recruiter tries to publish a vacancy from it | the action is rejected until the requisition is Approved | FR-REC-001, FR-REC-002, FR-REC-003 |
| AT-REC-02 | Conversion copies minimal data | an accepted offer | the candidate is converted | an employee in status Onboarding and a draft contract exist; interview feedback is not copied to the employee record | FR-REC-013 |
| AT-REC-03 | Retention anonymisation | a rejected applicant with retention ending yesterday and no consent | the nightly job runs | personal fields are anonymised, CV files are deleted and the action is audited | FR-REC-012 |

### 19.2.5 Onboarding and Offboarding (ONB)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-ONB-01 | Checklist from template | an onboarding template with 8 tasks for full-time staff | a full-time employee is created | a checklist with 8 tasks, owners and due dates is created | FR-ONB-001, FR-ONB-002 |
| AT-ONB-02 | Termination removes privileges | a Payroll Officer with an active account | HR records a termination effective in 14 days | payroll roles are removed immediately, self-service remains until the last working day and the account is deactivated on the effective date | FR-ONB-006, FR-ONB-009 |
| AT-ONB-03 | Final pay blocked by open review | a separation with the advance review task open | the Payroll Manager tries to finalize the run including the employee | finalization is blocked with OPEN_OFFBOARDING_ITEMS | FR-ONB-010, FR-ONB-011 |

### 19.2.6 Employment Contracts (CON)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-CON-01 | Overlap prevented | an active open-ended contract from 1 Jan | a new contract starting 1 June is saved without ending the first | the save is rejected with CONTRACT_OVERLAP | FR-CON-001, FR-CON-006 |
| AT-CON-02 | Previous terms preserved | a contract with salary 800 USD | an amendment to 900 USD effective 1 May is approved | versions show 800 until 30 April and 900 from 1 May; the April payslip still shows 800 | FR-CON-006, FR-CON-008 |
| AT-CON-03 | Retroactive amendment | March payroll finalized | an amendment effective 1 March is approved on 10 April | March is unchanged and a proposed retroactive adjustment appears in the April run | FR-CON-010 |

### 19.2.7 Employee Status and Lifecycle (LCY)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-LCY-01 | Invalid transition | an employee in status Terminated | a user sets status Active | the change is rejected; only a rehire creates a new employment period | FR-LCY-001 |
| AT-LCY-02 | Mid-period leaver eligibility | monthly period 1–31 May and last working day 15 May | payroll is calculated | the employee is included with salary prorated to 15 May and is excluded from June | FR-LCY-008 |
| AT-LCY-03 | Status at date | an employee Active until 30 April and Resigned from 1 May | headcount as at 30 April is run | the employee is counted as Active | FR-LCY-002, FR-LCY-011 |

### 19.2.8 Attendance Management (ATT)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-ATT-01 | Correction preserves original | a record with check-in 08:20 from a device | a correction to 08:00 is approved | the record version 2 shows 08:00 with a link to the correction; version 1 and the raw event 08:20 remain visible to authorised users | FR-ATT-008, FR-ATT-009 |
| AT-ATT-02 | Duplicate device event | an event with source ID DEV7-1001 already received | the same event is received again | the API returns the existing event ID and the daily hours are unchanged | FR-ATT-007, FR-ATT-012 |
| AT-ATT-03 | Missing punch not assumed | a check-in at 08:00 and no check-out | daily processing runs | the record is Incomplete, worked hours are not calculated and the manager is notified | FR-ATT-006 |
| AT-ATT-04 | Lock after cut-off | attendance for May approved and cut-off passed | a manager edits a May record | the change is rejected; a correction is possible only via payroll adjustment workflow | FR-ATT-011 |

### 19.2.9 Work Schedules and Shift Management (SHF)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-SHF-01 | Overnight attribution across periods | a monthly period ending 31 May and a shift 31 May 22:00 to 1 June 06:00 | attendance and payroll are processed | all 8 hours belong to work date 31 May and the May period | FR-SHF-012 |
| AT-SHF-02 | Overlap prevented | an employee assigned shift 08:00–17:00 on 3 June | a second shift 16:00–22:00 on 3 June is assigned | the assignment is rejected with SHIFT_OVERLAP | FR-SHF-006 |
| AT-SHF-03 | Swap requires approval | employees A and B agree to swap 5 June | the manager has not approved | rosters are unchanged and attendance is evaluated against the original shifts | FR-SHF-010 |

### 19.2.10 Leave Management (LEV)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-LEV-01 | Balance check | an annual leave balance of 3 days and negative balance not allowed | an employee requests 5 working days | submission is rejected with INSUFFICIENT_LEAVE_BALANCE | FR-LEV-004, FR-LEV-007 |
| AT-LEV-02 | Holiday excluded | a request Monday–Friday with a public holiday on Wednesday and working-day counting | the duration is calculated | the duration is 4 days | FR-LEV-005 |
| AT-LEV-03 | Approval updates balance and attendance | a pending 2-day request and balance 10 | the line manager approves | the balance is 8, a “taken” transaction exists and attendance shows Leave on both days | FR-LEV-006, FR-LEV-007, FR-LEV-014 |
| AT-LEV-04 | Cancellation after payroll | unpaid leave in May already deducted in finalized May payroll | the leave is cancelled in June | May is unchanged and an adjustment proposal to repay the deduction appears in June | FR-LEV-011 |

### 19.2.11 Overtime Management (OVT)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-OVT-01 | Recorded vs approved | recorded overtime of 2 h 10 min with 15-minute rounding down | the manager approves 1 h 30 min | recorded shows 2 h 0 min, approved 1 h 30 min and payroll-eligible 1 h 30 min | FR-OVT-002, FR-OVT-005, FR-OVT-007 |
| AT-OVT-02 | Unverified rule blocks pay | a holiday overtime rule with status Draft | payroll is calculated for an employee with approved holiday overtime | the employee gets exception RULE_NOT_ACTIVE and the run cannot be submitted | FR-OVT-006, FR-OVT-008 |
| AT-OVT-03 | No self-approval | a Line Manager with own overtime | the manager approves their own overtime | the action is rejected; approval goes to the next level | FR-OVT-005 |

### 19.2.12 Payroll Configuration (PCF)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-PCF-01 | Active version immutable | component TRANSPORT version 2 active | a user edits the amount of version 2 | the request is rejected; the user must create version 3 | FR-PCF-008 |
| AT-PCF-02 | Second approver | version 3 drafted by Payroll Manager A | A approves version 3 | approval is rejected; another authorised user must approve | FR-PCF-008 |
| AT-PCF-03 | Circular formula | component X defined as 0.1 × Y | Y is defined as X + 10 | validation fails with CIRCULAR_REFERENCE | FR-PCF-007 |

### 19.2.13 Salary Structure Management (SAL)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-SAL-01 | Mid-period change proration | basic salary 600 USD changing to 720 USD effective 16 June and calendar-day proration | June payroll is calculated | basic earnings are 660.00 USD with two lines showing 15 days each | FR-SAL-008 |
| AT-SAL-02 | Unauthorised salary access | a Line Manager without salary permission | the manager requests /employees/{id}/salary-assignments | the API returns 403 and the attempt is logged | FR-SAL-006 |
| AT-SAL-03 | History preserved | three salary versions | an authorised user views salary history | all three versions with dates, reasons and approvers are shown; none can be edited | FR-SAL-005 |

### 19.2.14 Payroll Processing (PAY)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-PAY-01 | Duplicate regular run prevented | a regular run for May 2027, calendar MONTHLY-KH, in status Calculated | a user creates another regular run for the same period and calendar | the request is rejected with 409 DUPLICATE_PAYROLL_RUN | FR-PAY-001 |
| AT-PAY-02 | Preparer cannot approve | a run prepared and submitted by user P | user P approves the run | the request is rejected with 403 SOD_VIOLATION | FR-PAY-009 |
| AT-PAY-03 | Finalized immutable | a finalized run | any user attempts to recalculate or edit an item | the request is rejected with 409 RUN_FINALIZED and the content hash is unchanged | FR-PAY-010, FR-PAY-011 |
| AT-PAY-04 | Stale after input change | a run in Calculated | an attendance correction is approved for an included employee | the run is marked Stale and cannot be submitted until recalculated | FR-PAY-007 |
| AT-PAY-05 | Totals reconcile | a calculated run of 120 employees | the run is submitted | the system verifies run gross, deductions and net equal the employee sums; a mismatch blocks submission | FR-PAY-014 |

### 19.2.15 Payroll Calculation Rules (CAL)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-CAL-01 | Unpaid leave deduction | basic salary 900 USD, 30-day calendar method and 2 approved unpaid leave days | payroll is calculated | unpaid leave deduction is 60.00 USD shown as a separate line | FR-CAL-007 |
| AT-CAL-02 | Negative net pay blocked | gross 200 USD and authorised deductions 260 USD | payroll is calculated | a blocking NEGATIVE_NET_PAY exception is raised and net pay is not finalized until the deferral is approved | FR-CAL-011 |
| AT-CAL-03 | Deduction without authorisation | a deduction component “uniform” with no authorisation record for the employee | payroll is calculated | the deduction is not applied and a warning is raised | FR-CAL-013 |
| AT-CAL-04 | Deterministic result | a calculated employee result | the calculation is repeated with the same snapshot and versions | all lines and totals are identical | FR-CAL-014, FR-CAL-016 |

### 19.2.16 Payroll Tax and Statutory Contributions (STA)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-STA-01 | Activation needs verification | a rule version in Draft without verification reference | a user requests activation | the request is rejected with VERIFICATION_REQUIRED | FR-STA-005, FR-STA-006 |
| AT-STA-02 | History preserved after change | May payroll finalized with ILL-TAX-01 v1 and v2 effective 1 June | the May payslip is reissued in July | the payslip shows amounts calculated with v1, identical to the original | FR-STA-008, FR-STA-009 |
| AT-STA-03 | No overlap | ILL-TAX-01 v2 effective from 1 June with no end date | v3 is created effective 1 May | validation fails with OVERLAPPING_VERSION | FR-STA-004 |

### 19.2.17 Payslip Generation (PSL)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-PSL-01 | Own payslip only | employee A authenticated | A requests the payslip ID of employee B | the API returns 404 and the attempt is logged | FR-PSL-005, FR-PSL-006, FR-PSL-010 |
| AT-PSL-02 | Khmer rendering | a bilingual template and employee name in Khmer | the payslip is generated | the PDF text layer contains the Khmer name and a visual check shows correct subscript and vowel rendering | FR-PSL-002, FR-PSL-003 |
| AT-PSL-03 | Reissue keeps original | payslip version 1 issued | a reissue is approved for a corrected department label | version 2 is marked Reissued; version 1 remains accessible to payroll users; amounts are identical | FR-PSL-008 |

### 19.2.18 Payroll Payment Management (PPM)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-PPM-01 | Finalization is not payment | a run finalized today | an employee views the payslip | payment status shows “Pending” until a payment is recorded | FR-PPM-006 |
| AT-PPM-02 | Failed payment | a batch of 50 payments exported | the bank status import marks 2 as rejected | the run is Partially Paid, the 2 payments are Failed with reasons and the outstanding amount equals their net pay | FR-PPM-007, FR-PPM-009, FR-PPM-010 |
| AT-PPM-03 | No double inclusion | employee E in active batch B1 | a user creates batch B2 including E for the same run | E is excluded from B2 with a warning | FR-PPM-013 |

### 19.2.19 Employee Advances and Loans (LON)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-LON-01 | Deduction requires authorisation | an approved loan without deduction authorisation | payroll is calculated | no instalment is deducted and a warning MISSING_DEDUCTION_AUTHORISATION is raised | FR-LON-003, FR-LON-005 |
| AT-LON-02 | Balance reconciliation | a loan of 300 USD with 3 instalments of 100 | two payroll runs are finalized | the outstanding balance is 100.00 and the history shows two repayments | FR-LON-005, FR-LON-006, FR-LON-009 |

### 19.2.20 Benefits Management (BEN)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-BEN-01 | Contribution to payroll | an employee enrolled in plan H1 with contribution 5 USD | payroll is calculated | a deduction line “H1 contribution” of 5.00 USD appears and employer cost is reported, not paid as earnings | FR-BEN-004, FR-BEN-006 |

### 19.2.21 Performance Management (PRF)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-PRF-01 | Confidentiality | a review of employee A by manager M | peer employee B requests the review | the API returns 404 | FR-PRF-008 |
| AT-PRF-02 | Rating scale | a 1–5 scale | a manager submits rating 6 | validation fails | FR-PRF-005, FR-PRF-010 |

### 19.2.22 Training and Development (TRN)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-TRN-01 | Expiry reminder | a certification expiring in 30 days and reminder at 30 days | the nightly job runs | the employee and manager receive a reminder | FR-TRN-004 |

### 19.2.23 Employee Self-Service Portal (ESS)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-ESS-01 | Controlled record protection | an employee authenticated | the employee sends PATCH to their attendance record or payroll item | the API returns 403 and nothing changes | FR-ESS-011 |
| AT-ESS-02 | Bank change via request | an employee changes bank account in self-service | the request is submitted | the bank details remain unchanged until HR approval and the employee is notified of both submission and decision | FR-ESS-008 |

### 19.2.24 HR Documents and File Management (DOC)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-DOC-01 | Restricted document access | a medical certificate classified Restricted | a Line Manager without Restricted permission requests it | the API returns 404 and the attempt is logged | FR-DOC-004, FR-DOC-007 |
| AT-DOC-02 | File validation | an upload of an .exe renamed to .pdf | the upload is processed | it is rejected as an invalid file type | FR-DOC-008 |

### 19.2.25 Notifications and Reminders (NTF)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-NTF-01 | No salary in email | payslip notification enabled by email | payslips are published | the email contains a link and no amounts | FR-NTF-007, FR-NTF-012 |
| AT-NTF-02 | Escalation | a leave request pending for 48 hours and escalation after 48 hours | the scheduler runs | the next approver is notified and the escalation is logged | FR-NTF-003 |

### 19.2.26 HR Dashboard (DSH)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-DSH-01 | Payroll widgets hidden | an HR Officer without salary permission | the officer opens the dashboard | no payroll amount widgets are returned by the API | FR-DSH-003, FR-DSH-006 |

### 19.2.27 Reports (RPT)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-RPT-01 | Payroll register reconciles | a finalized run with 120 employees | the payroll register is generated | totals equal the run totals and the reconciliation indicator shows Pass | FR-RPT-004, FR-RPT-009 |
| AT-RPT-02 | Report identifies period and status | a run in status Approved | the payroll summary is exported to PDF | the header shows period, run ID and status “Approved – not finalized” | FR-RPT-006 |
| AT-RPT-03 | Export logged | an HR Manager with export permission | the employee directory is exported to Excel | an export log entry with filters and row count is recorded | FR-RPT-010 |

### 19.2.28 Import and Export (IMP)

| Test ID | Scenario | Given | When | Then | Requirements |
| --- | --- | --- | --- | --- | --- |
| AT-IMP-01 | Finalized payroll protected | May payroll finalized | a user imports salary inputs effective in May | all May salary rows are rejected with PERIOD_FINALIZED | FR-IMP-012 |
| AT-IMP-02 | Duplicate in file | an employee import file with E-00200 twice | the file is validated | both rows are flagged and the batch cannot be committed until fixed | FR-IMP-001, FR-IMP-009 |
| AT-IMP-03 | Rollback | an employee import batch with no dependent records | the user rolls back | the created employees are voided and the batch status is Rolled Back | FR-IMP-011 |

# 20. Implementation Roadmap

The roadmap is a proposal. Durations are indicative for a team of about 2 backend developers, 2 frontend developers, 1 QA engineer, 1 business analyst/payroll specialist (part-time) and 1 DevOps engineer (part-time); they are not commitments and depend on decisions in Section 21.5. Phases 1 to 4 form the MVP.

| Phase | Name | Indicative duration | MVP |
| --- | --- | --- | --- |
| 1 | Foundation | 8–10 weeks | Yes |
| 2 | Attendance and Leave | 8 weeks | Yes |
| 3 | Payroll Foundation | 10–12 weeks | Yes |
| 4 | Payroll Payments and Controls | 6–8 weeks | Yes |
| 5 | Advanced HR | 10–12 weeks | No |
| 6 | Advanced Integrations | 8–12 weeks (per integration) | No |

## 20.1 Phase 1 — Foundation

| Element | Content |
| --- | --- |
| Objectives | Secure platform and authoritative employee records |
| Features | Project setup, CI/CD, environments; authentication, MFA, sessions (AUTH); roles, permissions, scopes, SoD framework; company and organisation settings, holiday and payroll calendars (ORG); employee management including assignments, bank accounts (EMP); contracts (CON); lifecycle (LCY); documents (DOC); audit trail; employee and structure import (IMP); separation recording |
| Dependencies | D-01, D-02, D-11, D-16, D-17, D-18, D-20 decided; hosting provisioned; Khmer translations resource |
| Deliverables | Running staging environment; modules above; permission matrix; data dictionary; migration of employee master data (trial) |
| Testing requirements | Unit and API tests; permission matrix tests; TC-001, TC-002, TC-003, TC-019, TC-020; security scans |
| Acceptance criteria | AC-01, AC-02, AC-14, AC-18 |
| Risks | RK-06 (missing records), RK-10 (data exposure), RK-15 (data migration quality) |

## 20.2 Phase 2 — Attendance and Leave

| Element | Content |
| --- | --- |
| Objectives | Reliable time and leave inputs for payroll |
| Features | Attendance events (manual, self-service, file import), daily processing, corrections, approvals and cut-off (ATT); schedules and shifts including overnight (SHF); leave types, policies, balances, requests, approvals, accruals (LEV); overtime recording and approval (OVT); self-service portal core (ESS); notifications in-app (NTF); attendance and leave reports |
| Dependencies | Leave policies (D-06) and overtime rules (D-07) decided; legal items V-04, V-05 verified for configuration; attendance source decided (D-05) |
| Deliverables | Time and leave modules; ESS; RPT-12 to RPT-26 |
| Testing requirements | TC-004, TC-005, TC-021, TC-022, TC-026, TC-029; usability test of ESS on mobile |
| Acceptance criteria | AC-04, AC-05 |
| Risks | RK-05 (incorrect attendance), RK-07 (incorrect leave balances), RK-14 (integration failures) |

## 20.3 Phase 3 — Payroll Foundation

| Element | Content |
| --- | --- |
| Objectives | Accurate, controlled, reproducible monthly payroll |
| Features | Payroll configuration (PCF), salary structures (SAL), calculation engine (CAL), statutory rules engine with verification workflow (STA), payroll runs to finalization (PAY), payslips in EN/KM (PSL), payroll reports RPT-27 to RPT-37 |
| Dependencies | D-03, D-04, D-08, D-13, D-14, D-15 decided; statutory rules verified by a qualified professional (V-01 to V-03); expert-validated payroll test cases prepared |
| Deliverables | Engine, runs, approvals, payslips; payroll case suite (≥ 150 cases) |
| Testing requirements | TC-006 to TC-017, TC-023, TC-025, TC-027, TC-030, TC-032, TC-033, TC-038; first parallel run |
| Acceptance criteria | AC-03, AC-06, AC-07, AC-08, AC-10, AC-13, AC-15, AC-16, AC-17, AC-19 |
| Risks | RK-01 (formula errors), RK-02 (unverified rules), RK-12 (proration), RK-04 (duplicates) |

## 20.4 Phase 4 — Payroll Payments and Controls

| Element | Content |
| --- | --- |
| Objectives | Controlled payment, reconciliation and corrections; go-live readiness |
| Features | Payment batches, bank file export (CSV/bank format once confirmed), status import, failed payments, reconciliation (PPM); adjustments, supplemental and reversal runs; period close; payroll payment and adjustment reports; control exceptions report; dashboards (DSH); accounting journal export file; backup/restore drills |
| Dependencies | Bank file formats (DP-03, V-13); D-09 |
| Deliverables | Payment module; second parallel run; go-live runbook; trained users |
| Testing requirements | TC-015, TC-018, TC-024, TC-028, TC-031, TC-034, TC-036, TC-037; penetration test; performance test |
| Acceptance criteria | AC-09, AC-11, AC-12, AC-20 |
| Risks | RK-08 (failed payments), RK-11 (backups), RK-13 (post-finalization adjustments) |

## 20.5 Phase 5 — Advanced HR

| Element | Content |
| --- | --- |
| Objectives | Extend HR capabilities beyond core operations |
| Features | Recruitment (REC); full onboarding/offboarding checklists (ONB); benefits (BEN); advances and loans (LON) unless pulled into MVP; performance (PRF); training (TRN); email notifications; recruitment, training, performance, loans and benefits reports |
| Dependencies | D-12; loan and deduction rules verified (V-07); retention for applicants (V-10) |
| Deliverables | Modules above |
| Testing requirements | Module ATs; TC-024 if loans included |
| Acceptance criteria | Module acceptance tests in Section 19.2 for REC, ONB, BEN, LON, PRF, TRN |
| Risks | Scope growth; user adoption |

## 20.6 Phase 6 — Advanced Integrations

| Element | Content |
| --- | --- |
| Objectives | Reduce manual data transfer |
| Features | Biometric/RFID device connectors (per vendor); bank payment API (per bank); accounting system integration; advanced analytics; multi-company enhancements (row-level security, consolidated reporting); weekly/biweekly calendars if required; statutory filing formats once confirmed (V-11) |
| Dependencies | Vendor and bank documentation and sandboxes (DP-02, DP-03); D-05, D-09 |
| Deliverables | Integration adapters with monitoring |
| Testing requirements | Integration tests with vendor sandboxes; duplicate and failure handling tests (TC-022 pattern) |
| Acceptance criteria | Integration-specific criteria agreed per vendor/bank |
| Risks | RK-14 (integration failures); vendor capability gaps |

## 20.7 Minimum Viable Product

In the MVP (Phases 1–4): one company with multiple branches; users, roles, scopes and SoD; organisation and calendars; employee records, assignments, bank accounts and documents; contracts and lifecycle; separation recording and final-pay review; attendance (manual, self-service, file import of device exports), schedules and shifts; leave; overtime approval; monthly payroll with configurable components, verified statutory rules, approvals and finalization; adjustments; bilingual payslips; payment batches with CSV bank file and status import; self-service; core reports (headcount, attendance, leave, payroll register and summary, payment status, adjustments, control exceptions); audit trail; backups.

Deferred: recruitment, performance, training, benefits, advances and loans (unless the organisation already deducts loans through payroll at go-live — then LON moves into Phase 4), full onboarding checklists, device and bank APIs, accounting API, weekly/biweekly payroll, multi-company enhancements, advanced analytics.

Go-live gate: statutory rules verified and activated; two parallel payroll periods reconciled (AC-20); penetration test findings resolved; restore drill passed; HR, payroll and finance sign-off.

# 21. Risks and Assumptions

## 21.1 Risk Register

| Risk ID | Description | Probability | Impact | Mitigation | Responsible role |
| --- | --- | --- | --- | --- | --- |
| RK-01 | Incorrect payroll formulas produce wrong pay | Medium | High | Restricted formula language; second-person approval; simulation runs; ≥ 150 expert-validated cases; parallel runs; variance report | Payroll Manager |
| RK-02 | Unverified statutory rules (tax, social security) are used | Medium | High | No default values; verification reference and tests required for activation (BR-STA-002); professional review (V-01 to V-03); annual review of rules | Payroll Manager; external adviser |
| RK-03 | Unauthorised salary changes | Low | High | Approval workflow with SoD; thresholds; audit; variance alerts; access review | HR Director |
| RK-04 | Duplicate payroll processing or payment | Low | High | Unique regular run index; idempotency keys; unique live payment index; reconciliation | Payroll Manager |
| RK-05 | Incorrect attendance data (device errors, missing punches) | High | Medium | Duplicate detection; quarantine; no assumed times; manager approval before cut-off; correction workflow | Department managers; HR Officer |
| RK-06 | Missing or incomplete employee records | Medium | Medium | Mandatory fields; missing-document report; onboarding checklists; data migration validation | HR Manager |
| RK-07 | Incorrect leave balances | Medium | Medium | Ledger-based balances; policy versions; opening balance validation and sign-off; reports | HR Manager |
| RK-08 | Failed payroll payments | Medium | Medium | Payment status tracking; failure workflow; bank detail approval; employee notification | Finance Officer |
| RK-09 | Inaccurate historical salary records (migration or manual errors) | Medium | High | Migration reconciliation to last payroll; salary history immutable; corrections as new versions with reason | Payroll Manager |
| RK-10 | Confidential employee data exposure | Medium | High | Classification; field-level permissions; encryption; access logging; export controls; penetration test; masked non-production data | System Administrator; HR Director |
| RK-11 | Inadequate backups or failed restore | Low | High | Automated backups, off-site encrypted copies, quarterly restore tests with payroll verification | System Administrator |
| RK-12 | Incorrect mid-period salary proration | Medium | Medium | Configured method per component (D-13); test cases; trace on payslip review | Payroll Manager |
| RK-13 | Payroll adjustments after finalization cause confusion or errors | Medium | Medium | Linked adjustments with origin period; retro engine using original versions; adjustment report; approval | Payroll Manager |
| RK-14 | External attendance integration failures | High | Medium | File import fallback; idempotent ingestion; monitoring of last event per device; vendor testing before purchase | System Administrator |
| RK-15 | Poor data quality in migration from spreadsheets | High | Medium | Import validation, trial migrations, reconciliation reports, owner sign-off | HR Manager; Business Analyst |
| RK-16 | Legal requirements change after go-live (e.g., new rates or holidays) | High | Medium | Versioned, effective-dated configuration; responsible role monitors official announcements; change procedure with verification | Payroll Manager; HR Manager |

## 21.2 Assumptions

| ID | Assumption |
| --- | --- |
| A-01 | Initial deployment for one company with up to 5,000 employees and 20 branches (Workload W1); design target 20,000 employees |
| A-02 | Monthly payroll is the primary frequency; hourly and daily workers are paid within the monthly run |
| A-03 | Payroll currency is USD for most employees; some may be paid in KHR; exchange rates are entered or imported from an agreed source |
| A-04 | Employees have access to a smartphone or computer for self-service, or HR records requests on their behalf |
| A-05 | Attendance devices (if any) can export events to files or call an HTTP API |
| A-06 | Bank payments are made by uploading files to bank portals in the MVP |
| A-07 | Users have stable internet access; the system is online-only |
| A-08 | The organisation will provide policies (leave, overtime, allowances, deductions, approvals) and appoint owners for them |
| A-09 | A qualified tax/payroll adviser and an employment lawyer are available to verify items in Section 21.4 |
| A-10 | Historical payroll before go-live is not recalculated in HRMS; opening data (balances, year-to-date figures if needed) is imported |

## 21.3 Dependencies

| ID | Dependency | Needed for |
| --- | --- | --- |
| DP-01 | Verified statutory rules and test cases from adviser | Phase 3 activation of STA rules |
| DP-02 | Attendance device vendor documentation, SDK/API and test units | Device integration (Phase 6), file import format (Phase 2) |
| DP-03 | Bank file specifications, sandbox or test upload, status file format | Payment export and import (Phase 4, Phase 6 API) |
| DP-04 | Khmer translation and native-speaker review | UI, payslips and documents |
| DP-05 | Hosting environment, KMS/secret manager, email provider | Phase 1 |
| DP-06 | Clean employee, salary and leave data from current records | Migration and parallel runs |

## 21.4 Legal and Regulatory Items Requiring Professional Verification

No values or legal interpretations are provided in this SRS for these items. Each must be confirmed against current authoritative sources by a qualified professional before configuration is activated in production.

| ID | Item | Affects | Verify with |
| --- | --- | --- | --- |
| V-01 | Tax on salary: taxable income definition, residents/non-residents, rates, brackets, allowances/deductions (e.g., dependants), currency and exchange rate for calculation, treatment of bonuses and retroactive payments, rounding, filing and payment periods | STA, CAL, RPT-47 | Tax adviser |
| V-02 | Fringe benefits: whether and how benefits in kind or allowances are taxable and who bears tax | BEN, PCF, STA | Tax adviser |
| V-03 | Social security (National Social Security Fund) schemes, contribution bases, rates, ceilings, employee/employer shares, registration and reporting | STA, RPT-36, RPT-47 | Payroll adviser; NSSF guidance |
| V-04 | Working hours, overtime premiums and caps, night work definition, weekly rest, public holiday work, suspension rules | SHF, OVT, ATT, LCY | Employment lawyer |
| V-05 | Leave entitlements and conditions (annual, sick, maternity/paternity, special leave), accrual, carry-forward, encashment | LEV | Employment lawyer |
| V-06 | Termination and separation: notice, severance or seniority-related payments, final pay timing and components | ONB, CAL | Employment lawyer |
| V-07 | Permissible deductions from wages and limits; advances and loans; recovery of overpayments | CAL, LON, PPM | Employment lawyer |
| V-08 | Employment contract requirements: fixed-term and open-ended rules, renewals and maximum durations, probation limits | CON | Employment lawyer |
| V-09 | Wage payment frequency and timing, payslip content requirements, proration conventions where regulated | PCF, PSL, SAL | Employment lawyer; payroll adviser |
| V-10 | Personal data protection: lawful collection (including biometric data, gender, ID numbers), retention periods, data subject requests, cross-border hosting | EMP, ATT, DOC, REC, hosting | Legal counsel |
| V-11 | Statutory reporting and filing formats (tax, social security, labour ministry declarations) | RPT-47, Phase 6 | Tax and payroll adviser |
| V-12 | Minimum wage rules by sector, if applicable | SAL validation setting | Employment lawyer |
| V-13 | Bank file formats and payroll payment requirements of each bank | PPM | Banks |

## 21.5 Decisions Requiring Stakeholder Confirmation

| ID | Decision | Recommended default | Alternatives | Consequences | Owner |
| --- | --- | --- | --- | --- | --- |
| D-01 | Number of employees (now and in 3 years) | Plan for 5,000; design for 20,000 | Smaller (single server) or larger (more workers, partitioning) | Sizing, cost, performance tests | Owner |
| D-02 | Number of branches and whether branch-scoped HR officers are needed | Multi-branch with branch scopes | Single branch | Permission model and reporting complexity | HR Director |
| D-03 | Payroll frequency | Monthly for all; hourly/daily rates inside monthly run | Semi-monthly, biweekly or weekly for some groups (Phase 6) | More frequencies increase calendars, testing and payment effort | Payroll Manager |
| D-04 | Salary and allowance structures | Basic + configured fixed allowances by grade; structures documented per component with method and treatment | Fully individual packages | Standard structures simplify mass changes and validation | HR Director; Payroll Manager |
| D-05 | Attendance device integration | MVP: file import of device exports + self-service check-in; API connectors later | Immediate device API integration; manual only | Early integration adds vendor risk; manual only increases HR work | HR Manager; SYSADMIN |
| D-06 | Leave policies | Configure organisation’s current policies after legal verification (V-05); working-day counting | Calendar-day counting; different policies by category | Balances and payroll deductions depend on it | HR Director |
| D-07 | Overtime rules | Pre-approval optional, post-approval mandatory; 30-min minimum, 15-min rounding down; multipliers per verified rule | Pre-approval mandatory; different rounding | Cost control vs administrative effort | HR Director; Payroll Manager |
| D-08 | Required statutory payroll calculations | Configure only rules verified by adviser (V-01 to V-03) before go-live | Calculate statutory items outside HRMS temporarily (manual input) | Go-live may be delayed until verification; manual input increases risk | Payroll Manager; Finance |
| D-09 | Bank payment integration | CSV/bank-format file upload; status file import | Direct bank API (Phase 6); cash payments for some staff | API reduces manual work but needs bank cooperation | Finance |
| D-10 | Employee self-service scope | Profile view, leave, attendance view/corrections, schedule, payslips, contact updates, requests; no alumni access | Alumni access to payslips after leaving; mobile app | Wider scope improves service; alumni access extends data exposure | HR Director |
| D-11 | Language support | Full English and Khmer UI; bilingual payslips; Khmer contract templates | English UI with Khmer documents only | Translation effort vs adoption | HR Director |
| D-12 | Recruitment and performance in MVP | Deferred to Phase 5 (loans in MVP only if currently deducted via payroll) | Include in MVP | Including extends MVP by ~8–10 weeks | Owner |
| D-13 | Proration method | Calendar days for monthly fixed components | Working days; 30-day basis | Affects joiners, leavers, changes and unpaid leave; must match policy and law (V-09) | Payroll Manager |
| D-14 | Negative net pay handling | Defer lowest-priority deductions with approval | Pay zero and carry balance; manual recovery | Employee protection vs recovery speed (V-07) | Payroll Manager |
| D-15 | Payroll currency and exchange-rate source | USD default, KHR per employee option; rate from agreed official or bank source entered daily/monthly | KHR for all; dual-currency payslips | Statutory calculation currency (V-01) and payment files | Finance |
| D-16 | Employee ID format and scope | E- + 5 digits, unique per company | Per branch prefix; reuse of legacy IDs | Migration mapping; uniqueness scope | HR Manager |
| D-17 | Final permission matrix and reduced-SoD mode | Matrix in Section 4.3; reduced-SoD only for organisations with < 20 employees, with RPT-48 review | Strict SoD for all | Small organisations may lack staff for full SoD | Owner; HR Director |
| D-18 | Retention periods and optional field collection | Collect optional sensitive fields only with documented purpose; retention per legal advice | Collect broadly | Privacy risk vs convenience (V-10) | HR Director; legal counsel |
| D-19 | MFA and single sign-on | MFA mandatory for payroll, HR Director, Finance, admin roles; in-app auth | SSO with organisation identity provider; MFA for all | Security vs convenience; SSO adds integration | SYSADMIN |
| D-20 | Hosting | Managed cloud in a nearby region with encrypted backups in a second region | Local data centre; on-premises | Cost, operations effort, data-residency (V-10) | Owner; SYSADMIN |

# 22. Requirements Traceability Matrix

The matrix connects business objectives, requirements, business rules, use cases, database entities, API endpoints, UI screens, test cases and acceptance criteria. Section 22.1 traces each module to its design artefacts; Section 22.2 traces every functional requirement. Every critical payroll requirement (modules PAY, CAL, STA, PPM, SAL, PSL) is covered by at least one test case (TC) or acceptance test (AT); Section 18.3 lists the payroll coverage check. Non-functional requirements are traced to verification methods in Section 7 and Appendix B. All test statuses are “Not run”.

## 22.1 Module-Level Traceability

| Module | Business Objectives | Use Cases | Database Tables | API Endpoints | Screens | Acceptance Tests |
| --- | --- | --- | --- | --- | --- | --- |
| AUTH | BO-10, BO-17 | UC-01, UC-02 | users, roles, permissions, user_roles, role_permissions, user_scopes, user_sessions, mfa_factors, audit_logs | /api/v1/auth, /api/v1/users, /api/v1/roles, /api/v1/permissions | SCR-01, SCR-21 | AT-AUTH-01 to AT-AUTH-04 |
| ORG | BO-02, BO-15 | UC-03 | companies, branches, divisions, departments, org_units, positions, job_grades, cost_centers, work_locations, holiday_calendars, public_holidays, payroll_calendars | /api/v1/companies, /api/v1/branches, /api/v1/departments, /api/v1/positions, /api/v1/job-grades, /api/v1/cost-centers, /api/v1/holiday-calendars, /api/v1/payroll/calendars | SCR-23 | AT-ORG-01 to AT-ORG-03 |
| EMP | BO-01, BO-16 | UC-04 | employees, employee_contacts, employee_emergency_contacts, employee_assignments, employee_employment_history, employee_bank_accounts, employee_qualifications, employee_experience, employee_skills | /api/v1/employees | SCR-03, SCR-04, SCR-05 | AT-EMP-01 to AT-EMP-04 |
| REC | BO-03 | UC-05 | job_requisitions, job_vacancies, applicants, job_applications, recruitment_stages, interviews, interview_feedback, job_offers | /api/v1/recruitment/requisitions, /api/v1/recruitment/vacancies, /api/v1/recruitment/applicants, /api/v1/recruitment/applications, /api/v1/recruitment/interviews, /api/v1/recruitment/offers | SCR-07 | AT-REC-01 to AT-REC-03 |
| ONB | BO-03, BO-16 | UC-06, UC-18 | checklist_templates, checklist_template_tasks, employee_checklists, employee_checklist_tasks, separations, exit_interviews, asset_assignments | /api/v1/onboarding, /api/v1/offboarding, /api/v1/separations, /api/v1/checklists | SCR-26 | AT-ONB-01 to AT-ONB-03 |
| CON | BO-04 | UC-07 | employment_contracts, contract_versions, contract_amendments, contract_templates, employee_salary_assignments | /api/v1/employees/{id}/contracts, /api/v1/contracts/{id}/amendments, /api/v1/contracts/{id}/approve | SCR-06 | AT-CON-01 to AT-CON-03 |
| LCY | BO-01, BO-16 | UC-04, UC-18 | employee_status_history, employees | /api/v1/employees/{id}/status-changes | SCR-04 | AT-LCY-01 to AT-LCY-03 |
| ATT | BO-05, BO-06 | UC-08 | attendance_events, attendance_records, attendance_corrections, attendance_approvals, attendance_devices, device_employee_mappings | /api/v1/attendance, /api/v1/attendance/events, /api/v1/attendance/{record_id}/correction-requests, /api/v1/attendance/devices | SCR-08, SCR-32 | AT-ATT-01 to AT-ATT-04 |
| SHF | BO-05 | UC-09 | work_schedules, schedule_patterns, shifts, shift_assignments, shift_swap_requests, roster_publications | /api/v1/schedules, /api/v1/shifts, /api/v1/shift-assignments, /api/v1/shift-swaps | SCR-09 | AT-SHF-01 to AT-SHF-03 |
| LEV | BO-07 | UC-10 | leave_types, leave_policies, leave_policy_versions, employee_leave_policies, leave_balances, leave_transactions, leave_requests, leave_approvals | /api/v1/leave-types, /api/v1/leave-policies, /api/v1/leave-requests, /api/v1/leave-balances | SCR-10, SCR-11, SCR-24 | AT-LEV-01 to AT-LEV-04 |
| OVT | BO-06, BO-08 | UC-11 | overtime_requests, overtime_records, overtime_approvals, overtime_categories, overtime_rule_versions | /api/v1/overtime-requests, /api/v1/overtime-records, /api/v1/overtime-rules | SCR-12 | AT-OVT-01 to AT-OVT-03 |
| PCF | BO-08, BO-09, BO-10 | UC-13 | payroll_frequencies, salary_components, salary_component_versions, payroll_formulas, rounding_rules, payroll_calendars, payroll_periods, gl_mappings | /api/v1/payroll/components, /api/v1/payroll/formulas, /api/v1/payroll/calendars, /api/v1/payroll/periods | SCR-13, SCR-25 | AT-PCF-01 to AT-PCF-03 |
| SAL | BO-08, BO-15 | UC-12 | salary_structures, salary_structure_components, employee_salary_assignments, employee_salary_assignment_lines, salary_change_requests | /api/v1/salary-structures, /api/v1/employees/{id}/salary-assignments, /api/v1/salary-change-requests | SCR-13 | AT-SAL-01 to AT-SAL-03 |
| PAY | BO-08, BO-09, BO-10 | UC-14, UC-17 | payroll_periods, payroll_runs, payroll_run_employees, payroll_input_snapshots, payroll_items, payroll_exceptions, payroll_approvals, payroll_adjustments | /api/v1/payroll/runs, /api/v1/payroll/runs/{run_id}/calculate, /submit, /approve, /reject, /finalize, /adjustments, /close | SCR-14, SCR-15, SCR-16 | AT-PAY-01 to AT-PAY-05 |
| CAL | BO-08, BO-09 | UC-14 | payroll_items, payroll_item_traces, payroll_deductions, payroll_adjustments, rounding_rules | /api/v1/payroll/runs/{run_id}/employees/{employee_id}/calculation | SCR-15 | AT-CAL-01 to AT-CAL-04 |
| STA | BO-10, BO-18 | UC-13 | payroll_rules, payroll_rule_versions, payroll_rule_brackets, payroll_rule_tests, tax_configurations, contribution_configurations, statutory_filings | /api/v1/payroll/statutory-rules, /api/v1/payroll/statutory-rules/{id}/versions, /activate | SCR-25 | AT-STA-01 to AT-STA-03 |
| PSL | BO-08, BO-17 | UC-15 | payslips, payslip_templates, payslip_versions, document_access_logs | /api/v1/payslips, /api/v1/payslips/{payslip_id}, /api/v1/payslips/{payslip_id}/download, /api/v1/payroll/runs/{run_id}/payslips/generate | SCR-17 | AT-PSL-01 to AT-PSL-03 |
| PPM | BO-09, BO-10 | UC-16 | payroll_payment_batches, payroll_payments, payroll_payment_events, bank_file_formats | /api/v1/payroll/payment-batches, /api/v1/payroll/payments, /api/v1/payroll/payments/import | SCR-18 | AT-PPM-01 to AT-PPM-03 |
| LON | BO-11 | UC-19 | employee_loans, employee_loan_schedules, employee_loan_repayments, loan_authorisations | /api/v1/employee-loans, /api/v1/employee-loans/{id}/approve, /repayments, /close | SCR-27 | AT-LON-01 to AT-LON-02 |
| BEN | BO-12 | UC-04 | benefit_types, benefit_plans, employee_benefits | /api/v1/benefits, /api/v1/employees/{id}/benefits | SCR-04 | AT-BEN-01 to AT-BEN-01 |
| PRF | BO-13 | UC-21 | performance_cycles, performance_forms, performance_reviews, performance_goals, performance_ratings, development_plans | /api/v1/performance/cycles, /api/v1/performance/reviews, /api/v1/performance/goals | SCR-28 | AT-PRF-01 to AT-PRF-02 |
| TRN | BO-13 | UC-22 | training_courses, training_providers, training_sessions, employee_training_records, certifications | /api/v1/training/courses, /api/v1/training/sessions, /api/v1/training/enrolments, /api/v1/certifications | SCR-29 | AT-TRN-01 to AT-TRN-01 |
| ESS | BO-14, BO-17 | UC-08, UC-10, UC-15 | employee_requests, notifications, (read) employees, leave_balances, attendance_records, payslips | /api/v1/me, /api/v1/me/requests, /api/v1/me/payslips, /api/v1/me/attendance, /api/v1/me/leave-balances | SCR-19 | AT-ESS-01 to AT-ESS-02 |
| DOC | BO-16 | UC-04, UC-07 | employee_documents, document_versions, document_types, document_access_logs | /api/v1/employees/{id}/documents, /api/v1/documents/{id}, /api/v1/documents/{id}/download | SCR-04 | AT-DOC-01 to AT-DOC-02 |
| NTF | BO-14 | — | notifications, notification_rules, notification_templates, notification_deliveries | /api/v1/notifications, /api/v1/notification-rules | SCR-31 | AT-NTF-01 to AT-NTF-02 |
| DSH | BO-14 | — | (read) employees, attendance_records, leave_requests, payroll_runs, job_applications | /api/v1/dashboards/{role} | SCR-02, SCR-19 | AT-DSH-01 to AT-DSH-01 |
| RPT | BO-14, BO-18 | UC-20 | report_definitions, report_jobs, export_logs | /api/v1/reports/{report_code}, /api/v1/reports/jobs | SCR-20 | AT-RPT-01 to AT-RPT-03 |
| IMP | BO-01, BO-18 | UC-04 | import_batches, import_rows, import_errors | /api/v1/imports, /api/v1/imports/{batch_id}/preview, /commit, /rollback, /api/v1/exports | SCR-30 | AT-IMP-01 to AT-IMP-03 |

## 22.2 Requirement-Level Traceability

| Req. ID | Description | Business Objective | Business Rules | Use Case | Screen | Acceptance Test | Test Case | Priority |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-AUTH-001 | Login and logout | BO-10, BO-17 | BR-SEC-004 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-101 | — | Must |
| FR-AUTH-002 | Password management | BO-10, BO-17 | — | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-102 | — | Must |
| FR-AUTH-003 | Password reset | BO-10, BO-17 | — | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-103 | — | Must |
| FR-AUTH-004 | Account activation and deactivation | BO-10, BO-17 | BR-LCY-002 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-04 | TC-034 | Must |
| FR-AUTH-005 | User profile management | BO-10, BO-17 | — | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-104 | — | Should |
| FR-AUTH-006 | Role assignment | BO-10, BO-17 | BR-SEC-004, BR-SEC-005 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-02 | — | Must |
| FR-AUTH-007 | Permission management and custom roles | BO-10, BO-17 | BR-SEC-005 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-02 | — | Must |
| FR-AUTH-008 | Session management | BO-10, BO-17 | — | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-04 | — | Must |
| FR-AUTH-009 | Failed-login protection | BO-10, BO-17 | — | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-01 | — | Must |
| FR-AUTH-010 | Optional multi-factor authentication | BO-10, BO-17 | — | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-105 | — | Should |
| FR-AUTH-011 | User activity logging | BO-10, BO-17 | BR-AUD-001 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-01 | TC-020 | Must |
| FR-AUTH-012 | Employee-to-user linking | BO-10, BO-17 | BR-EMP-001 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-03 | TC-001 | Must |
| FR-AUTH-013 | Server-side authorisation | BO-10, BO-17 | BR-SEC-001, BR-SEC-004 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-106 | TC-019, TC-035 | Must |
| FR-AUTH-014 | Periodic access review | BO-10, BO-17 | BR-SEC-005 | UC-01, UC-02 | SCR-01, SCR-21 | AT-AUTH-107 | — | Should |
| FR-ORG-001 | Company profile | BO-02, BO-15 | — | UC-03 | SCR-23 | AT-ORG-101 | — | Must |
| FR-ORG-002 | Branch management | BO-02, BO-15 | BR-ORG-001 | UC-03 | SCR-23 | AT-ORG-102 | — | Must |
| FR-ORG-003 | Division, department, unit and team management | BO-02, BO-15 | BR-ORG-001 | UC-03 | SCR-23 | AT-ORG-01 | — | Must |
| FR-ORG-004 | Job positions | BO-02, BO-15 | — | UC-03 | SCR-23 | AT-ORG-103 | — | Must |
| FR-ORG-005 | Job grades | BO-02, BO-15 | BR-SEC-001 | UC-03 | SCR-23 | AT-ORG-104 | — | Should |
| FR-ORG-006 | Reporting relationships and hierarchy | BO-02, BO-15 | BR-ORG-001 | UC-03 | SCR-23 | AT-ORG-01 | — | Must |
| FR-ORG-007 | Cost centres | BO-02, BO-15 | BR-ORG-002 | UC-03 | SCR-23 | AT-ORG-03 | — | Must |
| FR-ORG-008 | Employment locations | BO-02, BO-15 | — | UC-03 | SCR-23 | AT-ORG-105 | — | Should |
| FR-ORG-009 | Working-day patterns | BO-02, BO-15 | — | UC-03 | SCR-23 | AT-ORG-106 | — | Must |
| FR-ORG-010 | Public holiday calendars | BO-02, BO-15 | BR-ATT-002 | UC-03 | SCR-23 | AT-ORG-02 | — | Must |
| FR-ORG-011 | Fiscal-year settings | BO-02, BO-15 | — | UC-03 | SCR-23 | AT-ORG-107 | — | Should |
| FR-ORG-012 | Payroll calendar settings | BO-02, BO-15 | BR-PAY-008 | UC-03 | SCR-23 | AT-ORG-108 | — | Must |
| FR-ORG-013 | Effective-dated structure changes | BO-02, BO-15 | BR-EMP-004 | UC-03 | SCR-23 | AT-ORG-109 | — | Must |
| FR-EMP-001 | Create employee record | BO-01, BO-16 | BR-EMP-001 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-101 | TC-001 | Must |
| FR-EMP-002 | Employee ID generation and uniqueness | BO-01, BO-16 | BR-EMP-001 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-01 | TC-001, TC-002 | Must |
| FR-EMP-003 | Personal and contact information | BO-01, BO-16 | BR-SEC-001 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-102 | — | Must |
| FR-EMP-004 | Emergency contacts | BO-01, BO-16 | BR-SEC-001 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-103 | — | Should |
| FR-EMP-005 | Optional sensitive fields | BO-01, BO-16 | BR-EMP-003 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-04 | — | Must |
| FR-EMP-006 | Effective-dated assignment | BO-01, BO-16 | BR-EMP-004, BR-ORG-002 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-03 | TC-001 | Must |
| FR-EMP-007 | Employment type and category | BO-01, BO-16 | — | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-104 | — | Must |
| FR-EMP-008 | Bank payment details | BO-01, BO-16 | BR-SEC-003 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-02 | TC-037 | Must |
| FR-EMP-009 | Qualifications, experience, skills and certifications | BO-01, BO-16 | — | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-105 | — | Should |
| FR-EMP-010 | Employee history | BO-01, BO-16 | BR-EMP-002, BR-SAL-001 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-03 | — | Must |
| FR-EMP-011 | Duplicate person detection | BO-01, BO-16 | BR-EMP-001 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-106 | — | Should |
| FR-EMP-012 | Field-level access control | BO-01, BO-16 | BR-SEC-001, BR-SEC-003 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-02 | TC-003 | Must |
| FR-EMP-013 | Change approval for sensitive fields | BO-01, BO-16 | BR-SEC-003 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-107 | TC-037 | Should |
| FR-EMP-014 | Employee directory | BO-01, BO-16 | BR-SEC-004 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-108 | TC-019 | Must |
| FR-EMP-015 | Rehire | BO-01, BO-16 | BR-EMP-001, BR-EMP-002 | UC-04 | SCR-03, SCR-04, SCR-05 | AT-EMP-109 | — | Should |
| FR-REC-001 | Job requisitions | BO-03 | BR-REC-001 | UC-05 | SCR-07 | AT-REC-01 | — | Could |
| FR-REC-002 | Position approval | BO-03 | BR-REC-001, BR-SEC-002 | UC-05 | SCR-07 | AT-REC-01 | — | Could |
| FR-REC-003 | Job vacancies and descriptions | BO-03 | — | UC-05 | SCR-07 | AT-REC-01 | — | Could |
| FR-REC-004 | Applicant profiles | BO-03 | BR-REC-002 | UC-05 | SCR-07 | AT-REC-101 | — | Could |
| FR-REC-005 | CV and document uploads | BO-03 | BR-DOC-001 | UC-05 | SCR-07 | AT-REC-102 | — | Could |
| FR-REC-006 | Configurable stages and application status | BO-03 | — | UC-05 | SCR-07 | AT-REC-103 | — | Could |
| FR-REC-007 | Interview scheduling | BO-03 | — | UC-05 | SCR-07 | AT-REC-104 | — | Could |
| FR-REC-008 | Interview feedback and evaluation | BO-03 | — | UC-05 | SCR-07 | AT-REC-105 | — | Could |
| FR-REC-009 | Offer letters | BO-03 | — | UC-05 | SCR-07 | AT-REC-106 | — | Could |
| FR-REC-010 | Recruitment approval | BO-03 | BR-SEC-002 | UC-05 | SCR-07 | AT-REC-107 | — | Could |
| FR-REC-011 | Rejection and withdrawal | BO-03 | — | UC-05 | SCR-07 | AT-REC-108 | — | Could |
| FR-REC-012 | Applicant data retention | BO-03 | BR-REC-002 | UC-05 | SCR-07 | AT-REC-03 | — | Could |
| FR-REC-013 | Candidate-to-employee conversion | BO-03 | BR-EMP-001 | UC-05 | SCR-07 | AT-REC-02 | — | Could |
| FR-REC-014 | Recruitment reports | BO-03 | — | UC-05 | SCR-07 | AT-REC-109 | — | Could |
| FR-ONB-001 | Checklist templates | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-01 | — | Must |
| FR-ONB-002 | Onboarding checklist generation | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-01 | TC-001 | Must |
| FR-ONB-003 | Task completion and evidence | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-101 | — | Must |
| FR-ONB-004 | Policy acknowledgement | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-102 | — | Should |
| FR-ONB-005 | Probation review | BO-03, BO-16 | BR-CON-003 | UC-06, UC-18 | SCR-26 | AT-ONB-103 | — | Must |
| FR-ONB-006 | Separation recording | BO-03, BO-16 | BR-LCY-001 | UC-06, UC-18 | SCR-26 | AT-ONB-02 | TC-009 | Must |
| FR-ONB-007 | Exit interview | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-104 | — | Should |
| FR-ONB-008 | Asset return | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-105 | — | Should |
| FR-ONB-009 | Access revocation | BO-03, BO-16 | BR-LCY-002 | UC-06, UC-18 | SCR-26 | AT-ONB-02 | TC-034 | Must |
| FR-ONB-010 | Final pay review | BO-03, BO-16 | BR-PAY-014, BR-LON-001 | UC-06, UC-18 | SCR-26 | AT-ONB-03 | TC-009 | Must |
| FR-ONB-011 | Final payroll approval | BO-03, BO-16 | BR-PAY-007 | UC-06, UC-18 | SCR-26 | AT-ONB-03 | — | Must |
| FR-ONB-012 | Employment documentation | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-106 | — | Should |
| FR-ONB-013 | Escalation of overdue tasks | BO-03, BO-16 | — | UC-06, UC-18 | SCR-26 | AT-ONB-107 | — | Should |
| FR-CON-001 | Contract creation | BO-04 | BR-CON-001 | UC-07 | SCR-06 | AT-CON-01 | — | Must |
| FR-CON-002 | Contract numbering | BO-04 | — | UC-07 | SCR-06 | AT-CON-101 | — | Must |
| FR-CON-003 | Contract templates | BO-04 | — | UC-07 | SCR-06 | AT-CON-102 | — | Should |
| FR-CON-004 | Contract approval | BO-04 | BR-SEC-002 | UC-07 | SCR-06 | AT-CON-103 | — | Must |
| FR-CON-005 | Contract attachments | BO-04 | BR-DOC-001 | UC-07 | SCR-06 | AT-CON-104 | — | Must |
| FR-CON-006 | Contract amendments and versions | BO-04 | BR-CON-002, BR-SAL-001 | UC-07 | SCR-06 | AT-CON-01, AT-CON-02 | — | Must |
| FR-CON-007 | Renewal history | BO-04 | — | UC-07 | SCR-06 | AT-CON-105 | — | Must |
| FR-CON-008 | Salary terms linkage | BO-04 | BR-PAY-001 | UC-07 | SCR-06 | AT-CON-02 | — | Must |
| FR-CON-009 | Expiration reminders | BO-04 | — | UC-07 | SCR-06 | AT-CON-106 | — | Must |
| FR-CON-010 | Retroactive amendment handling | BO-04 | BR-PAY-017 | UC-07 | SCR-06 | AT-CON-03 | TC-025 | Must |
| FR-CON-011 | Fixed-term limits warning | BO-04 | — | UC-07 | SCR-06 | AT-CON-107 | — | Should |
| FR-CON-012 | Employee acknowledgement | BO-04 | — | UC-07 | SCR-06 | AT-CON-108 | — | Could |
| FR-LCY-001 | Status state machine | BO-01, BO-16 | BR-LCY-001 | UC-04, UC-18 | SCR-04 | AT-LCY-01 | — | Must |
| FR-LCY-002 | Effective-dated status history | BO-01, BO-16 | BR-EMP-002 | UC-04, UC-18 | SCR-04 | AT-LCY-03 | — | Must |
| FR-LCY-003 | Separate status dimensions | BO-01, BO-16 | BR-PAY-003 | UC-04, UC-18 | SCR-04 | AT-LCY-101 | — | Must |
| FR-LCY-004 | Approval of sensitive transitions | BO-01, BO-16 | BR-SEC-002 | UC-04, UC-18 | SCR-04 | AT-LCY-102 | — | Must |
| FR-LCY-005 | Scheduled transitions | BO-01, BO-16 | — | UC-04, UC-18 | SCR-04 | AT-LCY-103 | — | Should |
| FR-LCY-006 | Login consequences | BO-01, BO-16 | BR-LCY-002 | UC-04, UC-18 | SCR-04 | AT-LCY-104 | TC-034 | Must |
| FR-LCY-007 | Attendance and leave consequences | BO-01, BO-16 | — | UC-04, UC-18 | SCR-04 | AT-LCY-105 | — | Must |
| FR-LCY-008 | Payroll eligibility | BO-01, BO-16 | BR-PAY-003 | UC-04, UC-18 | SCR-04 | AT-LCY-02 | TC-008, TC-009 | Must |
| FR-LCY-009 | Benefits consequences | BO-01, BO-16 | BR-BEN-001 | UC-04, UC-18 | SCR-04 | AT-LCY-106 | — | Should |
| FR-LCY-010 | No deletion of history | BO-01, BO-16 | BR-EMP-002 | UC-04, UC-18 | SCR-04 | AT-LCY-107 | — | Must |
| FR-LCY-011 | Report filtering by status at a date | BO-01, BO-16 | — | UC-04, UC-18 | SCR-04 | AT-LCY-03 | — | Must |
| FR-ATT-001 | Attendance event capture | BO-05, BO-06 | BR-ATT-004 | UC-08 | SCR-08, SCR-32 | AT-ATT-101 | — | Must |
| FR-ATT-002 | Daily attendance records | BO-05, BO-06 | BR-ATT-004 | UC-08 | SCR-08, SCR-32 | AT-ATT-102 | TC-021 | Must |
| FR-ATT-003 | Late arrival and early departure | BO-05, BO-06 | — | UC-08 | SCR-08, SCR-32 | AT-ATT-103 | — | Must |
| FR-ATT-004 | Absence detection | BO-05, BO-06 | — | UC-08 | SCR-08, SCR-32 | AT-ATT-104 | — | Must |
| FR-ATT-005 | Break tracking | BO-05, BO-06 | — | UC-08 | SCR-08, SCR-32 | AT-ATT-105 | — | Should |
| FR-ATT-006 | Missing punch handling | BO-05, BO-06 | BR-ATT-005 | UC-08 | SCR-08, SCR-32 | AT-ATT-03 | — | Must |
| FR-ATT-007 | Duplicate event detection | BO-05, BO-06 | BR-ATT-003 | UC-08 | SCR-08, SCR-32 | AT-ATT-02 | TC-022 | Must |
| FR-ATT-008 | Attendance correction requests | BO-05, BO-06 | BR-ATT-001 | UC-08 | SCR-08, SCR-32 | AT-ATT-01 | TC-005 | Must |
| FR-ATT-009 | Correction approval preserving history | BO-05, BO-06 | BR-ATT-001, BR-SEC-002 | UC-08 | SCR-08, SCR-32 | AT-ATT-01 | TC-005 | Must |
| FR-ATT-010 | Manual attendance entry | BO-05, BO-06 | BR-AUD-001 | UC-08 | SCR-08, SCR-32 | AT-ATT-106 | — | Must |
| FR-ATT-011 | Attendance approval for payroll | BO-05, BO-06 | BR-ATT-006 | UC-08 | SCR-08, SCR-32 | AT-ATT-04 | — | Must |
| FR-ATT-012 | Device integration | BO-05, BO-06 | BR-ATT-003 | UC-08 | SCR-08, SCR-32 | AT-ATT-02 | TC-022 | Should |
| FR-ATT-013 | Device employee mapping and quarantine | BO-05, BO-06 | — | UC-08 | SCR-08, SCR-32 | AT-ATT-107 | — | Should |
| FR-ATT-014 | Attendance history and reports | BO-05, BO-06 | — | UC-08 | SCR-08, SCR-32 | AT-ATT-108 | — | Must |
| FR-ATT-015 | No biometric template storage | BO-05, BO-06 | BR-EMP-003 | UC-08 | SCR-08, SCR-32 | AT-ATT-109 | — | Must |
| FR-SHF-001 | Shift templates | BO-05 | — | UC-09 | SCR-09 | AT-SHF-101 | — | Must |
| FR-SHF-002 | Standard schedules | BO-05 | — | UC-09 | SCR-09 | AT-SHF-102 | — | Must |
| FR-SHF-003 | Rotating shifts | BO-05 | — | UC-09 | SCR-09 | AT-SHF-103 | — | Should |
| FR-SHF-004 | Day and night shifts | BO-05 | BR-OVT-004 | UC-09 | SCR-09 | AT-SHF-104 | — | Must |
| FR-SHF-005 | Flexible schedules | BO-05 | — | UC-09 | SCR-09 | AT-SHF-105 | — | Could |
| FR-SHF-006 | Shift assignments and changes | BO-05 | BR-ATT-004 | UC-09 | SCR-09 | AT-SHF-02 | — | Must |
| FR-SHF-007 | Rest days and break schedules | BO-05 | — | UC-09 | SCR-09 | AT-SHF-106 | — | Must |
| FR-SHF-008 | Public holidays in schedules | BO-05 | BR-ATT-002 | UC-09 | SCR-09 | AT-SHF-107 | — | Must |
| FR-SHF-009 | Overtime eligibility on shifts | BO-05 | BR-OVT-001 | UC-09 | SCR-09 | AT-SHF-108 | — | Must |
| FR-SHF-010 | Shift swaps | BO-05 | BR-SEC-002 | UC-09 | SCR-09 | AT-SHF-03 | — | Should |
| FR-SHF-011 | Schedule publication | BO-05 | — | UC-09 | SCR-09 | AT-SHF-109 | — | Should |
| FR-SHF-012 | Overnight attribution | BO-05 | BR-ATT-004 | UC-09 | SCR-09 | AT-SHF-01 | TC-021 | Must |
| FR-SHF-013 | Minimum rest validation | BO-05 | — | UC-09 | SCR-09 | AT-SHF-110 | — | Should |
| FR-LEV-001 | Leave types | BO-07 | — | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-101 | — | Must |
| FR-LEV-002 | Versioned leave policies | BO-07 | BR-LEV-001, BR-PAY-002 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-102 | — | Must |
| FR-LEV-003 | Policy assignment | BO-07 | BR-LEV-001 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-103 | — | Must |
| FR-LEV-004 | Leave requests | BO-07 | — | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-01 | TC-004 | Must |
| FR-LEV-005 | Duration calculation | BO-07 | BR-LEV-004 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-02 | TC-004 | Must |
| FR-LEV-006 | Approval workflow | BO-07 | BR-SEC-002 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-03 | TC-004, TC-029 | Must |
| FR-LEV-007 | Leave balances | BO-07 | BR-LEV-001 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-01, AT-LEV-03 | TC-004 | Must |
| FR-LEV-008 | Leave accrual | BO-07 | BR-LEV-001 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-104 | — | Must |
| FR-LEV-009 | Carry-forward and expiry | BO-07 | BR-LEV-001 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-105 | — | Must |
| FR-LEV-010 | Leave encashment | BO-07 | BR-LEV-002 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-106 | — | Could |
| FR-LEV-011 | Leave cancellation | BO-07 | BR-LEV-005 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-04 | TC-026 | Must |
| FR-LEV-012 | Leave calendar | BO-07 | BR-SEC-004 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-107 | — | Should |
| FR-LEV-013 | Leave history and manual adjustments | BO-07 | BR-AUD-001 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-108 | — | Must |
| FR-LEV-014 | Effect on attendance and payroll | BO-07 | BR-LEV-002 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-03 | TC-004 | Must |
| FR-LEV-015 | Supporting documents | BO-07 | BR-DOC-001 | UC-10 | SCR-10, SCR-11, SCR-24 | AT-LEV-109 | — | Should |
| FR-OVT-001 | Overtime requests | BO-06, BO-08 | — | UC-11 | SCR-12 | AT-OVT-101 | — | Should |
| FR-OVT-002 | Overtime detection | BO-06, BO-08 | BR-OVT-003 | UC-11 | SCR-12 | AT-OVT-01 | TC-006 | Must |
| FR-OVT-003 | Overtime eligibility | BO-06, BO-08 | BR-OVT-001 | UC-11 | SCR-12 | AT-OVT-102 | — | Must |
| FR-OVT-004 | Overtime categories | BO-06, BO-08 | BR-OVT-004 | UC-11 | SCR-12 | AT-OVT-103 | — | Must |
| FR-OVT-005 | Overtime approval | BO-06, BO-08 | BR-OVT-002, BR-SEC-002 | UC-11 | SCR-12 | AT-OVT-01, AT-OVT-03 | TC-006, TC-029 | Must |
| FR-OVT-006 | Configurable overtime rates | BO-06, BO-08 | BR-OVT-004, BR-PAY-002 | UC-11 | SCR-12 | AT-OVT-02 | TC-006 | Must |
| FR-OVT-007 | Distinct overtime quantities | BO-06, BO-08 | BR-OVT-001 | UC-11 | SCR-12 | AT-OVT-01 | TC-006 | Must |
| FR-OVT-008 | Overtime calculation | BO-06, BO-08 | BR-PAY-001 | UC-11 | SCR-12 | AT-OVT-02 | TC-006 | Must |
| FR-OVT-009 | Overtime caps | BO-06, BO-08 | — | UC-11 | SCR-12 | AT-OVT-104 | — | Should |
| FR-OVT-010 | Overtime history and reports | BO-06, BO-08 | — | UC-11 | SCR-12 | AT-OVT-105 | — | Must |
| FR-OVT-011 | Late approvals | BO-06, BO-08 | BR-ATT-006 | UC-11 | SCR-12 | AT-OVT-106 | — | Must |
| FR-PCF-001 | Payroll periods and frequencies | BO-08, BO-09, BO-10 | — | UC-13 | SCR-13, SCR-25 | AT-PCF-101 | — | Must |
| FR-PCF-002 | Salary components | BO-08, BO-09, BO-10 | — | UC-13 | SCR-13, SCR-25 | AT-PCF-102 | — | Must |
| FR-PCF-003 | Earnings, allowances, bonuses and commissions | BO-08, BO-09, BO-10 | — | UC-13 | SCR-13, SCR-25 | AT-PCF-103 | — | Must |
| FR-PCF-004 | Deductions and contributions | BO-08, BO-09, BO-10 | BR-PAY-012 | UC-13 | SCR-13, SCR-25 | AT-PCF-104 | — | Must |
| FR-PCF-005 | Benefits classification | BO-08, BO-09, BO-10 | BR-BEN-001 | UC-13 | SCR-13, SCR-25 | AT-PCF-105 | — | Should |
| FR-PCF-006 | Taxable and contribution-base classification | BO-08, BO-09, BO-10 | BR-STA-001 | UC-13 | SCR-13, SCR-25 | AT-PCF-106 | — | Must |
| FR-PCF-007 | Payroll formulas | BO-08, BO-09, BO-10 | BR-PAY-009 | UC-13 | SCR-13, SCR-25 | AT-PCF-03 | — | Must |
| FR-PCF-008 | Versioning and approval of configuration | BO-08, BO-09, BO-10 | BR-PAY-002, BR-SEC-002 | UC-13 | SCR-13, SCR-25 | AT-PCF-01, AT-PCF-02 | — | Must |
| FR-PCF-009 | Rounding rules | BO-08, BO-09, BO-10 | BR-PAY-009 | UC-13 | SCR-13, SCR-25 | AT-PCF-107 | TC-032 | Must |
| FR-PCF-010 | Payroll currency | BO-08, BO-09, BO-10 | BR-PAY-009 | UC-13 | SCR-13, SCR-25 | AT-PCF-108 | — | Must |
| FR-PCF-011 | Department and branch allocation | BO-08, BO-09, BO-10 | BR-ORG-002 | UC-13 | SCR-13, SCR-25 | AT-PCF-109 | — | Should |
| FR-PCF-012 | Simulation run | BO-08, BO-09, BO-10 | — | UC-13 | SCR-13, SCR-25 | AT-PCF-110 | — | Should |
| FR-PCF-013 | Accounting mapping | BO-08, BO-09, BO-10 | — | UC-13 | SCR-13, SCR-25 | AT-PCF-111 | — | Should |
| FR-SAL-001 | Salary structures | BO-08, BO-15 | — | UC-12 | SCR-13 | AT-SAL-101 | — | Must |
| FR-SAL-002 | Employee salary assignment | BO-08, BO-15 | BR-PAY-001 | UC-12 | SCR-13 | AT-SAL-102 | TC-007 | Must |
| FR-SAL-003 | Example components | BO-08, BO-15 | — | UC-12 | SCR-13 | AT-SAL-103 | — | Must |
| FR-SAL-004 | Variation by employee, grade, position, department, contract type and date | BO-08, BO-15 | BR-PAY-001 | UC-12 | SCR-13 | AT-SAL-104 | — | Must |
| FR-SAL-005 | Salary history | BO-08, BO-15 | BR-SAL-001 | UC-12 | SCR-13 | AT-SAL-03 | TC-007 | Must |
| FR-SAL-006 | Restricted access | BO-08, BO-15 | BR-SEC-001 | UC-12 | SCR-13 | AT-SAL-02 | TC-003 | Must |
| FR-SAL-007 | Salary change requests and approval | BO-08, BO-15 | BR-SEC-002 | UC-12 | SCR-13 | AT-SAL-105 | TC-029 | Must |
| FR-SAL-008 | Mid-period proration | BO-08, BO-15 | BR-PAY-016 | UC-12 | SCR-13 | AT-SAL-01 | TC-007 | Must |
| FR-SAL-009 | Mass salary changes | BO-08, BO-15 | BR-SAL-001 | UC-12 | SCR-13 | AT-SAL-106 | — | Should |
| FR-SAL-010 | Grade range validation | BO-08, BO-15 | — | UC-12 | SCR-13 | AT-SAL-107 | — | Should |
| FR-SAL-011 | Calculation method and treatment declaration | BO-08, BO-15 | BR-PAY-002 | UC-12 | SCR-13 | AT-SAL-108 | — | Must |
| FR-SAL-012 | Retroactive salary changes | BO-08, BO-15 | BR-PAY-017 | UC-12 | SCR-13 | AT-SAL-109 | TC-025 | Must |
| FR-PAY-001 | Create payroll run | BO-08, BO-09, BO-10 | BR-PAY-008 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-01 | TC-010, TC-012 | Must |
| FR-PAY-002 | Eligible employee identification | BO-08, BO-09, BO-10 | BR-PAY-003 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-101 | TC-008 | Must |
| FR-PAY-003 | Input snapshot | BO-08, BO-09, BO-10 | BR-PAY-014 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-102 | — | Must |
| FR-PAY-004 | Attendance, overtime and leave import | BO-08, BO-09, BO-10 | BR-ATT-006, BR-LEV-002 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-103 | — | Must |
| FR-PAY-005 | Calculation of earnings, deductions and net pay | BO-08, BO-09, BO-10 | BR-PAY-004 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-104 | TC-010 | Must |
| FR-PAY-006 | Validation and exception report | BO-08, BO-09, BO-10 | BR-PAY-011 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-105 | TC-023 | Must |
| FR-PAY-007 | Recalculation before approval | BO-08, BO-09, BO-10 | BR-PAY-013 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-04 | TC-014, TC-033 | Must |
| FR-PAY-008 | Review and submission | BO-08, BO-09, BO-10 | BR-PAY-007 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-106 | TC-011 | Must |
| FR-PAY-009 | Approval workflow | BO-08, BO-09, BO-10 | BR-PAY-007, BR-SEC-002 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-02 | TC-011 | Must |
| FR-PAY-010 | Finalization | BO-08, BO-09, BO-10 | BR-PAY-005 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-03 | TC-013, TC-030, TC-033 | Must |
| FR-PAY-011 | State-transition control | BO-08, BO-09, BO-10 | BR-PAY-005 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-03 | TC-013, TC-030 | Must |
| FR-PAY-012 | Post-finalization corrections | BO-08, BO-09, BO-10 | BR-PAY-006 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-107 | TC-015 | Must |
| FR-PAY-013 | Off-cycle and supplemental runs | BO-08, BO-09, BO-10 | BR-PAY-008 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-108 | — | Should |
| FR-PAY-014 | Payroll totals reconciliation | BO-08, BO-09, BO-10 | BR-PAY-010 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-05 | TC-031 | Must |
| FR-PAY-015 | Close payroll period | BO-08, BO-09, BO-10 | BR-PAY-015 | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-109 | — | Must |
| FR-PAY-016 | Payroll run history and comparison | BO-08, BO-09, BO-10 | — | UC-14, UC-17 | SCR-14, SCR-15, SCR-16 | AT-PAY-110 | TC-036 | Should |
| FR-CAL-001 | Gross pay calculation | BO-08, BO-09 | BR-PAY-004 | UC-14 | SCR-15 | AT-CAL-101 | TC-010 | Must |
| FR-CAL-002 | Total deductions and net pay | BO-08, BO-09 | BR-PAY-004 | UC-14 | SCR-15 | AT-CAL-102 | TC-010 | Must |
| FR-CAL-003 | Decimal precision | BO-08, BO-09 | BR-PAY-009 | UC-14 | SCR-15 | AT-CAL-103 | TC-032 | Must |
| FR-CAL-004 | Currency rounding | BO-08, BO-09 | BR-PAY-009 | UC-14 | SCR-15 | AT-CAL-104 | TC-032 | Must |
| FR-CAL-005 | Salary proration | BO-08, BO-09 | BR-PAY-016 | UC-14 | SCR-15 | AT-CAL-105 | TC-007 | Must |
| FR-CAL-006 | Partial-period employment | BO-08, BO-09 | BR-PAY-016 | UC-14 | SCR-15 | AT-CAL-106 | TC-008, TC-009 | Must |
| FR-CAL-007 | Unpaid leave deductions | BO-08, BO-09 | BR-LEV-002 | UC-14 | SCR-15 | AT-CAL-01 | — | Must |
| FR-CAL-008 | Overtime calculation | BO-08, BO-09 | BR-OVT-004 | UC-14 | SCR-15 | AT-CAL-107 | — | Must |
| FR-CAL-009 | Bonus treatment | BO-08, BO-09 | BR-STA-001 | UC-14 | SCR-15 | AT-CAL-108 | — | Must |
| FR-CAL-010 | Retroactive salary adjustments | BO-08, BO-09 | BR-PAY-017 | UC-14 | SCR-15 | AT-CAL-109 | TC-025 | Must |
| FR-CAL-011 | Negative net pay handling | BO-08, BO-09 | BR-PAY-011 | UC-14 | SCR-15 | AT-CAL-02 | TC-023 | Must |
| FR-CAL-012 | Minimum and maximum deduction controls | BO-08, BO-09 | BR-PAY-012 | UC-14 | SCR-15 | AT-CAL-110 | — | Must |
| FR-CAL-013 | Deduction authorisation check | BO-08, BO-09 | BR-PAY-012, BR-LON-001 | UC-14 | SCR-15 | AT-CAL-03 | TC-024 | Must |
| FR-CAL-014 | Calculation trace | BO-08, BO-09 | BR-PAY-014 | UC-14 | SCR-15 | AT-CAL-04 | TC-010 | Must |
| FR-CAL-015 | Payroll correction handling | BO-08, BO-09 | BR-PAY-006 | UC-14 | SCR-15 | AT-CAL-111 | TC-015 | Must |
| FR-CAL-016 | Deterministic order of calculation | BO-08, BO-09 | BR-PAY-014 | UC-14 | SCR-15 | AT-CAL-04 | — | Must |
| FR-STA-001 | Statutory rule definition | BO-10, BO-18 | BR-STA-001 | UC-13 | SCR-25 | AT-STA-101 | — | Must |
| FR-STA-002 | Progressive brackets and thresholds | BO-10, BO-18 | BR-STA-001 | UC-13 | SCR-25 | AT-STA-102 | — | Must |
| FR-STA-003 | Taxable income definition | BO-10, BO-18 | BR-STA-001 | UC-13 | SCR-25 | AT-STA-103 | TC-010 | Must |
| FR-STA-004 | Effective dating and versioning | BO-10, BO-18 | BR-PAY-002 | UC-13 | SCR-25 | AT-STA-03 | TC-017 | Must |
| FR-STA-005 | Verification reference | BO-10, BO-18 | BR-STA-002 | UC-13 | SCR-25 | AT-STA-01 | TC-038 | Must |
| FR-STA-006 | Approval and activation | BO-10, BO-18 | BR-STA-002, BR-SEC-002 | UC-13 | SCR-25 | AT-STA-01 | TC-038 | Must |
| FR-STA-007 | Rule test cases | BO-10, BO-18 | BR-STA-002 | UC-13 | SCR-25 | AT-STA-104 | TC-038 | Must |
| FR-STA-008 | Historical preservation | BO-10, BO-18 | BR-STA-003 | UC-13 | SCR-25 | AT-STA-02 | TC-017 | Must |
| FR-STA-009 | Future rule changes | BO-10, BO-18 | BR-STA-003 | UC-13 | SCR-25 | AT-STA-02 | TC-017 | Must |
| FR-STA-010 | Employer and employee contributions | BO-10, BO-18 | BR-PAY-004 | UC-13 | SCR-25 | AT-STA-105 | TC-010 | Must |
| FR-STA-011 | Currency and exchange rate for statutory calculation | BO-10, BO-18 | BR-PAY-009 | UC-13 | SCR-25 | AT-STA-106 | — | Must |
| FR-STA-012 | Statutory summaries for filing preparation | BO-10, BO-18 | BR-RPT-001 | UC-13 | SCR-25 | AT-STA-107 | — | Should |
| FR-STA-013 | Missing rule exception | BO-10, BO-18 | BR-STA-001 | UC-13 | SCR-25 | AT-STA-108 | — | Must |
| FR-PSL-001 | Payslip content | BO-08, BO-17 | BR-PSL-001 | UC-15 | SCR-17 | AT-PSL-101 | — | Must |
| FR-PSL-002 | PDF generation | BO-08, BO-17 | — | UC-15 | SCR-17 | AT-PSL-02 | TC-027 | Must |
| FR-PSL-003 | English and Khmer text | BO-08, BO-17 | — | UC-15 | SCR-17 | AT-PSL-02 | TC-027 | Must |
| FR-PSL-004 | Generation only from finalized results | BO-08, BO-17 | BR-PAY-005 | UC-15 | SCR-17 | AT-PSL-102 | — | Must |
| FR-PSL-005 | Employee self-service access | BO-08, BO-17 | BR-PSL-001 | UC-15 | SCR-17 | AT-PSL-01 | TC-016 | Must |
| FR-PSL-006 | Controlled download permissions | BO-08, BO-17 | BR-SEC-001, BR-DOC-001 | UC-15 | SCR-17 | AT-PSL-01 | TC-016 | Must |
| FR-PSL-007 | Email delivery | BO-08, BO-17 | — | UC-15 | SCR-17 | AT-PSL-103 | — | Should |
| FR-PSL-008 | Payslip reissue | BO-08, BO-17 | BR-PSL-002 | UC-15 | SCR-17 | AT-PSL-03 | — | Must |
| FR-PSL-009 | Historical payslip access | BO-08, BO-17 | — | UC-15 | SCR-17 | AT-PSL-104 | — | Must |
| FR-PSL-010 | No disclosure of others’ data | BO-08, BO-17 | BR-PSL-001 | UC-15 | SCR-17 | AT-PSL-01 | TC-016 | Must |
| FR-PSL-011 | Template management | BO-08, BO-17 | — | UC-15 | SCR-17 | AT-PSL-105 | — | Should |
| FR-PPM-001 | Payment batch preparation | BO-09, BO-10 | BR-PPM-002 | UC-16 | SCR-18 | AT-PPM-101 | — | Must |
| FR-PPM-002 | Batch approval | BO-09, BO-10 | BR-SEC-002 | UC-16 | SCR-18 | AT-PPM-102 | — | Must |
| FR-PPM-003 | Bank transfer export | BO-09, BO-10 | BR-SEC-003 | UC-16 | SCR-18 | AT-PPM-103 | — | Should |
| FR-PPM-004 | Cash payment recording | BO-09, BO-10 | — | UC-16 | SCR-18 | AT-PPM-104 | — | Should |
| FR-PPM-005 | Payment reference and date | BO-09, BO-10 | — | UC-16 | SCR-18 | AT-PPM-105 | — | Must |
| FR-PPM-006 | Payment status tracking | BO-09, BO-10 | BR-PPM-001 | UC-16 | SCR-18 | AT-PPM-01 | TC-013, TC-018 | Must |
| FR-PPM-007 | Failed payment tracking | BO-09, BO-10 | BR-PPM-003 | UC-16 | SCR-18 | AT-PPM-02 | TC-018 | Must |
| FR-PPM-008 | Partial payment tracking | BO-09, BO-10 | — | UC-16 | SCR-18 | AT-PPM-106 | — | Should |
| FR-PPM-009 | Payment status import | BO-09, BO-10 | BR-IMP-001 | UC-16 | SCR-18 | AT-PPM-02 | TC-018 | Should |
| FR-PPM-010 | Reconciliation | BO-09, BO-10 | BR-PPM-004, BR-PAY-010 | UC-16 | SCR-18 | AT-PPM-02 | TC-018, TC-031 | Must |
| FR-PPM-011 | Payment confirmation to employees | BO-09, BO-10 | — | UC-16 | SCR-18 | AT-PPM-107 | — | Should |
| FR-PPM-012 | Payment history | BO-09, BO-10 | BR-AUD-001 | UC-16 | SCR-18 | AT-PPM-108 | — | Must |
| FR-PPM-013 | Duplicate payment prevention | BO-09, BO-10 | BR-PPM-002 | UC-16 | SCR-18 | AT-PPM-03 | — | Must |
| FR-LON-001 | Advance and loan requests | BO-11 | — | UC-19 | SCR-27 | AT-LON-101 | — | Could |
| FR-LON-002 | Approval | BO-11 | BR-SEC-002 | UC-19 | SCR-27 | AT-LON-102 | — | Could |
| FR-LON-003 | Deduction authorisation | BO-11 | BR-LON-001 | UC-19 | SCR-27 | AT-LON-01 | TC-024 | Could |
| FR-LON-004 | Repayment schedule | BO-11 | — | UC-19 | SCR-27 | AT-LON-103 | — | Could |
| FR-LON-005 | Payroll deduction of instalments | BO-11 | BR-LON-001 | UC-19 | SCR-27 | AT-LON-01, AT-LON-02 | TC-024 | Could |
| FR-LON-006 | Outstanding balance | BO-11 | BR-LON-002 | UC-19 | SCR-27 | AT-LON-02 | — | Could |
| FR-LON-007 | Early repayment | BO-11 | BR-LON-002 | UC-19 | SCR-27 | AT-LON-104 | — | Could |
| FR-LON-008 | Loan closure and write-off | BO-11 | BR-SEC-002 | UC-19 | SCR-27 | AT-LON-105 | — | Could |
| FR-LON-009 | Adjustment history | BO-11 | BR-AUD-001 | UC-19 | SCR-27 | AT-LON-02 | — | Could |
| FR-LON-010 | Separation review | BO-11 | BR-PAY-014 | UC-19 | SCR-27 | AT-LON-106 | — | Could |
| FR-BEN-001 | Benefit types and plans | BO-12 | — | UC-04 | SCR-04 | AT-BEN-101 | — | Could |
| FR-BEN-002 | Eligibility | BO-12 | — | UC-04 | SCR-04 | AT-BEN-102 | — | Could |
| FR-BEN-003 | Enrolment | BO-12 | — | UC-04 | SCR-04 | AT-BEN-103 | — | Could |
| FR-BEN-004 | Employer cost and employee contribution | BO-12 | BR-BEN-001, BR-PAY-012 | UC-04 | SCR-04 | AT-BEN-01 | — | Could |
| FR-BEN-005 | Benefit changes and termination | BO-12 | — | UC-04 | SCR-04 | AT-BEN-104 | — | Could |
| FR-BEN-006 | Distinction from cash earnings | BO-12 | BR-BEN-001 | UC-04 | SCR-04 | AT-BEN-01 | — | Could |
| FR-BEN-007 | Benefit reports | BO-12 | — | UC-04 | SCR-04 | AT-BEN-105 | — | Could |
| FR-PRF-001 | Review cycles | BO-13 | — | UC-21 | SCR-28 | AT-PRF-101 | — | Could |
| FR-PRF-002 | Objectives and KPIs | BO-13 | — | UC-21 | SCR-28 | AT-PRF-102 | — | Could |
| FR-PRF-003 | Competency assessments | BO-13 | — | UC-21 | SCR-28 | AT-PRF-103 | — | Could |
| FR-PRF-004 | Self-assessment | BO-13 | — | UC-21 | SCR-28 | AT-PRF-104 | — | Could |
| FR-PRF-005 | Manager evaluation and ratings | BO-13 | — | UC-21 | SCR-28 | AT-PRF-02 | — | Could |
| FR-PRF-006 | Approval | BO-13 | BR-SEC-002 | UC-21 | SCR-28 | AT-PRF-105 | — | Could |
| FR-PRF-007 | Development plans | BO-13 | — | UC-21 | SCR-28 | AT-PRF-106 | — | Could |
| FR-PRF-008 | Confidential access | BO-13 | BR-SEC-001 | UC-21 | SCR-28 | AT-PRF-01 | — | Could |
| FR-PRF-009 | Performance history | BO-13 | — | UC-21 | SCR-28 | AT-PRF-107 | — | Could |
| FR-PRF-010 | Configurable forms and scales | BO-13 | — | UC-21 | SCR-28 | AT-PRF-02 | — | Could |
| FR-TRN-001 | Courses and providers | BO-13 | — | UC-22 | SCR-29 | AT-TRN-101 | — | Could |
| FR-TRN-002 | Sessions and enrolment | BO-13 | — | UC-22 | SCR-29 | AT-TRN-102 | — | Could |
| FR-TRN-003 | Training attendance and completion | BO-13 | — | UC-22 | SCR-29 | AT-TRN-103 | — | Could |
| FR-TRN-004 | Certifications and expiry | BO-13 | — | UC-22 | SCR-29 | AT-TRN-01 | — | Could |
| FR-TRN-005 | Training costs | BO-13 | — | UC-22 | SCR-29 | AT-TRN-104 | — | Could |
| FR-TRN-006 | Training history | BO-13 | — | UC-22 | SCR-29 | AT-TRN-105 | — | Could |
| FR-TRN-007 | Skills development plans | BO-13 | — | UC-22 | SCR-29 | AT-TRN-106 | — | Could |
| FR-TRN-008 | Training reports | BO-13 | — | UC-22 | SCR-29 | AT-TRN-107 | — | Could |
| FR-ESS-001 | Personal profile view | BO-14, BO-17 | BR-SEC-001 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-101 | — | Must |
| FR-ESS-002 | Leave requests and balances | BO-14, BO-17 | — | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-102 | — | Must |
| FR-ESS-003 | Attendance view and correction requests | BO-14, BO-17 | BR-ATT-001 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-103 | — | Must |
| FR-ESS-004 | Work schedule view | BO-14, BO-17 | — | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-104 | — | Must |
| FR-ESS-005 | Payslip access | BO-14, BO-17 | BR-PSL-001 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-105 | — | Must |
| FR-ESS-006 | Authorised document download | BO-14, BO-17 | BR-DOC-001 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-106 | — | Should |
| FR-ESS-007 | Permitted contact updates | BO-14, BO-17 | BR-AUD-001 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-107 | — | Should |
| FR-ESS-008 | Change requests for controlled data | BO-14, BO-17 | BR-SEC-003 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-02 | TC-037 | Must |
| FR-ESS-009 | General requests and status tracking | BO-14, BO-17 | — | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-108 | — | Should |
| FR-ESS-010 | Notifications | BO-14, BO-17 | — | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-109 | — | Must |
| FR-ESS-011 | No direct modification of controlled records | BO-14, BO-17 | BR-SEC-001 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-01 | — | Must |
| FR-ESS-012 | Manager self-service | BO-14, BO-17 | BR-SEC-004 | UC-08, UC-10, UC-15 | SCR-19 | AT-ESS-110 | TC-035 | Must |
| FR-DOC-001 | Document types | BO-16 | BR-DOC-001 | UC-04, UC-07 | SCR-04 | AT-DOC-101 | — | Must |
| FR-DOC-002 | Upload and association | BO-16 | — | UC-04, UC-07 | SCR-04 | AT-DOC-102 | — | Must |
| FR-DOC-003 | Metadata | BO-16 | — | UC-04, UC-07 | SCR-04 | AT-DOC-103 | — | Must |
| FR-DOC-004 | Classification-based access | BO-16 | BR-DOC-001 | UC-04, UC-07 | SCR-04 | AT-DOC-01 | — | Must |
| FR-DOC-005 | Version history | BO-16 | — | UC-04, UC-07 | SCR-04 | AT-DOC-104 | — | Must |
| FR-DOC-006 | Download controls | BO-16 | BR-DOC-001 | UC-04, UC-07 | SCR-04 | AT-DOC-105 | — | Must |
| FR-DOC-007 | Audit trail | BO-16 | BR-AUD-001 | UC-04, UC-07 | SCR-04 | AT-DOC-01 | TC-020 | Must |
| FR-DOC-008 | File type and size restrictions | BO-16 | BR-DOC-002 | UC-04, UC-07 | SCR-04 | AT-DOC-02 | — | Must |
| FR-DOC-009 | Secure storage | BO-16 | BR-DOC-002 | UC-04, UC-07 | SCR-04 | AT-DOC-106 | — | Must |
| FR-DOC-010 | Expiry reminders | BO-16 | — | UC-04, UC-07 | SCR-04 | AT-DOC-107 | — | Should |
| FR-DOC-011 | Retention and disposal | BO-16 | — | UC-04, UC-07 | SCR-04 | AT-DOC-108 | — | Should |
| FR-DOC-012 | Missing document tracking | BO-16 | — | UC-04, UC-07 | SCR-04 | AT-DOC-109 | — | Should |
| FR-NTF-001 | Probation and contract reminders | BO-14 | — | — | SCR-31 | AT-NTF-101 | — | Must |
| FR-NTF-002 | Missing attendance alerts | BO-14 | — | — | SCR-31 | AT-NTF-102 | — | Must |
| FR-NTF-003 | Pending leave approvals | BO-14 | — | — | SCR-31 | AT-NTF-02 | — | Must |
| FR-NTF-004 | Leave balance alerts | BO-14 | — | — | SCR-31 | AT-NTF-103 | — | Should |
| FR-NTF-005 | Payroll processing reminders | BO-14 | — | — | SCR-31 | AT-NTF-104 | — | Must |
| FR-NTF-006 | Payroll approval notifications | BO-14 | — | — | SCR-31 | AT-NTF-105 | — | Must |
| FR-NTF-007 | Payslip availability | BO-14 | — | — | SCR-31 | AT-NTF-01 | — | Must |
| FR-NTF-008 | Certification expiry reminders | BO-14 | — | — | SCR-31 | AT-NTF-106 | — | Should |
| FR-NTF-009 | Onboarding and offboarding tasks | BO-14 | — | — | SCR-31 | AT-NTF-107 | — | Should |
| FR-NTF-010 | In-app and email channels | BO-14 | — | — | SCR-31 | AT-NTF-108 | — | Must |
| FR-NTF-011 | Configurable rules | BO-14 | — | — | SCR-31 | AT-NTF-109 | — | Should |
| FR-NTF-012 | Sensitive content protection | BO-14 | BR-SEC-001 | — | SCR-31 | AT-NTF-01 | — | Must |
| FR-DSH-001 | HR Director dashboard | BO-14 | — | — | SCR-02, SCR-19 | AT-DSH-101 | — | Should |
| FR-DSH-002 | HR Officer dashboard | BO-14 | — | — | SCR-02, SCR-19 | AT-DSH-102 | — | Should |
| FR-DSH-003 | Payroll Manager dashboard | BO-14 | BR-SEC-001 | — | SCR-02, SCR-19 | AT-DSH-01 | — | Should |
| FR-DSH-004 | Department Manager dashboard | BO-14 | BR-SEC-004 | — | SCR-02, SCR-19 | AT-DSH-103 | — | Should |
| FR-DSH-005 | Employee dashboard | BO-14 | BR-SEC-001 | — | SCR-02, SCR-19 | AT-DSH-104 | — | Must |
| FR-DSH-006 | Authorisation of widgets | BO-14 | BR-SEC-001 | — | SCR-02, SCR-19 | AT-DSH-01 | — | Must |
| FR-DSH-007 | Consistency with reports | BO-14 | BR-RPT-001 | — | SCR-02, SCR-19 | AT-DSH-105 | — | Should |
| FR-RPT-001 | Employee reports | BO-14, BO-18 | — | UC-20 | SCR-20 | AT-RPT-101 | — | Must |
| FR-RPT-002 | Attendance reports | BO-14, BO-18 | — | UC-20 | SCR-20 | AT-RPT-102 | — | Must |
| FR-RPT-003 | Leave reports | BO-14, BO-18 | — | UC-20 | SCR-20 | AT-RPT-103 | — | Must |
| FR-RPT-004 | Payroll reports | BO-14, BO-18 | BR-RPT-001 | UC-20 | SCR-20 | AT-RPT-01 | — | Must |
| FR-RPT-005 | Other reports | BO-14, BO-18 | — | UC-20 | SCR-20 | AT-RPT-104 | — | Should |
| FR-RPT-006 | Report header information | BO-14, BO-18 | BR-RPT-001 | UC-20 | SCR-20 | AT-RPT-02 | — | Must |
| FR-RPT-007 | Exports | BO-14, BO-18 | — | UC-20 | SCR-20 | AT-RPT-105 | — | Must |
| FR-RPT-008 | Report permissions and scope | BO-14, BO-18 | BR-SEC-001, BR-SEC-004 | UC-20 | SCR-20 | AT-RPT-106 | TC-003, TC-019 | Must |
| FR-RPT-009 | Reconciliation checks | BO-14, BO-18 | BR-PAY-010 | UC-20 | SCR-20 | AT-RPT-01 | TC-031 | Must |
| FR-RPT-010 | Export logging and controls | BO-14, BO-18 | BR-RPT-002 | UC-20 | SCR-20 | AT-RPT-03 | — | Must |
| FR-RPT-011 | Background generation | BO-14, BO-18 | — | UC-20 | SCR-20 | AT-RPT-107 | — | Should |
| FR-IMP-001 | Employee import | BO-01, BO-18 | BR-EMP-001, BR-IMP-001 | UC-04 | SCR-30 | AT-IMP-02 | TC-002 | Must |
| FR-IMP-002 | Organisational structure import | BO-01, BO-18 | — | UC-04 | SCR-30 | AT-IMP-101 | — | Must |
| FR-IMP-003 | Salary structure import | BO-01, BO-18 | BR-SEC-002 | UC-04 | SCR-30 | AT-IMP-102 | TC-028 | Should |
| FR-IMP-004 | Attendance import | BO-01, BO-18 | BR-ATT-003 | UC-04 | SCR-30 | AT-IMP-103 | — | Must |
| FR-IMP-005 | Leave balance import | BO-01, BO-18 | BR-LEV-001 | UC-04 | SCR-30 | AT-IMP-104 | — | Must |
| FR-IMP-006 | Opening loan balance import | BO-01, BO-18 | BR-LON-002 | UC-04 | SCR-30 | AT-IMP-105 | — | Could |
| FR-IMP-007 | Payroll payment status import | BO-01, BO-18 | BR-PPM-001 | UC-04 | SCR-30 | AT-IMP-106 | — | Should |
| FR-IMP-008 | Templates and accepted formats | BO-01, BO-18 | — | UC-04 | SCR-30 | AT-IMP-107 | — | Must |
| FR-IMP-009 | Validation, preview and error reports | BO-01, BO-18 | — | UC-04 | SCR-30 | AT-IMP-02 | — | Must |
| FR-IMP-010 | Import history and permissions | BO-01, BO-18 | BR-AUD-001 | UC-04 | SCR-30 | AT-IMP-108 | — | Must |
| FR-IMP-011 | Rollback and correction | BO-01, BO-18 | BR-IMP-001 | UC-04 | SCR-30 | AT-IMP-03 | — | Should |
| FR-IMP-012 | No overwrite of controlled records | BO-01, BO-18 | BR-IMP-001, BR-PAY-005 | UC-04 | SCR-30 | AT-IMP-01 | TC-028 | Must |
| FR-IMP-013 | Exports | BO-01, BO-18 | BR-RPT-002 | UC-04 | SCR-30 | AT-IMP-109 | — | Must |

# 23. Glossary

| Term | Definition |
| --- | --- |
| Accrual | Periodic addition to a leave balance under a leave policy |
| Adjustment (payroll) | Item in a later run that corrects a finalized payroll result, linked to the original period and run |
| Approval chain | Ordered set of approvers required for a request or payroll run |
| Assignment | Effective-dated placement of an employee in branch, department, position, manager, cost centre and payroll calendar |
| Audit trail | Append-only, hash-chained record of actions with before and after values |
| Calculation trace | Stored explanation of how a payroll item was calculated (formula, inputs, versions, rounding) |
| Carry-forward | Transfer of unused leave to the next leave year under policy limits |
| Cost centre | Accounting unit to which payroll cost is allocated |
| Cut-off | Date after which attendance, leave and overtime for a payroll period are locked |
| Data scope | Limitation of a user’s access to a company, branch, department, reporting line or own records |
| Effective date | Date from which a record version applies |
| Employer contribution | Amount payable by the employer (e.g., social security) that does not reduce net pay |
| Exception (payroll) | Validation finding on a payroll result, Blocking or Warning |
| Finalized | Payroll run status after approval in which results are locked and immutable |
| Gross pay | Total cash earnings for the period before deductions |
| Idempotency key | Client-supplied key ensuring a repeated request has only one effect |
| Input snapshot | Stored set of inputs used to calculate an employee’s payroll for a run |
| Net pay | Gross pay minus total deductions; the amount payable to the employee |
| Off-cycle run | Payroll run outside the regular schedule (e.g., final pay, bonus) |
| Payroll calendar | Set of payroll periods with cut-off, approval and payment dates |
| Payroll period | Date range for which pay is calculated |
| Payroll run | One calculation and approval cycle for a period and scope |
| Payment status | State of salary payment (Pending, Paid, Failed…), separate from run status |
| Proration | Proportional calculation of an amount for part of a period |
| Retroactive (retro) adjustment | Difference arising from a change effective in an already finalized period, paid or recovered in a current run |
| Reduced-SoD mode | Configuration for small organisations allowing one person to perform two control steps, with flagged review |
| Rule version | Effective-dated, approved version of a payroll or statutory rule |
| Segment | Part of a payroll period in which all inputs are constant |
| Separation of duties (SoD) | Control requiring different people to prepare, approve and finalize |
| Statutory rule | Configured rule for tax, social security or other legally required payroll items, activated only after verification |
| Supplemental run | Additional run for selected employees in a period, e.g., to pay a correction urgently |
| Total deductions | Sum of employee deductions (statutory and authorised other deductions) |
| Work date | Date to which attendance is attributed — the start date of the shift |

# Appendix A. Functional Requirements Catalogue

Consolidated list of all functional requirements (Deliverable 2). Full context is in Section 6.

| ID | Module | Requirement | Priority | Src | Acceptance |
| --- | --- | --- | --- | --- | --- |
| FR-AUTH-001 | AUTH | Login and logout | Must | C | AT-AUTH-101 |
| FR-AUTH-002 | AUTH | Password management | Must | C | AT-AUTH-102 |
| FR-AUTH-003 | AUTH | Password reset | Must | C | AT-AUTH-103 |
| FR-AUTH-004 | AUTH | Account activation and deactivation | Must | C | AT-AUTH-04 |
| FR-AUTH-005 | AUTH | User profile management | Should | C | AT-AUTH-104 |
| FR-AUTH-006 | AUTH | Role assignment | Must | C | AT-AUTH-02 |
| FR-AUTH-007 | AUTH | Permission management and custom roles | Must | C | AT-AUTH-02 |
| FR-AUTH-008 | AUTH | Session management | Must | C | AT-AUTH-04 |
| FR-AUTH-009 | AUTH | Failed-login protection | Must | C | AT-AUTH-01 |
| FR-AUTH-010 | AUTH | Optional multi-factor authentication | Should | C | AT-AUTH-105 |
| FR-AUTH-011 | AUTH | User activity logging | Must | C | AT-AUTH-01 |
| FR-AUTH-012 | AUTH | Employee-to-user linking | Must | C | AT-AUTH-03 |
| FR-AUTH-013 | AUTH | Server-side authorisation | Must | P | AT-AUTH-106 |
| FR-AUTH-014 | AUTH | Periodic access review | Should | P | AT-AUTH-107 |
| FR-ORG-001 | ORG | Company profile | Must | C | AT-ORG-101 |
| FR-ORG-002 | ORG | Branch management | Must | C | AT-ORG-102 |
| FR-ORG-003 | ORG | Division, department, unit and team management | Must | C | AT-ORG-01 |
| FR-ORG-004 | ORG | Job positions | Must | C | AT-ORG-103 |
| FR-ORG-005 | ORG | Job grades | Should | C | AT-ORG-104 |
| FR-ORG-006 | ORG | Reporting relationships and hierarchy | Must | C | AT-ORG-01 |
| FR-ORG-007 | ORG | Cost centres | Must | C | AT-ORG-03 |
| FR-ORG-008 | ORG | Employment locations | Should | C | AT-ORG-105 |
| FR-ORG-009 | ORG | Working-day patterns | Must | C | AT-ORG-106 |
| FR-ORG-010 | ORG | Public holiday calendars | Must | C | AT-ORG-02 |
| FR-ORG-011 | ORG | Fiscal-year settings | Should | C | AT-ORG-107 |
| FR-ORG-012 | ORG | Payroll calendar settings | Must | C | AT-ORG-108 |
| FR-ORG-013 | ORG | Effective-dated structure changes | Must | P | AT-ORG-109 |
| FR-EMP-001 | EMP | Create employee record | Must | C | AT-EMP-101 |
| FR-EMP-002 | EMP | Employee ID generation and uniqueness | Must | C | AT-EMP-01 |
| FR-EMP-003 | EMP | Personal and contact information | Must | C | AT-EMP-102 |
| FR-EMP-004 | EMP | Emergency contacts | Should | C | AT-EMP-103 |
| FR-EMP-005 | EMP | Optional sensitive fields | Must | C | AT-EMP-04 |
| FR-EMP-006 | EMP | Effective-dated assignment | Must | C | AT-EMP-03 |
| FR-EMP-007 | EMP | Employment type and category | Must | C | AT-EMP-104 |
| FR-EMP-008 | EMP | Bank payment details | Must | C | AT-EMP-02 |
| FR-EMP-009 | EMP | Qualifications, experience, skills and certifications | Should | C | AT-EMP-105 |
| FR-EMP-010 | EMP | Employee history | Must | C | AT-EMP-03 |
| FR-EMP-011 | EMP | Duplicate person detection | Should | P | AT-EMP-106 |
| FR-EMP-012 | EMP | Field-level access control | Must | C | AT-EMP-02 |
| FR-EMP-013 | EMP | Change approval for sensitive fields | Should | P | AT-EMP-107 |
| FR-EMP-014 | EMP | Employee directory | Must | C | AT-EMP-108 |
| FR-EMP-015 | EMP | Rehire | Should | P | AT-EMP-109 |
| FR-REC-001 | REC | Job requisitions | Could | C | AT-REC-01 |
| FR-REC-002 | REC | Position approval | Could | C | AT-REC-01 |
| FR-REC-003 | REC | Job vacancies and descriptions | Could | C | AT-REC-01 |
| FR-REC-004 | REC | Applicant profiles | Could | C | AT-REC-101 |
| FR-REC-005 | REC | CV and document uploads | Could | C | AT-REC-102 |
| FR-REC-006 | REC | Configurable stages and application status | Could | C | AT-REC-103 |
| FR-REC-007 | REC | Interview scheduling | Could | C | AT-REC-104 |
| FR-REC-008 | REC | Interview feedback and evaluation | Could | C | AT-REC-105 |
| FR-REC-009 | REC | Offer letters | Could | C | AT-REC-106 |
| FR-REC-010 | REC | Recruitment approval | Could | C | AT-REC-107 |
| FR-REC-011 | REC | Rejection and withdrawal | Could | C | AT-REC-108 |
| FR-REC-012 | REC | Applicant data retention | Could | C | AT-REC-03 |
| FR-REC-013 | REC | Candidate-to-employee conversion | Could | C | AT-REC-02 |
| FR-REC-014 | REC | Recruitment reports | Could | C | AT-REC-109 |
| FR-ONB-001 | ONB | Checklist templates | Must | C | AT-ONB-01 |
| FR-ONB-002 | ONB | Onboarding checklist generation | Must | C | AT-ONB-01 |
| FR-ONB-003 | ONB | Task completion and evidence | Must | C | AT-ONB-101 |
| FR-ONB-004 | ONB | Policy acknowledgement | Should | C | AT-ONB-102 |
| FR-ONB-005 | ONB | Probation review | Must | C | AT-ONB-103 |
| FR-ONB-006 | ONB | Separation recording | Must | C | AT-ONB-02 |
| FR-ONB-007 | ONB | Exit interview | Should | C | AT-ONB-104 |
| FR-ONB-008 | ONB | Asset return | Should | C | AT-ONB-105 |
| FR-ONB-009 | ONB | Access revocation | Must | C | AT-ONB-02 |
| FR-ONB-010 | ONB | Final pay review | Must | C | AT-ONB-03 |
| FR-ONB-011 | ONB | Final payroll approval | Must | C | AT-ONB-03 |
| FR-ONB-012 | ONB | Employment documentation | Should | C | AT-ONB-106 |
| FR-ONB-013 | ONB | Escalation of overdue tasks | Should | P | AT-ONB-107 |
| FR-CON-001 | CON | Contract creation | Must | C | AT-CON-01 |
| FR-CON-002 | CON | Contract numbering | Must | C | AT-CON-101 |
| FR-CON-003 | CON | Contract templates | Should | C | AT-CON-102 |
| FR-CON-004 | CON | Contract approval | Must | C | AT-CON-103 |
| FR-CON-005 | CON | Contract attachments | Must | C | AT-CON-104 |
| FR-CON-006 | CON | Contract amendments and versions | Must | C | AT-CON-01, AT-CON-02 |
| FR-CON-007 | CON | Renewal history | Must | C | AT-CON-105 |
| FR-CON-008 | CON | Salary terms linkage | Must | C | AT-CON-02 |
| FR-CON-009 | CON | Expiration reminders | Must | C | AT-CON-106 |
| FR-CON-010 | CON | Retroactive amendment handling | Must | P | AT-CON-03 |
| FR-CON-011 | CON | Fixed-term limits warning | Should | P | AT-CON-107 |
| FR-CON-012 | CON | Employee acknowledgement | Could | P | AT-CON-108 |
| FR-LCY-001 | LCY | Status state machine | Must | C | AT-LCY-01 |
| FR-LCY-002 | LCY | Effective-dated status history | Must | C | AT-LCY-03 |
| FR-LCY-003 | LCY | Separate status dimensions | Must | C | AT-LCY-101 |
| FR-LCY-004 | LCY | Approval of sensitive transitions | Must | P | AT-LCY-102 |
| FR-LCY-005 | LCY | Scheduled transitions | Should | C | AT-LCY-103 |
| FR-LCY-006 | LCY | Login consequences | Must | C | AT-LCY-104 |
| FR-LCY-007 | LCY | Attendance and leave consequences | Must | C | AT-LCY-105 |
| FR-LCY-008 | LCY | Payroll eligibility | Must | C | AT-LCY-02 |
| FR-LCY-009 | LCY | Benefits consequences | Should | C | AT-LCY-106 |
| FR-LCY-010 | LCY | No deletion of history | Must | C | AT-LCY-107 |
| FR-LCY-011 | LCY | Report filtering by status at a date | Must | C | AT-LCY-03 |
| FR-ATT-001 | ATT | Attendance event capture | Must | C | AT-ATT-101 |
| FR-ATT-002 | ATT | Daily attendance records | Must | C | AT-ATT-102 |
| FR-ATT-003 | ATT | Late arrival and early departure | Must | C | AT-ATT-103 |
| FR-ATT-004 | ATT | Absence detection | Must | C | AT-ATT-104 |
| FR-ATT-005 | ATT | Break tracking | Should | C | AT-ATT-105 |
| FR-ATT-006 | ATT | Missing punch handling | Must | C | AT-ATT-03 |
| FR-ATT-007 | ATT | Duplicate event detection | Must | C | AT-ATT-02 |
| FR-ATT-008 | ATT | Attendance correction requests | Must | C | AT-ATT-01 |
| FR-ATT-009 | ATT | Correction approval preserving history | Must | C | AT-ATT-01 |
| FR-ATT-010 | ATT | Manual attendance entry | Must | C | AT-ATT-106 |
| FR-ATT-011 | ATT | Attendance approval for payroll | Must | C | AT-ATT-04 |
| FR-ATT-012 | ATT | Device integration | Should | C | AT-ATT-02 |
| FR-ATT-013 | ATT | Device employee mapping and quarantine | Should | P | AT-ATT-107 |
| FR-ATT-014 | ATT | Attendance history and reports | Must | C | AT-ATT-108 |
| FR-ATT-015 | ATT | No biometric template storage | Must | P | AT-ATT-109 |
| FR-SHF-001 | SHF | Shift templates | Must | C | AT-SHF-101 |
| FR-SHF-002 | SHF | Standard schedules | Must | C | AT-SHF-102 |
| FR-SHF-003 | SHF | Rotating shifts | Should | C | AT-SHF-103 |
| FR-SHF-004 | SHF | Day and night shifts | Must | C | AT-SHF-104 |
| FR-SHF-005 | SHF | Flexible schedules | Could | C | AT-SHF-105 |
| FR-SHF-006 | SHF | Shift assignments and changes | Must | C | AT-SHF-02 |
| FR-SHF-007 | SHF | Rest days and break schedules | Must | C | AT-SHF-106 |
| FR-SHF-008 | SHF | Public holidays in schedules | Must | C | AT-SHF-107 |
| FR-SHF-009 | SHF | Overtime eligibility on shifts | Must | C | AT-SHF-108 |
| FR-SHF-010 | SHF | Shift swaps | Should | C | AT-SHF-03 |
| FR-SHF-011 | SHF | Schedule publication | Should | C | AT-SHF-109 |
| FR-SHF-012 | SHF | Overnight attribution | Must | C | AT-SHF-01 |
| FR-SHF-013 | SHF | Minimum rest validation | Should | P | AT-SHF-110 |
| FR-LEV-001 | LEV | Leave types | Must | C | AT-LEV-101 |
| FR-LEV-002 | LEV | Versioned leave policies | Must | C | AT-LEV-102 |
| FR-LEV-003 | LEV | Policy assignment | Must | C | AT-LEV-103 |
| FR-LEV-004 | LEV | Leave requests | Must | C | AT-LEV-01 |
| FR-LEV-005 | LEV | Duration calculation | Must | C | AT-LEV-02 |
| FR-LEV-006 | LEV | Approval workflow | Must | C | AT-LEV-03 |
| FR-LEV-007 | LEV | Leave balances | Must | C | AT-LEV-01, AT-LEV-03 |
| FR-LEV-008 | LEV | Leave accrual | Must | C | AT-LEV-104 |
| FR-LEV-009 | LEV | Carry-forward and expiry | Must | C | AT-LEV-105 |
| FR-LEV-010 | LEV | Leave encashment | Could | C | AT-LEV-106 |
| FR-LEV-011 | LEV | Leave cancellation | Must | C | AT-LEV-04 |
| FR-LEV-012 | LEV | Leave calendar | Should | C | AT-LEV-107 |
| FR-LEV-013 | LEV | Leave history and manual adjustments | Must | C | AT-LEV-108 |
| FR-LEV-014 | LEV | Effect on attendance and payroll | Must | C | AT-LEV-03 |
| FR-LEV-015 | LEV | Supporting documents | Should | C | AT-LEV-109 |
| FR-OVT-001 | OVT | Overtime requests | Should | C | AT-OVT-101 |
| FR-OVT-002 | OVT | Overtime detection | Must | C | AT-OVT-01 |
| FR-OVT-003 | OVT | Overtime eligibility | Must | C | AT-OVT-102 |
| FR-OVT-004 | OVT | Overtime categories | Must | C | AT-OVT-103 |
| FR-OVT-005 | OVT | Overtime approval | Must | C | AT-OVT-01, AT-OVT-03 |
| FR-OVT-006 | OVT | Configurable overtime rates | Must | C | AT-OVT-02 |
| FR-OVT-007 | OVT | Distinct overtime quantities | Must | C | AT-OVT-01 |
| FR-OVT-008 | OVT | Overtime calculation | Must | C | AT-OVT-02 |
| FR-OVT-009 | OVT | Overtime caps | Should | P | AT-OVT-104 |
| FR-OVT-010 | OVT | Overtime history and reports | Must | C | AT-OVT-105 |
| FR-OVT-011 | OVT | Late approvals | Must | P | AT-OVT-106 |
| FR-PCF-001 | PCF | Payroll periods and frequencies | Must | C | AT-PCF-101 |
| FR-PCF-002 | PCF | Salary components | Must | C | AT-PCF-102 |
| FR-PCF-003 | PCF | Earnings, allowances, bonuses and commissions | Must | C | AT-PCF-103 |
| FR-PCF-004 | PCF | Deductions and contributions | Must | C | AT-PCF-104 |
| FR-PCF-005 | PCF | Benefits classification | Should | C | AT-PCF-105 |
| FR-PCF-006 | PCF | Taxable and contribution-base classification | Must | C | AT-PCF-106 |
| FR-PCF-007 | PCF | Payroll formulas | Must | C | AT-PCF-03 |
| FR-PCF-008 | PCF | Versioning and approval of configuration | Must | C | AT-PCF-01, AT-PCF-02 |
| FR-PCF-009 | PCF | Rounding rules | Must | C | AT-PCF-107 |
| FR-PCF-010 | PCF | Payroll currency | Must | C | AT-PCF-108 |
| FR-PCF-011 | PCF | Department and branch allocation | Should | C | AT-PCF-109 |
| FR-PCF-012 | PCF | Simulation run | Should | P | AT-PCF-110 |
| FR-PCF-013 | PCF | Accounting mapping | Should | P | AT-PCF-111 |
| FR-SAL-001 | SAL | Salary structures | Must | C | AT-SAL-101 |
| FR-SAL-002 | SAL | Employee salary assignment | Must | C | AT-SAL-102 |
| FR-SAL-003 | SAL | Example components | Must | C | AT-SAL-103 |
| FR-SAL-004 | SAL | Variation by employee, grade, position, department, contract type and date | Must | C | AT-SAL-104 |
| FR-SAL-005 | SAL | Salary history | Must | C | AT-SAL-03 |
| FR-SAL-006 | SAL | Restricted access | Must | C | AT-SAL-02 |
| FR-SAL-007 | SAL | Salary change requests and approval | Must | C | AT-SAL-105 |
| FR-SAL-008 | SAL | Mid-period proration | Must | C | AT-SAL-01 |
| FR-SAL-009 | SAL | Mass salary changes | Should | C | AT-SAL-106 |
| FR-SAL-010 | SAL | Grade range validation | Should | P | AT-SAL-107 |
| FR-SAL-011 | SAL | Calculation method and treatment declaration | Must | C | AT-SAL-108 |
| FR-SAL-012 | SAL | Retroactive salary changes | Must | C | AT-SAL-109 |
| FR-PAY-001 | PAY | Create payroll run | Must | C | AT-PAY-01 |
| FR-PAY-002 | PAY | Eligible employee identification | Must | C | AT-PAY-101 |
| FR-PAY-003 | PAY | Input snapshot | Must | P | AT-PAY-102 |
| FR-PAY-004 | PAY | Attendance, overtime and leave import | Must | C | AT-PAY-103 |
| FR-PAY-005 | PAY | Calculation of earnings, deductions and net pay | Must | C | AT-PAY-104 |
| FR-PAY-006 | PAY | Validation and exception report | Must | C | AT-PAY-105 |
| FR-PAY-007 | PAY | Recalculation before approval | Must | C | AT-PAY-04 |
| FR-PAY-008 | PAY | Review and submission | Must | C | AT-PAY-106 |
| FR-PAY-009 | PAY | Approval workflow | Must | C | AT-PAY-02 |
| FR-PAY-010 | PAY | Finalization | Must | C | AT-PAY-03 |
| FR-PAY-011 | PAY | State-transition control | Must | C | AT-PAY-03 |
| FR-PAY-012 | PAY | Post-finalization corrections | Must | C | AT-PAY-107 |
| FR-PAY-013 | PAY | Off-cycle and supplemental runs | Should | C | AT-PAY-108 |
| FR-PAY-014 | PAY | Payroll totals reconciliation | Must | C | AT-PAY-05 |
| FR-PAY-015 | PAY | Close payroll period | Must | C | AT-PAY-109 |
| FR-PAY-016 | PAY | Payroll run history and comparison | Should | C | AT-PAY-110 |
| FR-CAL-001 | CAL | Gross pay calculation | Must | C | AT-CAL-101 |
| FR-CAL-002 | CAL | Total deductions and net pay | Must | C | AT-CAL-102 |
| FR-CAL-003 | CAL | Decimal precision | Must | C | AT-CAL-103 |
| FR-CAL-004 | CAL | Currency rounding | Must | C | AT-CAL-104 |
| FR-CAL-005 | CAL | Salary proration | Must | C | AT-CAL-105 |
| FR-CAL-006 | CAL | Partial-period employment | Must | C | AT-CAL-106 |
| FR-CAL-007 | CAL | Unpaid leave deductions | Must | C | AT-CAL-01 |
| FR-CAL-008 | CAL | Overtime calculation | Must | C | AT-CAL-107 |
| FR-CAL-009 | CAL | Bonus treatment | Must | C | AT-CAL-108 |
| FR-CAL-010 | CAL | Retroactive salary adjustments | Must | C | AT-CAL-109 |
| FR-CAL-011 | CAL | Negative net pay handling | Must | C | AT-CAL-02 |
| FR-CAL-012 | CAL | Minimum and maximum deduction controls | Must | C | AT-CAL-110 |
| FR-CAL-013 | CAL | Deduction authorisation check | Must | C | AT-CAL-03 |
| FR-CAL-014 | CAL | Calculation trace | Must | C | AT-CAL-04 |
| FR-CAL-015 | CAL | Payroll correction handling | Must | C | AT-CAL-111 |
| FR-CAL-016 | CAL | Deterministic order of calculation | Must | P | AT-CAL-04 |
| FR-STA-001 | STA | Statutory rule definition | Must | C | AT-STA-101 |
| FR-STA-002 | STA | Progressive brackets and thresholds | Must | C | AT-STA-102 |
| FR-STA-003 | STA | Taxable income definition | Must | C | AT-STA-103 |
| FR-STA-004 | STA | Effective dating and versioning | Must | C | AT-STA-03 |
| FR-STA-005 | STA | Verification reference | Must | C | AT-STA-01 |
| FR-STA-006 | STA | Approval and activation | Must | C | AT-STA-01 |
| FR-STA-007 | STA | Rule test cases | Must | P | AT-STA-104 |
| FR-STA-008 | STA | Historical preservation | Must | C | AT-STA-02 |
| FR-STA-009 | STA | Future rule changes | Must | C | AT-STA-02 |
| FR-STA-010 | STA | Employer and employee contributions | Must | C | AT-STA-105 |
| FR-STA-011 | STA | Currency and exchange rate for statutory calculation | Must | P | AT-STA-106 |
| FR-STA-012 | STA | Statutory summaries for filing preparation | Should | C | AT-STA-107 |
| FR-STA-013 | STA | Missing rule exception | Must | P | AT-STA-108 |
| FR-PSL-001 | PSL | Payslip content | Must | C | AT-PSL-101 |
| FR-PSL-002 | PSL | PDF generation | Must | C | AT-PSL-02 |
| FR-PSL-003 | PSL | English and Khmer text | Must | C | AT-PSL-02 |
| FR-PSL-004 | PSL | Generation only from finalized results | Must | C | AT-PSL-102 |
| FR-PSL-005 | PSL | Employee self-service access | Must | C | AT-PSL-01 |
| FR-PSL-006 | PSL | Controlled download permissions | Must | C | AT-PSL-01 |
| FR-PSL-007 | PSL | Email delivery | Should | C | AT-PSL-103 |
| FR-PSL-008 | PSL | Payslip reissue | Must | C | AT-PSL-03 |
| FR-PSL-009 | PSL | Historical payslip access | Must | C | AT-PSL-104 |
| FR-PSL-010 | PSL | No disclosure of others’ data | Must | C | AT-PSL-01 |
| FR-PSL-011 | PSL | Template management | Should | P | AT-PSL-105 |
| FR-PPM-001 | PPM | Payment batch preparation | Must | C | AT-PPM-101 |
| FR-PPM-002 | PPM | Batch approval | Must | P | AT-PPM-102 |
| FR-PPM-003 | PPM | Bank transfer export | Should | C | AT-PPM-103 |
| FR-PPM-004 | PPM | Cash payment recording | Should | C | AT-PPM-104 |
| FR-PPM-005 | PPM | Payment reference and date | Must | C | AT-PPM-105 |
| FR-PPM-006 | PPM | Payment status tracking | Must | C | AT-PPM-01 |
| FR-PPM-007 | PPM | Failed payment tracking | Must | C | AT-PPM-02 |
| FR-PPM-008 | PPM | Partial payment tracking | Should | C | AT-PPM-106 |
| FR-PPM-009 | PPM | Payment status import | Should | C | AT-PPM-02 |
| FR-PPM-010 | PPM | Reconciliation | Must | C | AT-PPM-02 |
| FR-PPM-011 | PPM | Payment confirmation to employees | Should | C | AT-PPM-107 |
| FR-PPM-012 | PPM | Payment history | Must | C | AT-PPM-108 |
| FR-PPM-013 | PPM | Duplicate payment prevention | Must | P | AT-PPM-03 |
| FR-LON-001 | LON | Advance and loan requests | Could | C | AT-LON-101 |
| FR-LON-002 | LON | Approval | Could | C | AT-LON-102 |
| FR-LON-003 | LON | Deduction authorisation | Could | C | AT-LON-01 |
| FR-LON-004 | LON | Repayment schedule | Could | C | AT-LON-103 |
| FR-LON-005 | LON | Payroll deduction of instalments | Could | C | AT-LON-01, AT-LON-02 |
| FR-LON-006 | LON | Outstanding balance | Could | C | AT-LON-02 |
| FR-LON-007 | LON | Early repayment | Could | C | AT-LON-104 |
| FR-LON-008 | LON | Loan closure and write-off | Could | C | AT-LON-105 |
| FR-LON-009 | LON | Adjustment history | Could | C | AT-LON-02 |
| FR-LON-010 | LON | Separation review | Could | C | AT-LON-106 |
| FR-BEN-001 | BEN | Benefit types and plans | Could | C | AT-BEN-101 |
| FR-BEN-002 | BEN | Eligibility | Could | C | AT-BEN-102 |
| FR-BEN-003 | BEN | Enrolment | Could | C | AT-BEN-103 |
| FR-BEN-004 | BEN | Employer cost and employee contribution | Could | C | AT-BEN-01 |
| FR-BEN-005 | BEN | Benefit changes and termination | Could | C | AT-BEN-104 |
| FR-BEN-006 | BEN | Distinction from cash earnings | Could | C | AT-BEN-01 |
| FR-BEN-007 | BEN | Benefit reports | Could | C | AT-BEN-105 |
| FR-PRF-001 | PRF | Review cycles | Could | C | AT-PRF-101 |
| FR-PRF-002 | PRF | Objectives and KPIs | Could | C | AT-PRF-102 |
| FR-PRF-003 | PRF | Competency assessments | Could | C | AT-PRF-103 |
| FR-PRF-004 | PRF | Self-assessment | Could | C | AT-PRF-104 |
| FR-PRF-005 | PRF | Manager evaluation and ratings | Could | C | AT-PRF-02 |
| FR-PRF-006 | PRF | Approval | Could | C | AT-PRF-105 |
| FR-PRF-007 | PRF | Development plans | Could | C | AT-PRF-106 |
| FR-PRF-008 | PRF | Confidential access | Could | C | AT-PRF-01 |
| FR-PRF-009 | PRF | Performance history | Could | C | AT-PRF-107 |
| FR-PRF-010 | PRF | Configurable forms and scales | Could | C | AT-PRF-02 |
| FR-TRN-001 | TRN | Courses and providers | Could | C | AT-TRN-101 |
| FR-TRN-002 | TRN | Sessions and enrolment | Could | C | AT-TRN-102 |
| FR-TRN-003 | TRN | Training attendance and completion | Could | C | AT-TRN-103 |
| FR-TRN-004 | TRN | Certifications and expiry | Could | C | AT-TRN-01 |
| FR-TRN-005 | TRN | Training costs | Could | C | AT-TRN-104 |
| FR-TRN-006 | TRN | Training history | Could | C | AT-TRN-105 |
| FR-TRN-007 | TRN | Skills development plans | Could | C | AT-TRN-106 |
| FR-TRN-008 | TRN | Training reports | Could | C | AT-TRN-107 |
| FR-ESS-001 | ESS | Personal profile view | Must | C | AT-ESS-101 |
| FR-ESS-002 | ESS | Leave requests and balances | Must | C | AT-ESS-102 |
| FR-ESS-003 | ESS | Attendance view and correction requests | Must | C | AT-ESS-103 |
| FR-ESS-004 | ESS | Work schedule view | Must | C | AT-ESS-104 |
| FR-ESS-005 | ESS | Payslip access | Must | C | AT-ESS-105 |
| FR-ESS-006 | ESS | Authorised document download | Should | C | AT-ESS-106 |
| FR-ESS-007 | ESS | Permitted contact updates | Should | C | AT-ESS-107 |
| FR-ESS-008 | ESS | Change requests for controlled data | Must | C | AT-ESS-02 |
| FR-ESS-009 | ESS | General requests and status tracking | Should | C | AT-ESS-108 |
| FR-ESS-010 | ESS | Notifications | Must | C | AT-ESS-109 |
| FR-ESS-011 | ESS | No direct modification of controlled records | Must | C | AT-ESS-01 |
| FR-ESS-012 | ESS | Manager self-service | Must | P | AT-ESS-110 |
| FR-DOC-001 | DOC | Document types | Must | C | AT-DOC-101 |
| FR-DOC-002 | DOC | Upload and association | Must | C | AT-DOC-102 |
| FR-DOC-003 | DOC | Metadata | Must | C | AT-DOC-103 |
| FR-DOC-004 | DOC | Classification-based access | Must | C | AT-DOC-01 |
| FR-DOC-005 | DOC | Version history | Must | C | AT-DOC-104 |
| FR-DOC-006 | DOC | Download controls | Must | C | AT-DOC-105 |
| FR-DOC-007 | DOC | Audit trail | Must | C | AT-DOC-01 |
| FR-DOC-008 | DOC | File type and size restrictions | Must | C | AT-DOC-02 |
| FR-DOC-009 | DOC | Secure storage | Must | C | AT-DOC-106 |
| FR-DOC-010 | DOC | Expiry reminders | Should | C | AT-DOC-107 |
| FR-DOC-011 | DOC | Retention and disposal | Should | P | AT-DOC-108 |
| FR-DOC-012 | DOC | Missing document tracking | Should | C | AT-DOC-109 |
| FR-NTF-001 | NTF | Probation and contract reminders | Must | C | AT-NTF-101 |
| FR-NTF-002 | NTF | Missing attendance alerts | Must | C | AT-NTF-102 |
| FR-NTF-003 | NTF | Pending leave approvals | Must | C | AT-NTF-02 |
| FR-NTF-004 | NTF | Leave balance alerts | Should | C | AT-NTF-103 |
| FR-NTF-005 | NTF | Payroll processing reminders | Must | C | AT-NTF-104 |
| FR-NTF-006 | NTF | Payroll approval notifications | Must | C | AT-NTF-105 |
| FR-NTF-007 | NTF | Payslip availability | Must | C | AT-NTF-01 |
| FR-NTF-008 | NTF | Certification expiry reminders | Should | C | AT-NTF-106 |
| FR-NTF-009 | NTF | Onboarding and offboarding tasks | Should | C | AT-NTF-107 |
| FR-NTF-010 | NTF | In-app and email channels | Must | C | AT-NTF-108 |
| FR-NTF-011 | NTF | Configurable rules | Should | C | AT-NTF-109 |
| FR-NTF-012 | NTF | Sensitive content protection | Must | P | AT-NTF-01 |
| FR-DSH-001 | DSH | HR Director dashboard | Should | C | AT-DSH-101 |
| FR-DSH-002 | DSH | HR Officer dashboard | Should | C | AT-DSH-102 |
| FR-DSH-003 | DSH | Payroll Manager dashboard | Should | C | AT-DSH-01 |
| FR-DSH-004 | DSH | Department Manager dashboard | Should | C | AT-DSH-103 |
| FR-DSH-005 | DSH | Employee dashboard | Must | C | AT-DSH-104 |
| FR-DSH-006 | DSH | Authorisation of widgets | Must | C | AT-DSH-01 |
| FR-DSH-007 | DSH | Consistency with reports | Should | P | AT-DSH-105 |
| FR-RPT-001 | RPT | Employee reports | Must | C | AT-RPT-101 |
| FR-RPT-002 | RPT | Attendance reports | Must | C | AT-RPT-102 |
| FR-RPT-003 | RPT | Leave reports | Must | C | AT-RPT-103 |
| FR-RPT-004 | RPT | Payroll reports | Must | C | AT-RPT-01 |
| FR-RPT-005 | RPT | Other reports | Should | C | AT-RPT-104 |
| FR-RPT-006 | RPT | Report header information | Must | C | AT-RPT-02 |
| FR-RPT-007 | RPT | Exports | Must | C | AT-RPT-105 |
| FR-RPT-008 | RPT | Report permissions and scope | Must | C | AT-RPT-106 |
| FR-RPT-009 | RPT | Reconciliation checks | Must | C | AT-RPT-01 |
| FR-RPT-010 | RPT | Export logging and controls | Must | C | AT-RPT-03 |
| FR-RPT-011 | RPT | Background generation | Should | P | AT-RPT-107 |
| FR-IMP-001 | IMP | Employee import | Must | C | AT-IMP-02 |
| FR-IMP-002 | IMP | Organisational structure import | Must | C | AT-IMP-101 |
| FR-IMP-003 | IMP | Salary structure import | Should | C | AT-IMP-102 |
| FR-IMP-004 | IMP | Attendance import | Must | C | AT-IMP-103 |
| FR-IMP-005 | IMP | Leave balance import | Must | C | AT-IMP-104 |
| FR-IMP-006 | IMP | Opening loan balance import | Could | C | AT-IMP-105 |
| FR-IMP-007 | IMP | Payroll payment status import | Should | C | AT-IMP-106 |
| FR-IMP-008 | IMP | Templates and accepted formats | Must | C | AT-IMP-107 |
| FR-IMP-009 | IMP | Validation, preview and error reports | Must | C | AT-IMP-02 |
| FR-IMP-010 | IMP | Import history and permissions | Must | C | AT-IMP-108 |
| FR-IMP-011 | IMP | Rollback and correction | Should | C | AT-IMP-03 |
| FR-IMP-012 | IMP | No overwrite of controlled records | Must | C | AT-IMP-01 |
| FR-IMP-013 | IMP | Exports | Must | C | AT-IMP-109 |

# Appendix B. Non-Functional Requirements Catalogue

Consolidated list (Deliverable 3). All targets are proposed.

| ID | Category | Target | Verification | Priority |
| --- | --- | --- | --- | --- |
| NFR-PERF-001 | Performance | p95 ≤ 500 ms for first 25 results | k6 load test with trigram indexes | Must |
| NFR-PERF-002 | Performance | p95 ≤ 700 ms | Load test | Must |
| NFR-PERF-003 | Performance | p95 ≤ 300 ms per event; sustained 50 events/s | Load test simulating shift start bursts | Must |
| NFR-PERF-004 | Performance | 5,000 employees processed ≤ 5 min | Batch performance test | Must |
| NFR-PERF-005 | Performance | p95 ≤ 800 ms | Load test | Must |
| NFR-PERF-006 | Performance | 5,000 employees ≤ 10 min; 1,000 employees ≤ 3 min | Benchmark with representative components (≈ 25 components per employee) | Must |
| NFR-PERF-007 | Performance | ≤ 5 s | Benchmark | Should |
| NFR-PERF-008 | Performance | 5,000 payslips ≤ 15 min with 2 workers; single payslip download ≤ 2 s | Batch test; API timing | Must |
| NFR-PERF-009 | Performance | ≤ 10 s; larger reports as background jobs ≤ 5 min | Report performance tests | Should |
| NFR-PERF-010 | Performance | ≤ 2 min | Import test | Should |
| NFR-PERF-011 | Performance | ≥ 200 concurrent users; 50 requests/s mixed workload | Load test (payslip day profile) | Must |
| NFR-PERF-012 | Performance | Largest Contentful Paint ≤ 2.5 s on a mid-range laptop over 10 Mbps | Lighthouse and Playwright timing | Should |
| NFR-SEC-001 | Security | 0 plaintext credentials found | Code review; secret scanning in CI | Must |
| NFR-SEC-002 | Security | TLS scan grade A | TLS scanner; header checks | Must |
| NFR-SEC-003 | Security | 100 % of endpoints covered by automated authorisation tests from the permission matrix | Automated authorisation test suite | Must |
| NFR-SEC-004 | Security | Configured values verified | Functional security tests | Must |
| NFR-SEC-005 | Security | 0 high findings in DAST | OWASP ZAP; fuzz tests | Must |
| NFR-SEC-006 | Security | 0 injection findings | SAST (Bandit, Semgrep); DAST | Must |
| NFR-SEC-007 | Security | CSP without unsafe-inline for scripts; 0 XSS findings | DAST; header review | Must |
| NFR-SEC-008 | Security | Login: 10/min per IP and 5/15 min per account; exports: 20/hour per user (configurable) | Automated tests | Must |
| NFR-SEC-009 | Security | No public objects; URL expiry verified | Configuration audit; tests | Must |
| NFR-SEC-010 | Security | Values unreadable in database dumps | Inspection of backup sample | Must |
| NFR-SEC-011 | Security | Privilege review passed | Database role review | Must |
| NFR-SEC-012 | Security | No known critical vulnerabilities in releases; high fixed within 30 days | Dependabot/Trivy in CI | Must |
| NFR-SEC-013 | Security | All critical and high findings remediated or formally accepted | Third-party test report | Should |
| NFR-PRV-001 | Confidentiality and Privacy | 100 % of fields classified in the data dictionary | Data dictionary review | Must |
| NFR-PRV-002 | Confidentiality and Privacy | 0 unauthorised field exposures in tests | Automated field-level tests | Must |
| NFR-PRV-003 | Confidentiality and Privacy | 100 % of Restricted reads logged with user, record and time | Log inspection tests | Must |
| NFR-PRV-004 | Confidentiality and Privacy | Retention job runs daily; disposals logged | Functional tests | Should |
| NFR-PRV-005 | Confidentiality and Privacy | 100 % exports logged | Tests | Must |
| NFR-PRV-006 | Confidentiality and Privacy | ≤ 1 hour | Scheduled job test | Must |
| NFR-PRV-007 | Confidentiality and Privacy | Requests tracked with status and timestamps | Functional test | Should |
| NFR-PRV-008 | Confidentiality and Privacy | AES-256 encryption; access limited to named roles | Backup configuration audit | Must |
| NFR-PRV-009 | Confidentiality and Privacy | No real salary or bank data outside production | Environment audit | Must |
| NFR-PRV-010 | Confidentiality and Privacy | 0 occurrences in log sampling | Automated log scanning | Must |
| NFR-ACC-001 | Payroll Accuracy and Integrity | 0 float usages for money (static check) | Linters and code review | Must |
| NFR-ACC-002 | Payroll Accuracy and Integrity | 100 % result lines with rule version references | Database checks | Must |
| NFR-ACC-003 | Payroll Accuracy and Integrity | All proration test cases pass | Payroll test suite (Section 18) | Must |
| NFR-ACC-004 | Payroll Accuracy and Integrity | 100 % identical in nightly verification sample | Automated reproduction job | Must |
| NFR-ACC-005 | Payroll Accuracy and Integrity | 0 finalizations without required approvals | Audit query | Must |
| NFR-ACC-006 | Payroll Accuracy and Integrity | 0 duplicate regular runs under concurrent create requests | Concurrency test (50 parallel requests) | Must |
| NFR-ACC-007 | Payroll Accuracy and Integrity | Update attempts rejected; content hash unchanged | Integrity tests; trigger tests | Must |
| NFR-ACC-008 | Payroll Accuracy and Integrity | 0 direct modifications | Audit query | Must |
| NFR-ACC-009 | Payroll Accuracy and Integrity | 0 unexplained differences | Reconciliation checks in each run | Must |
| NFR-ACC-010 | Payroll Accuracy and Integrity | ≥ 150 cases covering all components and edge cases, 100 % pass before release | CI payroll test suite | Must |
| NFR-REL-001 | Reliability and Availability | ≥ 99.5 % monthly, excluding planned maintenance announced 48 h ahead | Uptime monitoring | Must |
| NFR-REL-002 | Reliability and Availability | 100 % of injected failures recover cleanly | Fault-injection test | Must |
| NFR-REL-003 | Reliability and Availability | No duplicated side effects in restart tests | Chaos test | Must |
| NFR-REL-004 | Reliability and Availability | 100 % errors in standard format | API tests | Must |
| NFR-REL-005 | Reliability and Availability | Alerts within 5 minutes of threshold breach | Alert drill | Must |
| NFR-REL-006 | Reliability and Availability | Documented and tested twice per year | DR exercise report | Should |
| NFR-REL-007 | Reliability and Availability | Runbook tested before first live payroll | Tabletop and technical test | Must |
| NFR-MNT-001 | Maintainability | Architecture tests pass (import rules) | import-linter in CI | Must |
| NFR-MNT-002 | Maintainability | Line coverage ≥ 80 % backend; payroll engine ≥ 95 % branch coverage (coverage alone does not prove correctness) | CI reports | Must |
| NFR-MNT-003 | Maintainability | 100 % endpoints documented with schemas and errors | CI check | Must |
| NFR-MNT-004 | Maintainability | All schema changes via migrations | CI migration test | Must |
| NFR-MNT-005 | Maintainability | 100 % requests logged with correlation ID | Log review | Must |
| NFR-MNT-006 | Maintainability | 0 secrets detected | Secret scanning | Must |
| NFR-MNT-007 | Maintainability | CI lint passes | CI | Must |
| NFR-MNT-008 | Maintainability | Documents reviewed each release | Review checklist | Should |
| NFR-SCL-001 | Scalability | 20,000 employees calculated ≤ 30 min with 4 workers | Scale test | Should |
| NFR-SCL-002 | Scalability | 200 branches, 2,000 departments supported | Data volume test | Should |
| NFR-SCL-003 | Scalability | ≥ 200 components per company | Configuration test | Should |
| NFR-SCL-004 | Scalability | Cross-company access tests pass | Isolation tests | Should |
| NFR-SCL-005 | Scalability | 50 million events with p95 query targets met | Volume test | Could |
| NFR-SCL-006 | Scalability | Up to 5 levels with conditions | Functional test | Should |
| NFR-LOC-001 | Localization | 100 % keys translated for release | Translation completeness check | Must |
| NFR-LOC-002 | Localization | Formatting tests pass | Unit tests | Must |
| NFR-LOC-003 | Localization | Formatting tests pass | Unit tests | Must |
| NFR-LOC-004 | Localization | Setting applied in PDFs | Visual test | Could |
| NFR-LOC-005 | Localization | Native-speaker visual review of samples passes; text extractable | Visual and text-layer test | Must |
| NFR-LOC-006 | Localization | All templates available in both languages | Review | Must |
| NFR-LOC-007 | Localization | Search finds Khmer names regardless of input normalisation | Tests | Should |
| NFR-BKP-001 | Backup and Recovery | RPO ≤ 15 minutes | Backup monitoring | Must |
| NFR-BKP-002 | Backup and Recovery | RTO ≤ 4 hours | Restore drill | Must |
| NFR-BKP-003 | Backup and Recovery | Daily 35 days; monthly 12 months; yearly 7 years (subject to D-18) | Configuration audit | Must |
| NFR-BKP-004 | Backup and Recovery | AES-256; copy in separate account/region | Audit | Must |
| NFR-BKP-005 | Backup and Recovery | Quarterly restore test with verification of payroll totals and audit hash chain | Restore test report | Must |
| NFR-BKP-006 | Backup and Recovery | Object versioning enabled; deletion protection 30 days | Configuration audit | Must |
| NFR-BKP-007 | Backup and Recovery | Runbook approved | Review | Must |
| NFR-USA-001 | Usability and Accessibility | Core ESS tasks completed on mobile in usability test | Usability test with 5 employees | Must |
| NFR-USA-002 | Usability and Accessibility | No critical axe violations | axe-core in CI | Should |
| NFR-USA-003 | Usability and Accessibility | 100 % validation errors mapped to fields | UI tests | Must |
| NFR-USA-004 | Usability and Accessibility | Measured in usability test | Usability test | Should |

# Appendix C. Illustrative Payslip Layout

The layout shows template fields only, using the worked example in Section 15.14. Amounts and statutory items are illustrative; ILL- items are fictitious. Final payslip content must be confirmed (V-09). In the bilingual template each label is printed in English and Khmer; Khmer labels are shown here as bracketed placeholders.

+--------------------------------------------------------------------+
| [LOGO]  ABC Co., Ltd. / [Khmer company name]          PAYSLIP      |
|         Phnom Penh                                    [Khmer]      |
+--------------------------------------------------------------------+
| Employee ID : E-00125            Period   : 01/06/2027-30/06/2027  |
| Name        : Sok Dara / [Khmer]  Run      : PR-2027-06-01         |
| Department  : Sales              Currency : USD                    |
| Position    : Sales Executive    Payment  : Bank ****4821          |
+-------------------------------+------------------------------------+
| EARNINGS / [Khmer]            | DEDUCTIONS / [Khmer]               |
| Basic salary 01-15 Jun 300.00 | ILL-SSC-EE (fictitious)      16.34 |
| Basic salary 16-30 Jun 360.00 | ILL-TAX-01 (fictitious)      15.04 |
| Transport allowance    100.00 | Loan instalment L-0031       50.00 |
| Meal allowance (20 d)   50.00 |                                    |
| Overtime ordinary 6 h   31.15 |                                    |
| Unpaid leave (1 d)     -24.00 |                                    |
+-------------------------------+------------------------------------+
| GROSS PAY              817.15 | TOTAL DEDUCTIONS             81.38 |
+-------------------------------+------------------------------------+
| NET PAY / [Khmer]                                         735.77   |
| Payment status: Paid on 30/06/2027                                 |
+--------------------------------------------------------------------+
| Employer contributions (information): ILL-SSC-ER 24.51             |
| Leave balance (annual): 9.0 days   Loan outstanding: 150.00        |
| Generated 30/06/2027 10:12 - Template v3 - Payslip version 1       |
+--------------------------------------------------------------------+

# Appendix D. Permission Catalogue (excerpt)

| Permission code | Description | Restricted |
| --- | --- | --- |
| employee.view | View employee records within scope (Public/Internal fields) | No |
| employee.confidential.view | View Confidential fields | Yes |
| employee.create / employee.edit | Create or edit employee records | No |
| employee.status | Change employment status | No |
| employee.salary.view | View salary assignments and history | Yes |
| employee.bank.view / employee.bank.edit | View or change bank details | Yes |
| contract.manage / contract.approve | Prepare or approve contracts | No / Yes |
| attendance.view / attendance.manual_entry / attendance.approve | Attendance access | No |
| attendance.correction.request / attendance.correction.approve | Corrections | No |
| schedule.manage / schedule.publish | Shifts and rosters | No |
| leave.request / leave.approve / leave.manage | Leave | No |
| overtime.request / overtime.approve | Overtime | No |
| salary.request / salary.approve | Salary changes | Yes (approve) |
| payroll.view | View payroll runs and results | Yes |
| payroll.config.view / payroll.config.manage / payroll.config.approve | Payroll configuration | Yes |
| statutory.view / statutory.manage / statutory.rule.activate | Statutory rules | Yes |
| payroll.run.create / payroll.run.calculate / payroll.run.submit | Run preparation | Yes |
| payroll.run.approve / payroll.run.finalize | Approval and finalization | Yes |
| payroll.adjust / payroll.period.close | Corrections and closing | Yes |
| payslip.view / payslip.reissue | Payslips of others | Yes |
| payment.prepare / payment.approve / payment.export / payment.record / payment.view | Payments | Yes |
| loan.view / loan.request / loan.approve | Advances and loans | No |
| document.view / document.upload / document.restricted.view | Documents | Restricted view: Yes |
| report.hr / report.attendance / report.leave / report.payroll | Reports | Payroll: Yes |
| data.export.personal | Bulk export of personal data | Yes |
| import.{type} | Imports by data type | Salary/payroll imports: Yes |
| audit.log.view | Audit trail | Yes |
| user.view / user.manage / role.view / role.manage / access.approve | Administration | access.approve: Yes |
| settings.manage | System settings | Yes |
