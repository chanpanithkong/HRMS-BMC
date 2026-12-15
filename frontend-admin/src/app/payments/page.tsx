"use client";

import { useEffect, useState } from "react";
import { Download, Landmark } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch, downloadProtectedFile } from "@/lib/api";
import { formatUSD, tr } from "@/lib/i18n";

export default function PaymentsPage() {
  const { user, can } = useAdminAuth();
  const [rows, setRows] = useState<any[] | null>(null);

  useEffect(() => {
    if (user) apiFetch<any[]>("/payroll/payment-batches").then(setRows).catch(() => setRows([]));
  }, [user]);

  return (
    <AppShell>
      {!rows ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={Landmark} title="Payroll Payment Batches" subtitle="Bank disbursement batches generated strictly from finalized payroll runs" />
          <Section title="Payment Batches" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr><Th>Batch No</Th><Th>Bank</Th><Th>Employees</Th><Th align="right">Total Net</Th><Th>Status</Th><Th align="right">Bank File</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {rows.map((b) => (
                    <tr key={b.id} className="hover:bg-app/40">
                      <td className="px-4 py-2.5 font-mono font-semibold">{b.batch_no}</td>
                      <td className="px-4 py-2.5">{b.bank_name}</td>
                      <td className="px-4 py-2.5 tabular-nums">{b.employee_count}</td>
                      <td className="px-4 py-2.5 text-right font-bold tabular-nums">{formatUSD(b.total_amount)}</td>
                      <td className="px-4 py-2.5"><Badge dot tone={b.status === "EXPORTED" ? "success" : "info"}>{b.status}</Badge></td>
                      <td className="px-4 py-2.5 text-right">
                        {can("payments", "export") && (
                          <button
                            type="button"
                            onClick={() => downloadProtectedFile(`/payroll/payment-batches/${b.id}/export-csv`, `${b.batch_no}.csv`)}
                            className="h-7 px-2.5 rounded-lg bg-primary text-primary-fg font-semibold inline-flex items-center gap-1"
                          >
                            <Download className="h-3.5 w-3.5" /> {tr("Export CSV")}
                          </button>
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
