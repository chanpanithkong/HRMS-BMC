"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Calendar, Clock, Download, Landmark, Plus } from "lucide-react";
import { PortalShell } from "@/components/portal-shell";
import { PageSkeleton } from "@/components/skeletons";
import { useWebAuth } from "@/components/auth-provider";
import { apiFetch, downloadProtectedFile } from "@/lib/api";
import { formatUSD, getLocale, tr } from "@/lib/i18n";

export default function EssDashboardPage() {
  const { user, loading: authLoading } = useWebAuth();
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<string | null>(null);
  const [leaveModal, setLeaveModal] = useState(false);
  const [bankModal, setBankModal] = useState(false);
  const [leaveForm, setLeaveForm] = useState({ policy_id: "", start_date: "", end_date: "", reason: "" });
  const [bankForm, setBankForm] = useState({ new_bank_name: "ABA Bank Cambodia", new_account_name: "", new_account_number: "" });
  const [, setTick] = useState(0);

  const load = async () => {
    try {
      const res = await apiFetch("/ess/dashboard");
      setData(res);
      if (res.leave_balances?.length && !leaveForm.policy_id) {
        setLeaveForm((f) => ({ ...f, policy_id: res.leave_balances[0].policy_id }));
      }
    } catch {
      router.push("/login");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const onLoc = () => setTick((t) => t + 1);
    window.addEventListener("hpms-locale-change", onLoc);
    if (!authLoading) {
      if (!user) router.push("/login");
      else load();
    }
    return () => window.removeEventListener("hpms-locale-change", onLoc);
  }, [authLoading, user]);

  const handleClock = async (event_type: "CHECK_IN" | "CHECK_OUT") => {
    try {
      await apiFetch("/ess/attendance/clock", { method: "POST", body: JSON.stringify({ event_type }) });
      setMsg(event_type === "CHECK_IN" ? tr("Checked in successfully") : tr("Checked out successfully"));
      load();
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const handleLeaveSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/ess/leave-requests", { method: "POST", body: JSON.stringify(leaveForm) });
      setLeaveModal(false);
      setMsg(tr("Leave request submitted for manager approval"));
      load();
    } catch (err: any) {
      alert(err.message);
    }
  };

  const handleBankSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/ess/bank-change-requests", { method: "POST", body: JSON.stringify(bankForm) });
      setBankModal(false);
      setMsg(tr("Bank change request submitted for second-person verification"));
    } catch (err: any) {
      alert(err.message);
    }
  };

  if (authLoading || loading || !data) {
    return (
      <PortalShell>
        <PageSkeleton />
      </PortalShell>
    );
  }

  return (
    <PortalShell>
      <div className="max-w-6xl mx-auto px-4 py-8 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold khmer-safe">
              {tr("Welcome")}, {data.employee.full_name}
            </h1>
            <p className="text-xs text-muted">
              {data.employee.employee_code} · {data.employee.position} · {data.employee.department} · {data.employee.branch}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button onClick={() => handleClock("CHECK_IN")} className="h-9 px-3 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe">
              <Clock className="h-3.5 w-3.5" /> {tr("Clock In")}
            </button>
            <button onClick={() => handleClock("CHECK_OUT")} className="h-9 px-3 rounded-lg border border-border bg-card text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-accent khmer-safe">
              <Clock className="h-3.5 w-3.5" /> {tr("Clock Out")}
            </button>
            <button onClick={() => setLeaveModal(true)} className="h-9 px-3 rounded-lg border border-border bg-card text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-accent khmer-safe">
              <Plus className="h-3.5 w-3.5" /> {tr("Request Leave")}
            </button>
            <button onClick={() => setBankModal(true)} className="h-9 px-3 rounded-lg border border-border bg-card text-xs font-semibold inline-flex items-center gap-1.5 hover:bg-accent khmer-safe">
              <Landmark className="h-3.5 w-3.5" /> {tr("Update Bank")}
            </button>
          </div>
        </div>

        {msg && (
          <div className="rounded-xl border border-info/30 bg-info-soft text-info px-4 py-2.5 text-xs font-medium">{msg}</div>
        )}

        <div className="grid sm:grid-cols-3 gap-4">
          {data.leave_balances.map((b: any) => (
            <div key={b.policy_id} className="rounded-2xl border border-border bg-card p-4 space-y-1">
              <div className="flex items-center justify-between">
                <span className="text-xs text-muted khmer-safe">{b.name}</span>
                <Calendar className="h-4 w-4 text-primary" />
              </div>
              <div className="text-2xl font-bold tabular-nums">{b.balance_days} {tr("days")}</div>
              <div className="text-[11px] text-muted">{b.is_paid ? tr("Paid Leave") : tr("Unpaid Leave")}</div>
            </div>
          ))}
        </div>

        <div className="grid lg:grid-cols-2 gap-6">
          <div className="rounded-2xl border border-border bg-card overflow-hidden">
            <div className="px-5 py-4 border-b border-border flex items-center justify-between">
              <h2 className="font-bold text-sm khmer-safe">{tr("My Official Payslips")}</h2>
              <span className="text-[11px] text-muted">{data.employee.bank_name} ({data.employee.bank_account_masked})</span>
            </div>
            <div className="divide-y divide-border">
              {data.recent_payslips.map((ps: any) => (
                <div key={ps.id} className="px-5 py-3 flex items-center justify-between gap-2 text-xs">
                  <div>
                    <div className="font-semibold tabular-nums">{ps.period_code} · {ps.payslip_no}</div>
                    <div className="text-muted tabular-nums">
                      {tr("Gross")}: {formatUSD(ps.gross_pay)} · {tr("Net")}: <strong className="text-success">{formatUSD(ps.net_pay)}</strong>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => downloadProtectedFile(`/ess/payslips/${ps.id}/pdf?locale=${getLocale()}`, `${ps.payslip_no}.pdf`)}
                    className="h-8 px-3 rounded-lg border border-border hover:bg-accent inline-flex items-center gap-1.5 font-medium shrink-0 khmer-safe"
                  >
                    <Download className="h-3.5 w-3.5" /> PDF
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-2xl border border-border bg-card overflow-hidden">
            <div className="px-5 py-4 border-b border-border">
              <h2 className="font-bold text-sm khmer-safe">{tr("My Leave Requests")}</h2>
            </div>
            <div className="divide-y divide-border">
              {data.leave_requests.length === 0 ? (
                <p className="p-5 text-xs text-muted khmer-safe">{tr("No leave requests submitted yet.")}</p>
              ) : (
                data.leave_requests.map((lr: any) => (
                  <div key={lr.id} className="px-5 py-3 flex items-center justify-between text-xs">
                    <div>
                      <div className="font-semibold tabular-nums">{lr.start_date} → {lr.end_date} ({lr.days_count}d)</div>
                      <div className="text-muted">{lr.reason}</div>
                    </div>
                    <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold ${
                      lr.status === "APPROVED" ? "bg-success-soft text-success" : lr.status === "REJECTED" ? "bg-danger-soft text-danger" : "bg-warning-soft text-warning"
                    }`}>
                      {lr.status}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>

      {leaveModal && (
        <div className="fixed inset-0 z-50 bg-black/50 grid place-items-center p-4">
          <form onSubmit={handleLeaveSubmit} className="w-full max-w-md rounded-2xl border border-border bg-card p-6 space-y-4">
            <h3 className="font-bold text-base khmer-safe">{tr("Request Leave")}</h3>
            <div className="space-y-3">
              <select
                value={leaveForm.policy_id}
                onChange={(e) => setLeaveForm({ ...leaveForm, policy_id: e.target.value })}
                className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs"
              >
                {data.leave_balances.map((b: any) => (
                  <option key={b.policy_id} value={b.policy_id}>{b.name} ({b.balance_days}d)</option>
                ))}
              </select>
              <div className="grid grid-cols-2 gap-2">
                <input required type="date" value={leaveForm.start_date} onChange={(e) => setLeaveForm({ ...leaveForm, start_date: e.target.value })} className="h-10 px-3 rounded-lg border border-border bg-app text-xs" />
                <input required type="date" value={leaveForm.end_date} onChange={(e) => setLeaveForm({ ...leaveForm, end_date: e.target.value })} className="h-10 px-3 rounded-lg border border-border bg-app text-xs" />
              </div>
              <textarea required rows={3} placeholder={tr("Reason for leave")} value={leaveForm.reason} onChange={(e) => setLeaveForm({ ...leaveForm, reason: e.target.value })} className="w-full p-3 rounded-lg border border-border bg-app text-xs" />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setLeaveModal(false)} className="h-9 px-3 rounded-lg border border-border text-xs khmer-safe">{tr("Cancel")}</button>
              <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">{tr("Submit Request")}</button>
            </div>
          </form>
        </div>
      )}

      {bankModal && (
        <div className="fixed inset-0 z-50 bg-black/50 grid place-items-center p-4">
          <form onSubmit={handleBankSubmit} className="w-full max-w-md rounded-2xl border border-border bg-card p-6 space-y-4">
            <h3 className="font-bold text-base khmer-safe">{tr("Request Bank Details Change")}</h3>
            <p className="text-xs text-muted khmer-safe">{tr("Bank updates require HR/Payroll verification before next payroll disbursement.")}</p>
            <div className="space-y-3">
              <input required placeholder={tr("Bank Name")} value={bankForm.new_bank_name} onChange={(e) => setBankForm({ ...bankForm, new_bank_name: e.target.value })} className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs" />
              <input required placeholder={tr("Account Holder Name")} value={bankForm.new_account_name} onChange={(e) => setBankForm({ ...bankForm, new_account_name: e.target.value })} className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs" />
              <input required placeholder={tr("Account Number")} value={bankForm.new_account_number} onChange={(e) => setBankForm({ ...bankForm, new_account_number: e.target.value })} className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs" />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setBankModal(false)} className="h-9 px-3 rounded-lg border border-border text-xs khmer-safe">{tr("Cancel")}</button>
              <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">{tr("Submit for Approval")}</button>
            </div>
          </form>
        </div>
      )}
    </PortalShell>
  );
}
