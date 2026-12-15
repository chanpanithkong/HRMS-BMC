"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Building2, CheckCircle2, MapPin, Send, Users, Briefcase } from "lucide-react";
import { PortalShell } from "@/components/portal-shell";
import { PageSkeleton } from "@/components/skeletons";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface Vacancy {
  id: string;
  code: string;
  title: string;
  title_km: string | null;
  department_name: string;
  employment_type: string;
  location: string;
  headcount: number;
  salary_range_display: string | null;
  description: string | null;
  requirements: string | null;
  closing_date: string | null;
  applicant_count: number;
}

interface Storefront {
  company: { name: string; phone: string; email: string; address: string } | null;
  stats: { active_employees: number; branch_count: number; department_count: number; open_vacancies: number };
  branches: { id: string; code: string; name: string; city: string; phone: string }[];
  vacancies: Vacancy[];
}

export default function PublicCareersPage() {
  const [data, setData] = useState<Storefront | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedVac, setSelectedVac] = useState<Vacancy | null>(null);
  const [form, setForm] = useState({ applicant_name: "", email: "", phone: "", cover_note: "" });
  const [submitting, setSubmitting] = useState(false);
  const [submittedMsg, setSubmittedMsg] = useState<string | null>(null);
  const [, setTick] = useState(0);

  useEffect(() => {
    const onLoc = () => setTick((t) => t + 1);
    window.addEventListener("hpms-locale-change", onLoc);
    apiFetch<Storefront>("/public/storefront")
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
    return () => window.removeEventListener("hpms-locale-change", onLoc);
  }, []);

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedVac) return;
    setSubmitting(true);
    try {
      await apiFetch(`/public/vacancies/${selectedVac.id}/apply`, {
        method: "POST",
        body: JSON.stringify(form),
      });
      setSubmittedMsg(`${tr("Application submitted for")} ${selectedVac.title}`);
      setSelectedVac(null);
      setForm({ applicant_name: "", email: "", phone: "", cover_note: "" });
    } catch (err: any) {
      alert(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <PortalShell>
        <PageSkeleton />
      </PortalShell>
    );
  }

  return (
    <PortalShell company={data?.company}>
      <section className="border-b border-border bg-card">
        <div className="max-w-6xl mx-auto px-4 py-12 grid md:grid-cols-2 gap-8 items-center">
          <div className="space-y-4">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-info-soft text-info khmer-safe">
              <Briefcase className="h-3.5 w-3.5" />
              {tr("Now Hiring Across Cambodia")}
            </span>
            <h1 className="text-3xl font-bold tracking-tight khmer-safe">
              {tr("Build Your Career at")} {data?.company?.name || "Mekong Enterprise Group"}
            </h1>
            <p className="text-sm text-muted khmer-safe">
              {tr("Explore live job openings across our branches, or sign in to the Employee Self-Service Portal to view payslips, request leave, and manage attendance.")}
            </p>
            <div className="flex flex-wrap gap-3 pt-2">
              <a
                href="#open-positions"
                className="h-10 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center khmer-safe"
              >
                {tr("Browse Open Positions")}
              </a>
              <Link
                href="/ess"
                className="h-10 px-4 rounded-xl border border-border bg-card text-xs font-semibold inline-flex items-center hover:bg-accent khmer-safe"
              >
                {tr("Open Employee Portal")}
              </Link>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            {[
              { label: tr("Active Team Members"), value: data?.stats?.active_employees ?? 0, icon: Users },
              { label: tr("Open Vacancies"), value: data?.stats?.open_vacancies ?? 0, icon: Briefcase },
              { label: tr("Operating Branches"), value: data?.stats?.branch_count ?? 0, icon: Building2 },
              { label: tr("Departments"), value: data?.stats?.department_count ?? 0, icon: MapPin },
            ].map((s) => (
              <div key={s.label} className="rounded-2xl border border-border bg-app p-4 space-y-1">
                <s.icon className="h-4 w-4 text-primary" />
                <div className="text-2xl font-bold tabular-nums">{s.value}</div>
                <div className="text-xs text-muted khmer-safe">{s.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="open-positions" className="max-w-6xl mx-auto px-4 py-10 space-y-6">
        {submittedMsg && (
          <div className="rounded-xl border border-success/30 bg-success-soft text-success px-4 py-3 text-xs font-medium flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>{submittedMsg}</span>
          </div>
        )}

        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold khmer-safe">{tr("Open Positions")}</h2>
            <p className="text-xs text-muted khmer-safe">{tr("Live vacancies synchronized from HR Recruitment")}</p>
          </div>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {(data?.vacancies || []).map((v) => (
            <div key={v.id} className="rounded-2xl border border-border bg-card p-5 flex flex-col justify-between gap-4">
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-mono text-muted">{v.code}</span>
                  <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-success-soft text-success">
                    {v.employment_type}
                  </span>
                </div>
                <h3 className="font-bold text-sm khmer-safe">{v.title}</h3>
                <p className="text-xs text-muted">{v.department_name} · {v.location}</p>
                {v.salary_range_display && (
                  <p className="text-xs font-semibold text-primary tabular-nums">{v.salary_range_display}</p>
                )}
                <p className="text-xs text-muted line-clamp-3">{v.description}</p>
              </div>
              <div className="flex items-center justify-between pt-3 border-t border-border">
                <span className="text-[11px] text-muted tabular-nums">
                  {v.headcount} {tr("openings")}
                </span>
                <button
                  type="button"
                  onClick={() => setSelectedVac(v)}
                  className="h-8 px-3 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe"
                >
                  <Send className="h-3.5 w-3.5" />
                  {tr("Apply Now")}
                </button>
              </div>
            </div>
          ))}
        </div>

        <div className="pt-6 space-y-3">
          <h2 className="text-lg font-bold khmer-safe">{tr("Our Branches")}</h2>
          <div className="grid sm:grid-cols-3 gap-4">
            {(data?.branches || []).map((b) => (
              <div key={b.id} className="rounded-xl border border-border bg-card p-4 space-y-1">
                <div className="text-xs font-mono text-primary font-semibold">{b.code}</div>
                <div className="font-semibold text-sm khmer-safe">{b.name}</div>
                <div className="text-xs text-muted">{b.city} · {b.phone}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {selectedVac && (
        <div className="fixed inset-0 z-50 bg-black/50 grid place-items-center p-4">
          <form onSubmit={handleApply} className="w-full max-w-md rounded-2xl border border-border bg-card p-6 space-y-4 shadow-xl">
            <h3 className="font-bold text-base khmer-safe">{tr("Apply for")} {selectedVac.title}</h3>
            <div className="space-y-3">
              <input
                required
                placeholder={tr("Full Name")}
                value={form.applicant_name}
                onChange={(e) => setForm({ ...form, applicant_name: e.target.value })}
                className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs"
              />
              <input
                required
                type="email"
                placeholder={tr("Email Address")}
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs"
              />
              <input
                placeholder={tr("Phone Number")}
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs"
              />
              <textarea
                rows={3}
                placeholder={tr("Brief cover note or experience summary")}
                value={form.cover_note}
                onChange={(e) => setForm({ ...form, cover_note: e.target.value })}
                className="w-full p-3 rounded-lg border border-border bg-app text-xs"
              />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setSelectedVac(null)} className="h-9 px-3 rounded-lg border border-border text-xs khmer-safe">
                {tr("Cancel")}
              </button>
              <button type="submit" disabled={submitting} className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">
                {submitting ? tr("Submitting...") : tr("Submit Application")}
              </button>
            </div>
          </form>
        </div>
      )}
    </PortalShell>
  );
}
