"use client";

import { useEffect, useState } from "react";
import { FileText } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { formatUSD } from "@/lib/i18n";

export default function ContractsPage() {
  const { user } = useAdminAuth();
  const [rows, setRows] = useState<any[] | null>(null);

  useEffect(() => {
    if (user) apiFetch<any[]>("/contracts").then(setRows).catch(() => setRows([]));
  }, [user]);

  return (
    <AppShell>
      {!rows ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={FileText} title="Employment Contracts" subtitle="Versioned UDC & FDC contracts with expiry tracking" />
          <Section title="Active Contracts" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr><Th>Contract No</Th><Th>Employee</Th><Th>Type</Th><Th>Start</Th><Th>End</Th><Th align="right">Base Salary</Th><Th>Status</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {rows.map((c) => (
                    <tr key={c.id} className="hover:bg-app/40">
                      <td className="px-4 py-2.5 font-mono font-semibold">{c.contract_no} (v{c.version_no})</td>
                      <td className="px-4 py-2.5">{c.employee_name}</td>
                      <td className="px-4 py-2.5"><Badge tone="info">{c.contract_type}</Badge></td>
                      <td className="px-4 py-2.5 tabular-nums">{c.start_date}</td>
                      <td className="px-4 py-2.5 tabular-nums">{c.end_date || "Indefinite"}</td>
                      <td className="px-4 py-2.5 text-right tabular-nums font-semibold">{c.base_salary !== null ? formatUSD(c.base_salary) : "Restricted"}</td>
                      <td className="px-4 py-2.5"><Badge dot tone="success">{c.status}</Badge></td>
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
