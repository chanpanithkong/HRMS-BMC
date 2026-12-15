"use client";

import { useEffect, useState } from "react";
import { Clock } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";

export default function AttendancePage() {
  const { user } = useAdminAuth();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (user) apiFetch("/attendance").then(setData).catch(() => {});
  }, [user]);

  return (
    <AppShell>
      {!data ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={Clock} title="Attendance Register" subtitle="Versioned daily attendance records preserving original check-in/check-out events" />
          <Section title="Daily Attendance Records" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr><Th>Date</Th><Th>Employee</Th><Th>Version</Th><Th>Worked (min)</Th><Th>Late (min)</Th><Th>Status</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.records.map((r: any) => (
                    <tr key={r.id} className="hover:bg-app/40">
                      <td className="px-4 py-2.5 font-mono tabular-nums">{r.work_date}</td>
                      <td className="px-4 py-2.5 font-medium">{r.employee_name}</td>
                      <td className="px-4 py-2.5 tabular-nums">v{r.version_no}</td>
                      <td className="px-4 py-2.5 tabular-nums">{r.worked_minutes}</td>
                      <td className="px-4 py-2.5 tabular-nums">{r.late_minutes}</td>
                      <td className="px-4 py-2.5"><Badge dot tone={r.status === "PRESENT" ? "success" : "warning"}>{r.status}</Badge></td>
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
