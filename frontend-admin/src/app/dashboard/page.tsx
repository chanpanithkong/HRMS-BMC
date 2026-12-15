"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AlertCircle, Briefcase, DollarSign, LayoutDashboard, Plus, Users, Wallet } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Donut, TrendChart } from "@/components/charts";
import { DashboardSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, StatCard, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { formatKHR, formatUSD, tr } from "@/lib/i18n";

const PERIODS = ["TODAY", "7D", "MTD", "YTD"] as const;

export default function DashboardPage() {
  const { user, activeBranchId } = useAdminAuth();
  const [period, setPeriod] = useState<(typeof PERIODS)[number]>("YTD");
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    const qs = new URLSearchParams({ period });
    if (activeBranchId && activeBranchId !== "ALL") qs.set("branch_id", activeBranchId);
    apiFetch(`/dashboard/summary?${qs.toString()}`)
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [user, period, activeBranchId]);

  return (
    <AppShell>
      {loading || !data ? (
        <DashboardSkeleton />
      ) : (
        <div className="space-y-6">
          <PageHeader
            icon={LayoutDashboard}
            title="Executive HR & Payroll Dashboard"
            subtitle={`Welcome back, ${user?.full_name} — live workforce and payroll telemetry`}
            action={
              <>
                <div className="inline-flex h-9 rounded-lg border border-border bg-card p-0.5">
                  {PERIODS.map((p) => (
                    <button
                      key={p}
                      type="button"
                      onClick={() => setPeriod(p)}
                      className={`px-2.5 rounded-md text-xs font-semibold transition-colors ${
                        period === p ? "bg-primary text-primary-fg" : "text-muted hover:text-current"
                      }`}
                    >
                      {p}
                    </button>
                  ))}
                </div>
                <Link
                  href="/payroll"
                  className="h-9 px-3.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 whitespace-nowrap khmer-safe"
                >
                  <Plus className="h-4 w-4" /> {tr("Run Payroll")}
                </Link>
              </>
            }
          />

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              label="Active Headcount"
              value={data.kpis.active_headcount}
              subvalue={`${data.kpis.probation_count} in probation`}
              icon={Users}
              accent="primary"
            />
            <StatCard
              label="Latest Gross Payroll"
              value={data.can_view_payroll ? formatUSD(data.kpis.latest_gross_usd) : "Restricted"}
              subvalue={data.can_view_payroll ? formatKHR(data.kpis.latest_gross_usd, user?.exchange_rate_khr) : "Requires salary.view"}
              icon={DollarSign}
              accent="success"
            />
            <StatCard
              label="Latest Net Disbursement"
              value={data.can_view_payroll ? formatUSD(data.kpis.latest_net_usd) : "Restricted"}
              subvalue={data.can_view_payroll ? `Employer cost: ${formatUSD(data.kpis.latest_employer_cost_usd)}` : "Scoped by RBAC"}
              icon={Wallet}
              accent="info"
            />
            <StatCard
              label="Pending Approvals"
              value={data.kpis.pending_approvals}
              subvalue={`${data.kpis.open_vacancies} open vacancies · ${data.kpis.active_loans} active loans`}
              icon={AlertCircle}
              accent={data.kpis.pending_approvals > 0 ? "warning" : "success"}
            />
          </div>

          <div className="grid lg:grid-cols-3 gap-5">
            <div className="lg:col-span-2">
              <Section title="12-Month Payroll Trend" description="Gross payroll vs net disbursement (USD)">
                <TrendChart data={data.trend} primaryKey="gross" secondaryKey="net" primaryLabel="Gross Payroll" secondaryLabel="Net Pay" />
              </Section>
            </div>
            <Section title="Department Allocation" description={data.can_view_payroll ? "Latest gross payroll cost share" : "Active headcount share"}>
              <Donut data={data.department_mix} isCurrency={data.can_view_payroll} />
            </Section>
          </div>

          <div className="grid lg:grid-cols-3 gap-5">
            <Section title="Operational Queues" description="Items requiring action">
              <div className="space-y-3">
                {data.queues.map((q: any) => (
                  <Link
                    key={q.label}
                    href={q.link}
                    className="flex items-center justify-between p-3 rounded-xl border border-border bg-app/40 hover:border-primary/40 transition-colors text-xs"
                  >
                    <span className="font-medium khmer-safe">{tr(q.label)}</span>
                    <Badge tone={q.count > 0 ? "warning" : "success"}>{String(q.count)}</Badge>
                  </Link>
                ))}
              </div>
            </Section>

            <div className="lg:col-span-2">
              <Section title="Recent Payroll Runs" description="Finalization and payment reconciliation status" flush>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr>
                        <Th>Run No</Th>
                        <Th>Period</Th>
                        <Th>Status</Th>
                        <Th>Payment</Th>
                        <Th align="right">Net Pay</Th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border">
                      {data.recent_runs.map((r: any) => (
                        <tr key={r.id} className="hover:bg-app/40">
                          <td className="px-4 py-3 font-mono font-semibold">{r.run_no}</td>
                          <td className="px-4 py-3 tabular-nums">{r.period_code}</td>
                          <td className="px-4 py-3">
                            <Badge dot tone={r.status === "FINALIZED" ? "success" : "warning"}>{r.status}</Badge>
                          </td>
                          <td className="px-4 py-3">
                            <Badge tone={r.payment_status === "PAID" ? "success" : "info"}>{r.payment_status}</Badge>
                          </td>
                          <td className="px-4 py-3 text-right font-semibold tabular-nums">
                            {data.can_view_payroll ? formatUSD(r.total_net) : "—"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Section>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
