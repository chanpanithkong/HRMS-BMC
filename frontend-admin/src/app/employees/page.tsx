"use client";

import { useEffect, useState } from "react";
import { Plus, Search, Users } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { TableSkeleton } from "@/components/skeletons";
import { Badge, Modal, PageHeader, PaginationBar, Section, Select, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function EmployeesPage() {
  const { user, can, activeBranchId } = useAdminAuth();
  const [rows, setRows] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    full_name_km: "",
    work_email: "",
    work_phone: "",
    hire_date: "2026-12-15",
    employment_type: "PERMANENT",
  });

  const load = async () => {
    setLoading(true);
    try {
      const qs = new URLSearchParams();
      if (search) qs.set("search", search);
      if (statusFilter) qs.set("status", statusFilter);
      if (activeBranchId && activeBranchId !== "ALL") qs.set("branch_id", activeBranchId);
      const data = await apiFetch<any[]>(`/employees?${qs.toString()}`);
      setRows(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user) load();
  }, [user, statusFilter, activeBranchId]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/employees", { method: "POST", body: JSON.stringify(form) });
      setCreateOpen(false);
      setForm({ first_name: "", last_name: "", full_name_km: "", work_email: "", work_phone: "", hire_date: "2026-12-15", employment_type: "PERMANENT" });
      load();
    } catch (err: any) {
      alert(err.message);
    }
  };

  const pageSize = 10;
  const paged = rows.slice((page - 1) * pageSize, page * pageSize);

  return (
    <AppShell>
      {loading ? (
        <TableSkeleton />
      ) : (
        <div className="space-y-5">
          <PageHeader
            icon={Users}
            title="Employee Directory"
            subtitle="Centralized staff master records with role-scoped confidential field protection"
            action={
              can("employees", "create") && (
                <button
                  type="button"
                  onClick={() => setCreateOpen(true)}
                  className="h-9 px-3.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe"
                >
                  <Plus className="h-4 w-4" /> {tr("Add Employee")}
                </button>
              )
            }
          />

          <Section
            title="Workforce Roster"
            description={`${rows.length} employees in current scope`}
            flush
            actions={
              <div className="flex items-center gap-2">
                <div className="relative">
                  <Search className="h-3.5 w-3.5 text-muted absolute left-2.5 top-2.5" />
                  <input
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    onKeyDown={(e) => e.key === "Enter" && load()}
                    placeholder={tr("Search name, ID, email...")}
                    className="h-9 pl-8 pr-3 rounded-lg border border-border bg-app text-xs w-52"
                  />
                </div>
                <Select
                  value={statusFilter}
                  onChange={setStatusFilter}
                  options={[
                    { value: "", label: "All Statuses" },
                    { value: "ACTIVE", label: "Active" },
                    { value: "PROBATION", label: "Probation" },
                    { value: "ONBOARDING", label: "Onboarding" },
                    { value: "TERMINATED", label: "Terminated" },
                  ]}
                />
              </div>
            }
          >
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr>
                    <Th>Employee ID</Th>
                    <Th>Full Name</Th>
                    <Th>Branch</Th>
                    <Th>Department</Th>
                    <Th>Position</Th>
                    <Th>Bank Account</Th>
                    <Th>Status</Th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {paged.map((e) => (
                    <tr key={e.id} className="hover:bg-app/40">
                      <td className="px-4 py-3 font-mono font-semibold">{e.employee_code}</td>
                      <td className="px-4 py-3">
                        <div className="font-semibold">{e.full_name}</div>
                        <div className="text-[11px] text-muted khmer-safe">{e.full_name_km || e.work_email}</div>
                      </td>
                      <td className="px-4 py-3">{e.branch_name}</td>
                      <td className="px-4 py-3">{e.department_name}</td>
                      <td className="px-4 py-3">{e.position_title}</td>
                      <td className="px-4 py-3 font-mono text-[11px] text-muted">
                        {e.bank_name ? `${e.bank_name} (${e.bank_account_masked})` : "—"}
                      </td>
                      <td className="px-4 py-3">
                        <Badge dot tone={e.status === "ACTIVE" ? "success" : e.status === "PROBATION" ? "warning" : "info"}>
                          {e.status}
                        </Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <PaginationBar page={page} pageSize={pageSize} total={rows.length} onPageChange={setPage} />
          </Section>

          <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Create New Employee">
            <form onSubmit={handleCreate} className="space-y-3 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <input required placeholder={tr("First Name")} value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-app" />
                <input required placeholder={tr("Last Name")} value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-app" />
              </div>
              <input placeholder={tr("Khmer Full Name (Optional)")} value={form.full_name_km} onChange={(e) => setForm({ ...form, full_name_km: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-app khmer-safe" />
              <input required type="email" placeholder={tr("Work Email")} value={form.work_email} onChange={(e) => setForm({ ...form, work_email: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-app" />
              <div className="grid grid-cols-2 gap-3">
                <input placeholder={tr("Work Phone")} value={form.work_phone} onChange={(e) => setForm({ ...form, work_phone: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-app" />
                <input required type="date" value={form.hire_date} onChange={(e) => setForm({ ...form, hire_date: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-app" />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setCreateOpen(false)} className="h-9 px-3 rounded-lg border border-border">{tr("Cancel")}</button>
                <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg font-semibold">{tr("Create Employee")}</button>
              </div>
            </form>
          </Modal>
        </div>
      )}
    </AppShell>
  );
}
