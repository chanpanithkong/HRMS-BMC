"use client";

import { useEffect, useState } from "react";
import { Building2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";

export default function OrganisationPage() {
  const { user } = useAdminAuth();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (user) apiFetch("/org/overview").then(setData).catch(() => {});
  }, [user]);

  return (
    <AppShell>
      {!data ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={Building2} title="Organisation & Holiday Calendars" subtitle="Branches, departments, positions, cost centres, and approved Cambodia public holidays" />

          <div className="grid lg:grid-cols-2 gap-5">
            <Section title="Branches" flush>
              <table className="w-full text-xs">
                <thead><tr><Th>Code</Th><Th>Branch Name</Th><Th>City</Th><Th>Status</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.branches.map((b: any) => (
                    <tr key={b.id}><td className="px-4 py-2.5 font-mono font-semibold">{b.code}</td><td className="px-4 py-2.5">{b.name}</td><td className="px-4 py-2.5">{b.city}</td><td className="px-4 py-2.5"><Badge tone="success">{b.is_headquarters ? "HQ" : "Active"}</Badge></td></tr>
                  ))}
                </tbody>
              </table>
            </Section>

            <Section title="Departments" flush>
              <table className="w-full text-xs">
                <thead><tr><Th>Code</Th><Th>Department</Th><Th>Khmer Name</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.departments.map((d: any) => (
                    <tr key={d.id}><td className="px-4 py-2.5 font-mono font-semibold">{d.code}</td><td className="px-4 py-2.5">{d.name}</td><td className="px-4 py-2.5 khmer-safe text-muted">{d.name_km || "—"}</td></tr>
                  ))}
                </tbody>
              </table>
            </Section>
          </div>

          <Section title="Approved Public Holiday Calendar" flush>
            <table className="w-full text-xs">
              <thead><tr><Th>Date</Th><Th>Holiday Name</Th><Th>Khmer Name</Th></tr></thead>
              <tbody className="divide-y divide-border">
                {data.holidays.slice(0, 12).map((h: any) => (
                  <tr key={h.id}><td className="px-4 py-2.5 font-mono tabular-nums">{h.holiday_date}</td><td className="px-4 py-2.5 font-medium">{h.name}</td><td className="px-4 py-2.5 khmer-safe text-muted">{h.name_km || "—"}</td></tr>
                ))}
              </tbody>
            </table>
          </Section>
        </div>
      )}
    </AppShell>
  );
}
