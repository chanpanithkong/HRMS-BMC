"use client";

import { useState } from "react";
import { Save, Shield } from "lucide-react";
import { Badge, Tooltip } from "@/components/ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

const ALL_FLAGS = ["V", "C", "U", "D", "A", "X", "E", "M"];

function tierChip(flags: string[]) {
  if (!flags || flags.length === 0) return { label: "—", cls: "text-muted" };
  if (flags.includes("M")) return { label: "M", cls: "bg-primary text-primary-fg" };
  if (flags.includes("A")) return { label: "A", cls: "bg-warning-soft text-warning border border-warning/30" };
  if (flags.includes("C") || flags.includes("U") || flags.includes("D")) {
    return { label: "W", cls: "bg-info-soft text-info border border-info/30" };
  }
  return { label: "V", cls: "bg-success-soft text-success border border-success/30" };
}

export function RbacMatrixPanel({
  matrix,
  canManage,
  onSaved,
}: {
  matrix: { modules: { code: string; name: string; domain: string }[]; roles: any[] };
  canManage: boolean;
  onSaved: () => void;
}) {
  const [view, setView] = useState<"grid" | "editor" | "directory">("grid");
  const [selectedRoleId, setSelectedRoleId] = useState<string>(matrix.roles[0]?.id || "");
  const [draft, setDraft] = useState<Record<string, string[]>>(() => {
    const r = matrix.roles[0];
    return r ? JSON.parse(JSON.stringify(r.permissions || {})) : {};
  });
  const [dirty, setDirty] = useState(false);
  const [saving, setSaving] = useState(false);

  const selectRole = (role: any) => {
    setSelectedRoleId(role.id);
    setDraft(JSON.parse(JSON.stringify(role.permissions || {})));
    setDirty(false);
  };

  const toggleFlag = (mod: string, flag: string) => {
    if (!canManage) return;
    setDraft((prev) => {
      const cur = new Set(prev[mod] || []);
      if (cur.has(flag)) cur.delete(flag);
      else cur.add(flag);
      return { ...prev, [mod]: Array.from(cur) };
    });
    setDirty(true);
  };

  const applyPreset = (mod: string, preset: "none" | "view" | "edit" | "full") => {
    if (!canManage) return;
    const map = { none: [], view: ["V"], edit: ["V", "C", "U"], full: ALL_FLAGS };
    setDraft((prev) => ({ ...prev, [mod]: map[preset] }));
    setDirty(true);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await apiFetch(`/settings/rbac/roles/${selectedRoleId}`, {
        method: "PUT",
        body: JSON.stringify({ permissions: draft }),
      });
      setDirty(false);
      onSaved();
    } catch (e: any) {
      alert(e.message);
    } finally {
      setSaving(false);
    }
  };

  const selectedRole = matrix.roles.find((r) => r.id === selectedRoleId);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex rounded-xl border border-border bg-app p-1">
          {[
            { id: "grid", label: "Cross-Role Matrix" },
            { id: "editor", label: "Role Editor" },
            { id: "directory", label: "Role Directory" },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setView(t.id as any)}
              className={`h-8 px-3 rounded-lg text-xs font-semibold khmer-safe ${
                view === t.id ? "bg-card text-primary shadow-sm" : "text-muted hover:text-current"
              }`}
            >
              {tr(t.label)}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2 text-[11px] text-muted">
          <span className="px-1.5 py-0.5 rounded bg-primary text-primary-fg font-bold">M</span> Manage
          <span className="px-1.5 py-0.5 rounded bg-warning-soft text-warning font-bold">A</span> Approve
          <span className="px-1.5 py-0.5 rounded bg-info-soft text-info font-bold">W</span> Write
          <span className="px-1.5 py-0.5 rounded bg-success-soft text-success font-bold">V</span> View
        </div>
      </div>

      {/* View 1: Cross-Role Matrix Grid */}
      {view === "grid" && (
        <div className="overflow-x-auto border border-border rounded-xl">
          <table className="w-full text-xs border-collapse">
            <thead>
              <tr className="bg-app/60 border-b border-border">
                <th className="sticky left-0 z-10 bg-card px-3 py-2 text-left font-semibold min-w-[200px] border-r border-border khmer-safe">
                  {tr("Module")}
                </th>
                {matrix.roles.map((r) => (
                  <th key={r.id} className="px-2 py-2 text-center font-mono text-[10px] font-bold">
                    {r.code}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {matrix.modules.map((m) => (
                <tr key={m.code} className="hover:bg-app/40">
                  <td className="sticky left-0 z-10 bg-card px-3 py-2 font-medium border-r border-border">
                    <div className="khmer-safe">{tr(m.name)}</div>
                    <div className="text-[10px] text-muted">{m.domain}</div>
                  </td>
                  {matrix.roles.map((r) => {
                    const flags: string[] = r.permissions?.[m.code] || [];
                    const chip = tierChip(flags);
                    return (
                      <td key={r.id} className="px-1.5 py-2 text-center">
                        <Tooltip text={flags.length ? `${r.code}: ${flags.join(", ")}` : `${r.code}: No access`}>
                          <span className={`inline-grid place-items-center h-6 w-6 rounded-md text-[10px] font-bold ${chip.cls}`}>
                            {chip.label}
                          </span>
                        </Tooltip>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* View 2: Inline 2-Pane Role Editor */}
      {view === "editor" && (
        <div className="grid lg:grid-cols-4 gap-4">
          <div className="space-y-1.5 border border-border rounded-xl p-2 bg-app/40 max-h-[520px] overflow-y-auto">
            {matrix.roles.map((r) => {
              const cov = Math.round((Object.values(r.permissions || {}).filter((a: any) => a?.length > 0).length / Math.max(matrix.modules.length, 1)) * 100);
              return (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => selectRole(r)}
                  className={`w-full p-2.5 rounded-lg text-left space-y-1 ${
                    r.id === selectedRoleId ? "bg-card border border-primary/40 shadow-sm" : "hover:bg-card/60"
                  }`}
                >
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span>{r.name}</span>
                    <span className="font-mono text-[10px] text-muted">{r.code}</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-border overflow-hidden">
                    <div className="h-full bg-primary" style={{ width: `${cov}%` }} />
                  </div>
                </button>
              );
            })}
          </div>

          <div className="lg:col-span-3 border border-border rounded-xl overflow-hidden">
            <div className="px-4 py-3 border-b border-border flex items-center justify-between bg-app/40">
              <div>
                <div className="font-bold text-sm">{selectedRole?.name} ({selectedRole?.code})</div>
                <div className="text-[11px] text-muted">{selectedRole?.description}</div>
              </div>
              {canManage && (
                <button
                  type="button"
                  disabled={!dirty || saving}
                  onClick={handleSave}
                  className="h-8 px-3 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 disabled:opacity-40"
                >
                  <Save className="h-3.5 w-3.5" /> {saving ? tr("Saving...") : tr("Save Changes")}
                </button>
              )}
            </div>
            <div className="max-h-[460px] overflow-y-auto divide-y divide-border">
              {matrix.modules.map((m) => {
                const activeFlags = draft[m.code] || [];
                return (
                  <div key={m.code} className="px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
                    <div className="min-w-[180px]">
                      <div className="font-medium khmer-safe">{tr(m.name)}</div>
                      <div className="text-[10px] text-muted">{m.domain}</div>
                    </div>
                    <div className="flex items-center gap-1">
                      {ALL_FLAGS.map((f) => {
                        const on = activeFlags.includes(f);
                        return (
                          <button
                            key={f}
                            type="button"
                            disabled={!canManage}
                            onClick={() => toggleFlag(m.code, f)}
                            className={`h-7 w-7 rounded-md text-[11px] font-bold border transition-colors ${
                              on ? "bg-primary text-primary-fg border-primary" : "border-border text-muted hover:bg-accent"
                            }`}
                          >
                            {f}
                          </button>
                        );
                      })}
                    </div>
                    {canManage && (
                      <div className="flex gap-1">
                        {(["none", "view", "edit", "full"] as const).map((pr) => (
                          <button
                            key={pr}
                            type="button"
                            onClick={() => applyPreset(m.code, pr)}
                            className="px-2 py-1 rounded border border-border text-[10px] uppercase hover:bg-accent"
                          >
                            {pr}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* View 3: Role Directory with Coverage Bars */}
      {view === "directory" && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {matrix.roles.map((r) => {
            const perms = Object.values(r.permissions || {}) as string[][];
            const activeMods = perms.filter((a) => a?.length > 0).length;
            const cov = Math.round((activeMods / Math.max(matrix.modules.length, 1)) * 100);
            return (
              <div key={r.id} className="rounded-xl border border-border bg-app/30 p-4 space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Shield className="h-4 w-4 text-primary" />
                    <span className="font-bold text-xs">{r.name}</span>
                  </div>
                  <Badge tone="info">{r.data_scope}</Badge>
                </div>
                <p className="text-[11px] text-muted line-clamp-2">{r.description}</p>
                <div className="space-y-1">
                  <div className="flex justify-between text-[11px] tabular-nums">
                    <span>{activeMods}/{matrix.modules.length} {tr("modules")}</span>
                    <span className="font-semibold">{cov}%</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-border overflow-hidden">
                    <div className="h-full bg-primary" style={{ width: `${cov}%` }} />
                  </div>
                </div>
                <div className="text-[11px] text-muted tabular-nums">{r.user_count} {tr("assigned users")}</div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
