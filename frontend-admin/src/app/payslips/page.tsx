"use client";

import { useEffect, useState } from "react";
import { Download, FileSpreadsheet } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch, downloadProtectedFile } from "@/lib/api";
import { formatUSD, getLocale } from "@/lib/i18n";

export default function PayslipsPage() {
  const { user } = useAdminAuth();
  const [rows, setRows] = useState<any[] | null>(null);

  useEffect(() => {
    if (user) apiFetch<any[]>("/payroll/payslips").then(setRows).catch(() => setRows([]));
  }, [user]);

  return (
    <AppShell>
      {!rows ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={FileSpreadsheet} title="Payslips & Distribution" subtitle="Finalized versioned employee payslips with bilingual/trilingual PDF downloads" />
          <Section title="Issued Payslips" flush>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr><Th>Payslip No</Th><Th>Period</Th><Th>Employee</Th><Th align="right">Gross</Th><Th align="right">Deductions</Th><Th align="right">Net Pay</Th><Th align="right">PDF</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {rows.map((p) => (
                    <tr key={p.id} className="hover:bg-app/40">
                      <td className="px-4 py-2.5 font-mono font-semibold">{p.payslip_no} <Badge tone="neutral">{`v${p.version_no}`}</Badge></td>
                      <td className="px-4 py-2.5 tabular-nums">{p.period_code}</td>
                      <td className="px-4 py-2.5">{p.employee_name}</td>
                      <td className="px-4 py-2.5 text-right tabular-nums">{formatUSD(p.gross_pay)}</td>
                      <td className="px-4 py-2.5 text-right tabular-nums">{formatUSD(p.total_deductions)}</td>
                      <td className="px-4 py-2.5 text-right font-bold text-success tabular-nums">{formatUSD(p.net_pay)}</td>
                      <td className="px-4 py-2.5 text-right">
                        <button
                          type="button"
                          onClick={() => downloadProtectedFile(`/payroll/payslips/${p.id}/pdf?locale=${getLocale()}`, `${p.payslip_no}.pdf`)}
                          className="h-7 px-2.5 rounded-lg border border-border hover:bg-accent inline-flex items-center gap-1 font-medium"
                        >
                          <Download className="h-3.5 w-3.5" /> PDF
                        </button>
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
