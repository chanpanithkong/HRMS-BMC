"use client";

import { useEffect, useState } from "react";
import { BarChart3, BookOpen, Download, FileSpreadsheet, Search } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch, downloadProtectedFile } from "@/lib/api";
import { formatUSD, getLocale, tr } from "@/lib/i18n";

export default function ReportsPage() {
  const { user } = useAdminAuth();
  const [mode, setMode] = useState<"explorer" | "journal">("explorer");
  const [catalog, setCatalog] = useState<any[]>([]);
  const [domain, setDomain] = useState("ALL");
  const [query, setQuery] = useState("");
  const [selectedId, setSelectedId] = useState("RPT-27");
  const [preview, setPreview] = useState<any>(null);
  const [journal, setJournal] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    Promise.all([
      apiFetch<any>("/reports/catalog"),
      apiFetch<any>("/payroll/journal").catch(() => null),
    ])
      .then(([cat, j]) => {
        setCatalog(cat.reports || []);
        setJournal(j);
        if (cat.reports?.length) {
          const def = cat.reports.find((r: any) => r.id === "RPT-27") || cat.reports[0];
          setSelectedId(def.id);
        }
      })
      .finally(() => setLoading(false));
  }, [user]);

  useEffect(() => {
    if (!user || !selectedId || mode !== "explorer") return;
    apiFetch(`/reports/${selectedId}/preview`).then(setPreview).catch(() => {});
  }, [user, selectedId, mode]);

  const domains = ["ALL", ...Array.from(new Set(catalog.map((r) => r.domain)))];
  const filtered = catalog.filter(
    (r) =>
      (domain === "ALL" || r.domain === domain) &&
      (`${r.id} ${r.name} ${r.description}`).toLowerCase().includes(query.toLowerCase())
  );

  return (
    <AppShell>
      {loading ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader
            icon={BarChart3}
            title="Reports & Double-Entry Payroll Journal"
            subtitle="48 standardized HR, attendance, payroll & statutory reports with PDF, Excel & CSV exports"
            action={
              <div className="inline-flex h-9 rounded-lg border border-border bg-card p-0.5">
                <button
                  type="button"
                  onClick={() => setMode("explorer")}
                  className={`px-3 rounded-md text-xs font-semibold inline-flex items-center gap-1.5 ${
                    mode === "explorer" ? "bg-primary text-primary-fg" : "text-muted"
                  }`}
                >
                  <FileSpreadsheet className="h-3.5 w-3.5" /> {tr("Report Explorer")}
                </button>
                <button
                  type="button"
                  onClick={() => setMode("journal")}
                  className={`px-3 rounded-md text-xs font-semibold inline-flex items-center gap-1.5 ${
                    mode === "journal" ? "bg-primary text-primary-fg" : "text-muted"
                  }`}
                >
                  <BookOpen className="h-3.5 w-3.5" /> {tr("Double-Entry Journal")}
                </button>
              </div>
            }
          />

          {mode === "explorer" ? (
            <div className="grid lg:grid-cols-3 gap-5">
              <div className="space-y-3">
                <div className="relative">
                  <Search className="h-3.5 w-3.5 text-muted absolute left-3 top-2.5" />
                  <input
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder={tr("Search 48 reports...")}
                    className="w-full h-9 pl-8 pr-3 rounded-lg border border-border bg-card text-xs"
                  />
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {domains.map((d) => (
                    <button
                      key={d}
                      type="button"
                      onClick={() => setDomain(d)}
                      className={`px-2.5 py-1 rounded-full text-[11px] font-medium border ${
                        domain === d ? "bg-primary text-primary-fg border-primary" : "border-border bg-card text-muted"
                      }`}
                    >
                      {d}
                    </button>
                  ))}
                </div>
                <div className="rounded-2xl border border-border bg-card divide-y divide-border max-h-[540px] overflow-y-auto">
                  {filtered.map((r) => (
                    <button
                      key={r.id}
                      type="button"
                      onClick={() => setSelectedId(r.id)}
                      className={`w-full px-4 py-3 text-left text-xs hover:bg-app/50 ${
                        selectedId === r.id ? "bg-accent/60 border-l-2 border-l-primary" : ""
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono font-bold text-primary text-[11px]">{r.id}</span>
                        <span className="text-[10px] text-muted">{r.domain}</span>
                      </div>
                      <div className="font-semibold mt-0.5 khmer-safe">{tr(r.name)}</div>
                      <div className="text-[11px] text-muted line-clamp-1">{r.description}</div>
                    </button>
                  ))}
                </div>
              </div>

              <div className="lg:col-span-2">
                <Section
                  title={preview ? `${preview.report_id}: ${preview.name}` : "Report Preview"}
                  description={preview ? `Period: ${preview.period_label} · ${preview.row_count} rows` : ""}
                  flush
                  actions={
                    preview && (
                      <div className="flex items-center gap-1.5">
                        {preview.reconciliation_status && (
                          <Badge dot tone={preview.reconciliation_status === "PASS" ? "success" : "danger"}>
                            {`Reconciliation: ${preview.reconciliation_status}`}
                          </Badge>
                        )}
                        <button
                          type="button"
                          onClick={() => downloadProtectedFile(`/reports/${selectedId}/export?format=pdf&locale=${getLocale()}`, `${selectedId}.pdf`)}
                          className="h-8 px-2.5 rounded-lg border border-border bg-card text-xs font-semibold inline-flex items-center gap-1 hover:bg-accent"
                        >
                          <Download className="h-3.5 w-3.5" /> PDF
                        </button>
                        <button
                          type="button"
                          onClick={() => downloadProtectedFile(`/reports/${selectedId}/export?format=xlsx`, `${selectedId}.xlsx`)}
                          className="h-8 px-2.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1"
                        >
                          <Download className="h-3.5 w-3.5" /> XLSX
                        </button>
                      </div>
                    )
                  }
                >
                  {preview && (
                    <div className="overflow-x-auto max-h-[540px]">
                      <table className="w-full text-xs">
                        <thead>
                          <tr>
                            {preview.columns.map((c: string) => (
                              <Th key={c}>{c}</Th>
                            ))}
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-border">
                          {preview.rows.map((row: any[], i: number) => (
                            <tr key={i} className="hover:bg-app/40">
                              {row.map((cell, j) => (
                                <td key={j} className="px-4 py-2.5 tabular-nums whitespace-nowrap">
                                  {typeof cell === "number" ? cell.toLocaleString() : String(cell ?? "—")}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </Section>
              </div>
            </div>
          ) : (
            <Section
              title="Double-Entry Payroll Accounting Journal"
              description="Automated Debit/Credit general ledger postings per finalized payroll run"
              flush
              actions={
                journal && (
                  <div className="flex items-center gap-3 text-xs tabular-nums">
                    <span>Debit: <strong>{formatUSD(journal.total_debit)}</strong></span>
                    <span>Credit: <strong>{formatUSD(journal.total_credit)}</strong></span>
                    <Badge dot tone={journal.balanced ? "success" : "danger"}>
                      {journal.balanced ? "BALANCED" : "UNBALANCED"}
                    </Badge>
                  </div>
                )
              }
            >
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr>
                      <Th>Entry No</Th>
                      <Th>Date</Th>
                      <Th>Account</Th>
                      <Th>Description</Th>
                      <Th align="right">Debit</Th>
                      <Th align="right">Credit</Th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {(journal?.entries || []).map((e: any) => (
                      <tr key={e.id} className="hover:bg-app/40">
                        <td className="px-4 py-2.5 font-mono font-semibold">{e.entry_no}</td>
                        <td className="px-4 py-2.5 tabular-nums">{e.entry_date}</td>
                        <td className="px-4 py-2.5"><strong>{e.account_code}</strong> — {e.account_name}</td>
                        <td className="px-4 py-2.5 text-muted">{e.description}</td>
                        <td className="px-4 py-2.5 text-right tabular-nums">{e.debit > 0 ? formatUSD(e.debit) : "—"}</td>
                        <td className="px-4 py-2.5 text-right tabular-nums">{e.credit > 0 ? formatUSD(e.credit) : "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Section>
          )}
        </div>
      )}
    </AppShell>
  );
}
