"use client";

import { useEffect, useState } from "react";
import { CreditCard } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { formatUSD } from "@/lib/i18n";

export default function LoansPage() {
  const { user } = useAdminAuth();
  const [rows, setRows] = useState<any[] | null>(null);

  useEffect(() => {
    if (user) apiFetch<any[]>("/loans").then(setRows).catch(() => setRows([]));
  }, [user]);

  return (
    <AppShell>
      {!rows ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={CreditCard} title="Employee Advances & Loans" subtitle="Authorised payroll deduction schedules with balance integrity enforcement" />
          <Section title="Active Loans & Advances" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr><Th>Loan No</Th><Th>Employee</Th><Th>Type</Th><Th align="right">Principal</Th><Th align="right">Installment</Th><Th align="right">Outstanding</Th><Th>Authorised</Th><Th>Status</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {rows.map((l) => (
                    <tr key={l.id} className="hover:bg-app/40">
                      <td className="px-4 py-2.5 font-mono font-semibold">{l.loan_no}</td>
                      <td className="px-4 py-2.5">{l.employee_name}</td>
                      <td className="px-4 py-2.5">{l.loan_type}</td>
                      <td className="px-4 py-2.5 text-right tabular-nums">{formatUSD(l.principal_amount)}</td>
                      <td className="px-4 py-2.5 text-right tabular-nums">{formatUSD(l.monthly_installment)}</td>
                      <td className="px-4 py-2.5 text-right font-bold tabular-nums">{formatUSD(l.outstanding_balance)}</td>
                      <td className="px-4 py-2.5"><Badge tone={l.deduction_authorized ? "success" : "warning"}>{l.deduction_authorized ? "Yes" : "Pending"}</Badge></td>
                      <td className="px-4 py-2.5"><Badge dot tone="info">{l.status}</Badge></td>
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
