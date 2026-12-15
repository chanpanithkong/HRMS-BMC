"use client";

import { useEffect, useState } from "react";
import { Briefcase } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";

export default function RecruitmentPage() {
  const { user } = useAdminAuth();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (user) apiFetch("/recruitment").then(setData).catch(() => {});
  }, [user]);

  return (
    <AppShell>
      {!data ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader icon={Briefcase} title="Recruitment & Applicant Tracking" subtitle="Published vacancies synced live to the Public Careers Portal" />
          <Section title="Job Vacancies" flush>
            <table className="w-full text-xs">
              <thead><tr><Th>Code</Th><Th>Position Title</Th><Th>Location</Th><Th>Headcount</Th><Th>Salary Range</Th><Th>Status</Th></tr></thead>
              <tbody className="divide-y divide-border">
                {data.vacancies.map((v: any) => (
                  <tr key={v.id}><td className="px-4 py-2.5 font-mono font-semibold">{v.code}</td><td className="px-4 py-2.5 font-semibold">{v.title}</td><td className="px-4 py-2.5">{v.location}</td><td className="px-4 py-2.5 tabular-nums">{v.headcount}</td><td className="px-4 py-2.5">{v.salary_range_display}</td><td className="px-4 py-2.5"><Badge dot tone="success">{v.status}</Badge></td></tr>
                ))}
              </tbody>
            </table>
          </Section>
          <Section title="Candidate Applications" flush>
            <table className="w-full text-xs">
              <thead><tr><Th>Applicant</Th><Th>Vacancy</Th><Th>Email</Th><Th>Source</Th><Th>Stage</Th></tr></thead>
              <tbody className="divide-y divide-border">
                {data.applications.map((a: any) => (
                  <tr key={a.id}><td className="px-4 py-2.5 font-semibold">{a.applicant_name}</td><td className="px-4 py-2.5">{a.vacancy_title}</td><td className="px-4 py-2.5">{a.email}</td><td className="px-4 py-2.5">{a.source}</td><td className="px-4 py-2.5"><Badge tone="info">{a.stage}</Badge></td></tr>
                ))}
              </tbody>
            </table>
          </Section>
        </div>
      )}
    </AppShell>
  );
}
