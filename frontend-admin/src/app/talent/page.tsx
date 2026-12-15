"use client";

import { useEffect, useState } from "react";
import { Award } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { formatUSD } from "@/lib/i18n";

export default function TalentPage() {
  const { user } = useAdminAuth();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (user) apiFetch("/talent/overview").then(setData).catch(() => {});
  }, [user]);

  return (
    <AppShell>
      {!data ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={Award} title="Benefits, Performance, Training & Onboarding" subtitle="Employee benefits plans, performance cycles, training certifications, and checklists" />
          <div className="grid lg:grid-cols-2 gap-5">
            <Section title="Benefit Plans" flush>
              <table className="w-full text-xs">
                <thead><tr><Th>Code</Th><Th>Plan Name</Th><Th align="right">Employer Cost</Th><Th align="right">Enrolled</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.benefit_plans.map((p: any) => (
                    <tr key={p.id}><td className="px-4 py-2.5 font-mono">{p.code}</td><td className="px-4 py-2.5 font-semibold">{p.name}</td><td className="px-4 py-2.5 text-right tabular-nums">{formatUSD(p.employer_cost_usd)}</td><td className="px-4 py-2.5 text-right tabular-nums">{p.enrolled_count}</td></tr>
                  ))}
                </tbody>
              </table>
            </Section>
            <Section title="Performance Reviews" flush>
              <table className="w-full text-xs">
                <thead><tr><Th>Cycle</Th><Th>Employee</Th><Th>Stage</Th><Th align="right">Rating</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.performance_reviews.map((r: any) => (
                    <tr key={r.id}><td className="px-4 py-2.5">{r.cycle_name}</td><td className="px-4 py-2.5 font-semibold">{r.employee_name}</td><td className="px-4 py-2.5"><Badge tone="info">{r.stage}</Badge></td><td className="px-4 py-2.5 text-right tabular-nums font-bold">{r.rating ?? "—"}</td></tr>
                  ))}
                </tbody>
              </table>
            </Section>
          </div>
          <div className="grid lg:grid-cols-2 gap-5">
            <Section title="Training Courses" flush>
              <table className="w-full text-xs">
                <thead><tr><Th>Code</Th><Th>Course</Th><Th align="right">Hours</Th><Th align="right">Completed</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.training_courses.map((c: any) => (
                    <tr key={c.id}><td className="px-4 py-2.5 font-mono">{c.code}</td><td className="px-4 py-2.5 font-semibold">{c.title}</td><td className="px-4 py-2.5 text-right tabular-nums">{c.duration_hours}</td><td className="px-4 py-2.5 text-right tabular-nums">{c.completions}</td></tr>
                  ))}
                </tbody>
              </table>
            </Section>
            <Section title="Onboarding & Offboarding Checklists" flush>
              <table className="w-full text-xs">
                <thead><tr><Th>Type</Th><Th>Task</Th><Th>Owner</Th><Th>Status</Th></tr></thead>
                <tbody className="divide-y divide-border">
                  {data.checklists.map((ch: any) => (
                    <tr key={ch.id}><td className="px-4 py-2.5"><Badge tone="info">{ch.checklist_type}</Badge></td><td className="px-4 py-2.5">{ch.title}</td><td className="px-4 py-2.5 font-mono">{ch.owner_role}</td><td className="px-4 py-2.5"><Badge tone="warning">{ch.status}</Badge></td></tr>
                  ))}
                </tbody>
              </table>
            </Section>
          </div>
        </div>
      )}
    </AppShell>
  );
}
