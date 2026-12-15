"use client";

import { useEffect, useState } from "react";
import { Building2, CheckCircle2, Database, FileCheck2, History, Settings, Shield, Users } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { RbacMatrixPanel } from "@/components/settings/rbac-matrix-panel";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, StatCard, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function SettingsPage() {
  const { user, can } = useAdminAuth();
  const [tab, setTab] = useState<"company" | "users" | "rbac" | "system" | "audit">("company");
  const [companyData, setCompanyData] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [matrix, setMatrix] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [audits, setAudits] = useState<any[]>([]);
  const [chainStatus, setChainStatus] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [c, u, m, h, a] = await Promise.all([
        apiFetch("/settings/company").catch(() => null),
        apiFetch<any[]>("/settings/users").catch(() => []),
        apiFetch("/settings/rbac/matrix").catch(() => null),
        apiFetch("/system/health").catch(() => null),
        apiFetch<any[]>("/settings/audit-logs").catch(() => []),
      ]);
      setCompanyData(c);
      setUsers(u);
      setMatrix(m);
      setHealth(h);
      setAudits(a);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user) loadAll();
  }, [user]);

  const saveCompany = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!companyData?.company) return;
    await apiFetch("/settings/company", {
      method: "PUT",
      body: JSON.stringify({
        name: companyData.company.name,
        phone: companyData.company.phone,
        email: companyData.company.email,
        address: companyData.company.address,
        reduced_sod_mode: companyData.company.reduced_sod_mode,
        require_mfa_for_payroll: companyData.company.require_mfa_for_payroll,
      }),
    });
    setSavedMsg(tr("Company profile updated"));
  };

  const tabs = [
    { id: "company", label: "Company & Currency", icon: Building2 },
    { id: "users", label: "Users & Accounts", icon: Users, count: users.length },
    { id: "rbac", label: "RBAC Matrix", icon: Shield, count: matrix?.roles?.length },
    { id: "system", label: "System & Backup", icon: Database },
    { id: "audit", label: "Audit Trail", icon: History, count: audits.length },
  ] as const;

  return (
    <AppShell>
      {loading ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader
            icon={Settings}
            title="System Settings & Access Governance"
            subtitle="Company profile, 13-role RBAC matrix, automated backups, and hash-chained audit trail"
          />

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard label="Configured Roles" value={matrix?.roles?.length ?? 0} icon={Shield} accent="primary" />
            <StatCard label="Active User Accounts" value={users.filter((u) => u.is_active).length} icon={Users} accent="success" />
            <StatCard label="Audit Log Entries" value={health?.counts?.audit_logs ?? audits.length} icon={History} accent="info" />
            <StatCard
              label="Backup Sidecar"
              value={health?.integrations?.PG_BACKUP?.status || "ACTIVE"}
              subvalue={health?.integrations?.PG_BACKUP?.latest_backup || "Daily pg_dump"}
              icon={Database}
              accent="success"
            />
          </div>

          <div className="flex flex-wrap gap-1.5 border-b border-border pb-3">
            {tabs.map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id)}
                className={`h-9 px-3 rounded-lg text-xs font-semibold inline-flex items-center gap-2 transition-colors ${
                  tab === t.id ? "bg-primary text-primary-fg" : "border border-border bg-card text-muted hover:text-current"
                }`}
              >
                <t.icon className="h-3.5 w-3.5" />
                <span className="khmer-safe">{tr(t.label)}</span>
                {"count" in t && t.count !== undefined && (
                  <span className="px-1.5 py-0.5 rounded-full bg-black/10 text-[10px] tabular-nums">{t.count}</span>
                )}
              </button>
            ))}
          </div>

          {savedMsg && <div className="rounded-xl border border-success/30 bg-success-soft text-success px-4 py-2.5 text-xs">{savedMsg}</div>}

          {tab === "company" && companyData?.company && (
            <Section title="Operator Profile & Governance Controls" description="Synchronized live with Public Careers footer and payslip headers">
              <form onSubmit={saveCompany} className="grid md:grid-cols-2 gap-4 text-xs">
                <label className="space-y-1">
                  <span className="font-medium">{tr("Company Name")}</span>
                  <input
                    value={companyData.company.name}
                    onChange={(e) => setCompanyData({ ...companyData, company: { ...companyData.company, name: e.target.value } })}
                    className="w-full h-9 px-3 rounded-lg border border-border bg-app"
                  />
                </label>
                <label className="space-y-1">
                  <span className="font-medium">{tr("Contact Email")}</span>
                  <input
                    value={companyData.company.email || ""}
                    onChange={(e) => setCompanyData({ ...companyData, company: { ...companyData.company, email: e.target.value } })}
                    className="w-full h-9 px-3 rounded-lg border border-border bg-app"
                  />
                </label>
                <label className="space-y-1">
                  <span className="font-medium">{tr("Phone Number")}</span>
                  <input
                    value={companyData.company.phone || ""}
                    onChange={(e) => setCompanyData({ ...companyData, company: { ...companyData.company, phone: e.target.value } })}
                    className="w-full h-9 px-3 rounded-lg border border-border bg-app"
                  />
                </label>
                <label className="space-y-1">
                  <span className="font-medium">{tr("Headquarters Address")}</span>
                  <input
                    value={companyData.company.address || ""}
                    onChange={(e) => setCompanyData({ ...companyData, company: { ...companyData.company, address: e.target.value } })}
                    className="w-full h-9 px-3 rounded-lg border border-border bg-app"
                  />
                </label>
                <div className="md:col-span-2 flex flex-wrap items-center justify-between gap-4 pt-3 border-t border-border">
                  <div className="flex flex-wrap gap-6">
                    <button
                      type="button"
                      onClick={() =>
                        setCompanyData({
                          ...companyData,
                          company: { ...companyData.company, reduced_sod_mode: !companyData.company.reduced_sod_mode },
                        })
                      }
                      className="inline-flex items-center gap-2"
                    >
                      <span className={`h-5 w-9 rounded-full p-0.5 transition-colors ${companyData.company.reduced_sod_mode ? "bg-primary" : "bg-border"}`}>
                        <span className={`block h-4 w-4 rounded-full bg-white transition-transform ${companyData.company.reduced_sod_mode ? "translate-x-4" : ""}`} />
                      </span>
                      <span>{tr("Reduced-SoD Mode (SME)")}</span>
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        setCompanyData({
                          ...companyData,
                          company: { ...companyData.company, require_mfa_for_payroll: !companyData.company.require_mfa_for_payroll },
                        })
                      }
                      className="inline-flex items-center gap-2"
                    >
                      <span className={`h-5 w-9 rounded-full p-0.5 transition-colors ${companyData.company.require_mfa_for_payroll ? "bg-primary" : "bg-border"}`}>
                        <span className={`block h-4 w-4 rounded-full bg-white transition-transform ${companyData.company.require_mfa_for_payroll ? "translate-x-4" : ""}`} />
                      </span>
                      <span>{tr("Require 2FA for Payroll Finalization")}</span>
                    </button>
                  </div>
                  <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg font-semibold">
                    {tr("Save Profile")}
                  </button>
                </div>
              </form>
            </Section>
          )}

          {tab === "users" && (
            <Section title="Users & Accounts" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr>
                      <Th>Full Name</Th>
                      <Th>Email</Th>
                      <Th>Role</Th>
                      <Th>Branch</Th>
                      <Th>2FA</Th>
                      <Th>Status</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {users.map((u) => (
                      <tr key={u.id} className="hover:bg-app/40">
                        <td className="px-4 py-3 font-semibold">{u.full_name}</td>
                        <td className="px-4 py-3 font-mono text-[11px]">{u.email}</td>
                        <td className="px-4 py-3"><Badge tone="info">{u.role_code}</Badge></td>
                        <td className="px-4 py-3">{u.branch_name}</td>
                        <td className="px-4 py-3"><Badge tone={u.totp_enabled ? "success" : "neutral"}>{u.totp_enabled ? "Enabled" : "Off"}</Badge></td>
                        <td className="px-4 py-3"><Badge dot tone={u.is_active ? "success" : "danger"}>{u.is_active ? "Active" : "Inactive"}</Badge></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          {tab === "rbac" && matrix && (
            <Section title="Role-Based Access Control Matrix" description="Compare all 13 roles, edit module permissions inline, or inspect coverage">
              <RbacMatrixPanel matrix={matrix} canManage={can("users", "manage")} onSaved={loadAll} />
            </Section>
          )}

          {tab === "system" && health && (
            <Section title="Infrastructure & Backup Health" description="Live status of PostgreSQL, Redis worker, MinIO object storage, and pg_backup">
              <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
                {Object.entries(health.integrations || {}).map(([name, info]: [string, any]) => (
                  <div key={name} className="rounded-xl border border-border bg-app/40 p-4 space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="font-mono font-bold">{name}</span>
                      <Badge dot tone={info.status === "UP" || info.status === "ACTIVE" ? "success" : "warning"}>{info.status}</Badge>
                    </div>
                    <div className="text-[11px] text-muted truncate">{info.latest_backup || info.endpoint || "Operational"}</div>
                  </div>
                ))}
              </div>
            </Section>
          )}

          {tab === "audit" && (
            <Section
              title="Immutable Hash-Chained Audit Trail"
              description="Append-only security and payroll audit log"
              flush
              actions={
                <div className="flex items-center gap-2">
                  {chainStatus && (
                    <Badge dot tone={chainStatus.valid ? "success" : "danger"}>
                      {chainStatus.valid ? `Chain Verified (${chainStatus.total_entries})` : "Chain Broken"}
                    </Badge>
                  )}
                  <button
                    type="button"
                    onClick={async () => setChainStatus(await apiFetch("/settings/audit-logs/verify"))}
                    className="h-8 px-3 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5"
                  >
                    <FileCheck2 className="h-3.5 w-3.5" /> {tr("Verify Hash Chain")}
                  </button>
                </div>
              }
            >
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr>
                      <Th>Timestamp</Th>
                      <Th>Actor</Th>
                      <Th>Action</Th>
                      <Th>Resource</Th>
                      <Th>Hash</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {audits.map((a) => (
                      <tr key={a.id} className="hover:bg-app/40">
                        <td className="px-4 py-2.5 tabular-nums text-[11px]">{a.created_at.slice(0, 19).replace("T", " ")}</td>
                        <td className="px-4 py-2.5">{a.actor_email} <span className="text-muted">({a.actor_role})</span></td>
                        <td className="px-4 py-2.5 font-mono text-[11px]">{a.action}</td>
                        <td className="px-4 py-2.5">{a.resource_type}</td>
                        <td className="px-4 py-2.5 font-mono text-[11px] text-muted">{a.entry_hash}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}
        </div>
      )}
    </AppShell>
  );
}
