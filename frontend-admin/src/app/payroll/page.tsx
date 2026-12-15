"use client";

import { useEffect, useState } from "react";
import { Calculator, CheckCircle2, Lock, Plus, Scale, Send, Wallet } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, Modal, PageHeader, Section, Select, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { formatUSD, tr } from "@/lib/i18n";

export default function PayrollPage() {
  const { user, can } = useAdminAuth();
  const [tab, setTab] = useState<"runs" | "statutory">("runs");
  const [runs, setRuns] = useState<any[]>([]);
  const [periods, setPeriods] = useState<any[]>([]);
  const [rules, setRules] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [periodId, setPeriodId] = useState("");
  const [runType, setRunType] = useState("REGULAR");
  const [detail, setDetail] = useState<any>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const [r, p, s] = await Promise.all([
        apiFetch<any[]>("/payroll/runs"),
        apiFetch<any[]>("/payroll/periods"),
        apiFetch<any[]>("/payroll/statutory-rules").catch(() => []),
      ]);
      setRuns(r);
      setPeriods(p);
      setRules(s);
      if (p.length && !periodId) {
        const openP = p.find((x) => x.status === "OPEN") || p[0];
        setPeriodId(openP.id);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user) load();
  }, [user]);

  const act = async (path: string, successText: string) => {
    setMsg(null);
    try {
      await apiFetch(path, { method: "POST" });
      setMsg(tr(successText));
      load();
    } catch (e: any) {
      alert(e.message);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/payroll/runs", {
        method: "POST",
        body: JSON.stringify({ payroll_period_id: periodId, run_type: runType }),
      });
      setCreateOpen(false);
      setMsg(tr("Payroll run created"));
      load();
    } catch (err: any) {
      alert(err.message);
    }
  };

  return (
    <AppShell>
      {loading ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader
            icon={Wallet}
            title="Payroll Processing & Statutory Rules"
            subtitle="Deterministic Decimal calculation engine with SoD approvals and immutable finalization"
            action={
              <>
                <div className="inline-flex h-9 rounded-lg border border-border bg-card p-0.5">
                  <button type="button" onClick={() => setTab("runs")} className={`px-3 rounded-md text-xs font-semibold ${tab === "runs" ? "bg-primary text-primary-fg" : "text-muted"}`}>
                    {tr("Payroll Runs")}
                  </button>
                  <button type="button" onClick={() => setTab("statutory")} className={`px-3 rounded-md text-xs font-semibold ${tab === "statutory" ? "bg-primary text-primary-fg" : "text-muted"}`}>
                    {tr("Statutory Rules")}
                  </button>
                </div>
                {can("payroll", "create") && (
                  <button type="button" onClick={() => setCreateOpen(true)} className="h-9 px-3.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5">
                    <Plus className="h-4 w-4" /> {tr("New Payroll Run")}
                  </button>
                )}
              </>
            }
          />

          {msg && <div className="rounded-xl border border-success/30 bg-success-soft text-success px-4 py-2.5 text-xs font-medium">{msg}</div>}

          {tab === "runs" ? (
            <Section title="Payroll Runs" description="Click any run to inspect employee calculation traces" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr>
                      <Th>Run No</Th>
                      <Th>Period</Th>
                      <Th>Type</Th>
                      <Th>Status</Th>
                      <Th>Payment</Th>
                      <Th align="right">Gross</Th>
                      <Th align="right">Net Pay</Th>
                      <Th align="right">Actions</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {runs.map((r) => (
                      <tr key={r.id} className="hover:bg-app/40">
                        <td className="px-4 py-3 font-mono font-semibold">
                          <button
                            type="button"
                            onClick={async () => setDetail(await apiFetch(`/payroll/runs/${r.id}`))}
                            className="text-primary hover:underline"
                          >
                            {r.run_no}
                          </button>
                        </td>
                        <td className="px-4 py-3 tabular-nums">{r.period_code}</td>
                        <td className="px-4 py-3">{r.run_type}</td>
                        <td className="px-4 py-3">
                          <Badge dot tone={r.status === "FINALIZED" ? "success" : r.status === "APPROVED" ? "info" : "warning"}>
                            {r.status}
                          </Badge>
                        </td>
                        <td className="px-4 py-3">
                          <Badge tone={r.payment_status === "PAID" ? "success" : "neutral"}>{r.payment_status}</Badge>
                        </td>
                        <td className="px-4 py-3 text-right tabular-nums">{formatUSD(r.total_gross)}</td>
                        <td className="px-4 py-3 text-right font-semibold tabular-nums">{formatUSD(r.total_net)}</td>
                        <td className="px-4 py-3 text-right">
                          <div className="inline-flex items-center gap-1.5">
                            {(r.status === "DRAFT" || r.status === "CALCULATED") && can("payroll", "execute") && (
                              <button type="button" onClick={() => act(`/payroll/runs/${r.id}/calculate`, "Payroll calculated")} className="h-7 px-2 rounded-md border border-border hover:bg-accent inline-flex items-center gap-1 text-[11px]">
                                <Calculator className="h-3 w-3" /> {tr("Calculate")}
                              </button>
                            )}
                            {r.status === "CALCULATED" && can("payroll", "update") && (
                              <button type="button" onClick={() => act(`/payroll/runs/${r.id}/submit`, "Run submitted for approval")} className="h-7 px-2 rounded-md border border-border hover:bg-accent inline-flex items-center gap-1 text-[11px]">
                                <Send className="h-3 w-3" /> {tr("Submit")}
                              </button>
                            )}
                            {r.status === "SUBMITTED" && can("payroll", "approve") && (
                              <button type="button" onClick={() => act(`/payroll/runs/${r.id}/approve`, "Run approved")} className="h-7 px-2 rounded-md bg-info-soft text-info inline-flex items-center gap-1 text-[11px] font-semibold">
                                <CheckCircle2 className="h-3 w-3" /> {tr("Approve")}
                              </button>
                            )}
                            {r.status === "APPROVED" && can("payroll", "manage") && (
                              <button type="button" onClick={() => act(`/payroll/runs/${r.id}/finalize`, "Run finalized and locked")} className="h-7 px-2 rounded-md bg-success-soft text-success inline-flex items-center gap-1 text-[11px] font-semibold">
                                <Lock className="h-3 w-3" /> {tr("Finalize")}
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          ) : (
            <Section title="Verified Statutory Rules" description="Versioned tax and social security rules requiring verification reference and second-person approval" flush>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr>
                      <Th>Code</Th>
                      <Th>Rule Name</Th>
                      <Th>Method</Th>
                      <Th>Version</Th>
                      <Th>Verification Ref</Th>
                      <Th>Status</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {rules.map((rl) => (
                      <tr key={rl.id} className="hover:bg-app/40">
                        <td className="px-4 py-3 font-mono font-semibold">{rl.code}</td>
                        <td className="px-4 py-3">{rl.name}</td>
                        <td className="px-4 py-3">{rl.calc_method} ({rl.rate_pct}%)</td>
                        <td className="px-4 py-3 tabular-nums">v{rl.version_no}</td>
                        <td className="px-4 py-3 font-mono text-[11px]">{rl.verification_ref || "—"}</td>
                        <td className="px-4 py-3">
                          <Badge dot tone={rl.status === "ACTIVE" ? "success" : "warning"}>{rl.status}</Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}

          <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Create Payroll Run">
            <form onSubmit={handleCreate} className="space-y-4 text-xs">
              <div className="space-y-1">
                <label className="font-medium">{tr("Payroll Period")}</label>
                <Select
                  value={periodId}
                  onChange={setPeriodId}
                  className="w-full"
                  options={periods.map((p) => ({ value: p.id, label: `${p.code} — ${p.name} (${p.status})` }))}
                />
              </div>
              <div className="space-y-1">
                <label className="font-medium">{tr("Run Type")}</label>
                <Select
                  value={runType}
                  onChange={setRunType}
                  className="w-full"
                  options={[
                    { value: "REGULAR", label: "Regular Monthly Run" },
                    { value: "SUPPLEMENTAL", label: "Supplemental Run" },
                    { value: "OFF_CYCLE", label: "Off-Cycle Final Pay" },
                  ]}
                />
              </div>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setCreateOpen(false)} className="h-9 px-3 rounded-lg border border-border">{tr("Cancel")}</button>
                <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg font-semibold">{tr("Create Run")}</button>
              </div>
            </form>
          </Modal>

          <Modal open={!!detail} onClose={() => setDetail(null)} title={detail ? `Payroll Run ${detail.run_no}` : ""}>
            {detail && (
              <div className="space-y-3 text-xs">
                <div className="grid grid-cols-3 gap-2">
                  <div className="p-2.5 rounded-xl bg-app border border-border">
                    <div className="text-[10px] text-muted">{tr("Total Gross")}</div>
                    <div className="font-bold tabular-nums">{formatUSD(detail.total_gross)}</div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-app border border-border">
                    <div className="text-[10px] text-muted">{tr("Total Deductions")}</div>
                    <div className="font-bold tabular-nums">{formatUSD(detail.total_deductions)}</div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-app border border-border">
                    <div className="text-[10px] text-muted">{tr("Total Net")}</div>
                    <div className="font-bold text-success tabular-nums">{formatUSD(detail.total_net)}</div>
                  </div>
                </div>
                <div className="divide-y divide-border border border-border rounded-xl max-h-80 overflow-y-auto">
                  {detail.employees.map((e: any) => (
                    <div key={e.id} className="p-3 flex items-center justify-between">
                      <div>
                        <div className="font-semibold">{e.employee_code} — {e.employee_name}</div>
                        <div className="text-[11px] text-muted">{e.department}</div>
                      </div>
                      <div className="text-right tabular-nums">
                        <div className="font-bold text-success">{formatUSD(e.net_pay)}</div>
                        <div className="text-[10px] text-muted">Gross {formatUSD(e.gross_pay)}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </Modal>
        </div>
      )}
    </AppShell>
  );
}
