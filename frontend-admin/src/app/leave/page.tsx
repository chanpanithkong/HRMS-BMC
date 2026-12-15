"use client";

import { useEffect, useState } from "react";
import { CalendarDays, Check, X } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function LeavePage() {
  const { user, can } = useAdminAuth();
  const [data, setData] = useState<any>(null);

  const load = () => apiFetch("/leave").then(setData).catch(() => {});

  useEffect(() => {
    if (user) load();
  }, [user]);

  const decide = async (id: string, decision: "APPROVED" | "REJECTED") => {
    try {
      await apiFetch(`/leave/requests/${id}/decision`, { method: "POST", body: JSON.stringify({ decision }) });
      load();
    } catch (e: any) {
      alert(e.message);
    }
  };

  return (
    <AppShell>
      {!data ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={CalendarDays} title="Leave Management" subtitle="Ledger-backed leave balances and separation-of-duties approval queue" />
          <Section title="Leave Requests" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr><Th>Employee</Th><Th>Policy</Th><Th>Dates</Th><Th>Days</Th><Th>Reason</Th><Th>Status</Th><Th align="right">Actions</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.requests.map((r: any) => (
                    <tr key={r.id} className="hover:bg-app/40">
                      <td className="px-4 py-2.5 font-semibold">{r.employee_name}</td>
                      <td className="px-4 py-2.5">{r.policy_name}</td>
                      <td className="px-4 py-2.5 tabular-nums">{r.start_date} → {r.end_date}</td>
                      <td className="px-4 py-2.5 tabular-nums font-semibold">{r.days_count}</td>
                      <td className="px-4 py-2.5 text-muted">{r.reason}</td>
                      <td className="px-4 py-2.5"><Badge dot tone={r.status === "APPROVED" ? "success" : r.status === "REJECTED" ? "danger" : "warning"}>{r.status}</Badge></td>
                      <td className="px-4 py-2.5 text-right">
                        {r.status === "PENDING" && can("leave", "approve") && (
                          <div className="inline-flex gap-1.5">
                            <button type="button" onClick={() => decide(r.id, "APPROVED")} className="h-7 px-2 rounded-md bg-success-soft text-success font-semibold inline-flex items-center gap-1 text-[11px]">
                              <Check className="h-3 w-3" /> {tr("Approve")}
                            </button>
                            <button type="button" onClick={() => decide(r.id, "REJECTED")} className="h-7 px-2 rounded-md bg-danger-soft text-danger font-semibold inline-flex items-center gap-1 text-[11px]">
                              <X className="h-3 w-3" /> {tr("Reject")}
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Section>
        </div>
      )}
    </AppShell>
  );
}
