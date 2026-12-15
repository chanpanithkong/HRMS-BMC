"use client";

import { useEffect, useState } from "react";
import { Check, Timer, X } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function OvertimePage() {
  const { user, can } = useAdminAuth();
  const [data, setData] = useState<any>(null);

  const load = () => apiFetch("/overtime").then(setData).catch(() => {});

  useEffect(() => {
    if (user) load();
  }, [user]);

  const decide = async (id: string, decision: "APPROVED" | "REJECTED") => {
    try {
      await apiFetch(`/overtime/${id}/decision`, { method: "POST", body: JSON.stringify({ decision }) });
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
          <PageHeader icon={Timer} title="Overtime Management" subtitle="Configured verified multipliers with distinct recorded, approved, and payroll-eligible hours" />
          <Section title="Overtime Records" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr><Th>Date</Th><Th>Employee</Th><Th>Category</Th><Th>Recorded (min)</Th><Th>Rounded (h)</Th><Th>Eligible (h)</Th><Th>Status</Th><Th align="right">Actions</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.records.map((o: any) => (
                    <tr key={o.id} className="hover:bg-app/40">
                      <td className="px-4 py-2.5 tabular-nums">{o.work_date}</td>
                      <td className="px-4 py-2.5 font-semibold">{o.employee_name}</td>
                      <td className="px-4 py-2.5">{o.category}</td>
                      <td className="px-4 py-2.5 tabular-nums">{o.recorded_minutes}</td>
                      <td className="px-4 py-2.5 tabular-nums">{o.rounded_hours}</td>
                      <td className="px-4 py-2.5 tabular-nums font-semibold">{o.eligible_hours}</td>
                      <td className="px-4 py-2.5"><Badge dot tone={o.status === "APPROVED" ? "success" : "warning"}>{o.status}</Badge></td>
                      <td className="px-4 py-2.5 text-right">
                        {o.status === "PENDING" && can("overtime", "approve") && (
                          <div className="inline-flex gap-1.5">
                            <button type="button" onClick={() => decide(o.id, "APPROVED")} className="h-7 px-2 rounded-md bg-success-soft text-success font-semibold inline-flex items-center gap-1 text-[11px]"><Check className="h-3 w-3" /> {tr("Approve")}</button>
                            <button type="button" onClick={() => decide(o.id, "REJECTED")} className="h-7 px-2 rounded-md bg-danger-soft text-danger font-semibold inline-flex items-center gap-1 text-[11px]"><X className="h-3 w-3" /> {tr("Reject")}</button>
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
