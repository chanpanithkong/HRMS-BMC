"use client";

import { useEffect, useState } from "react";
import { KeyRound, ShieldCheck, Trash2, UserCog } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Badge, PageHeader, Section, Th } from "@/components/ui";
import { useAdminAuth } from "@/components/auth-provider";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

export default function AccountPage() {
  const { user, refresh } = useAdminAuth();
  const [sessions, setSessions] = useState<any[]>([]);
  const [pwForm, setPwForm] = useState({ current_password: "", new_password: "" });
  const [totpSetup, setTotpSetup] = useState<{ secret: string; provisioning_uri: string } | null>(null);
  const [totpCode, setTotpCode] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const loadSessions = () => apiFetch<any[]>("/auth/sessions").then(setSessions).catch(() => {});

  useEffect(() => {
    if (user) loadSessions();
  }, [user]);

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/auth/password", { method: "POST", body: JSON.stringify(pwForm) });
      setPwForm({ current_password: "", new_password: "" });
      setMsg(tr("Password updated successfully"));
    } catch (err: any) {
      alert(err.message);
    }
  };

  const start2FA = async () => {
    const res = await apiFetch<{ secret: string; provisioning_uri: string }>("/auth/2fa/setup", { method: "POST" });
    setTotpSetup(res);
  };

  const enable2FA = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/auth/2fa/enable", { method: "POST", body: JSON.stringify({ code: totpCode }) });
      setTotpSetup(null);
      setTotpCode("");
      await refresh();
      setMsg(tr("Two-factor authentication enabled"));
    } catch (err: any) {
      alert(err.message);
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <PageHeader icon={UserCog} title="My Account & Security" subtitle="Profile, password security, TOTP 2FA authenticator, and active session management" />

        {msg && <div className="rounded-xl border border-success/30 bg-success-soft text-success px-4 py-2.5 text-xs">{msg}</div>}

        <div className="grid lg:grid-cols-2 gap-5">
          <Section title="Change Password" description="Minimum 8 characters; hashed with Argon2id">
            <form onSubmit={changePassword} className="space-y-3 text-xs">
              <input
                required
                type="password"
                placeholder={tr("Current Password")}
                value={pwForm.current_password}
                onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
                className="w-full h-9 px-3 rounded-lg border border-border bg-app"
              />
              <input
                required
                minLength={8}
                type="password"
                placeholder={tr("New Password (min 8 chars)")}
                value={pwForm.new_password}
                onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
                className="w-full h-9 px-3 rounded-lg border border-border bg-app"
              />
              <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg font-semibold inline-flex items-center gap-1.5">
                <KeyRound className="h-3.5 w-3.5" /> {tr("Update Password")}
              </button>
            </form>
          </Section>

          <Section title="Two-Factor Authentication (TOTP)" description="Protect payroll and HR actions with an authenticator app">
            <div className="space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <span>{tr("Authenticator Status")}</span>
                <Badge dot tone={user?.totp_enabled ? "success" : "warning"}>
                  {user?.totp_enabled ? "Enabled" : "Not Enabled"}
                </Badge>
              </div>
              {!user?.totp_enabled && !totpSetup && (
                <button type="button" onClick={start2FA} className="h-9 px-4 rounded-lg bg-primary text-primary-fg font-semibold inline-flex items-center gap-1.5">
                  <ShieldCheck className="h-4 w-4" /> {tr("Set Up 2FA Authenticator")}
                </button>
              )}
              {totpSetup && (
                <form onSubmit={enable2FA} className="space-y-2.5 p-3 rounded-xl border border-border bg-app/40">
                  <div className="text-[11px] text-muted">{tr("Secret Key")}: <code className="font-mono font-bold text-current">{totpSetup.secret}</code></div>
                  <input
                    required
                    value={totpCode}
                    onChange={(e) => setTotpCode(e.target.value)}
                    placeholder={tr("Enter 6-digit code")}
                    className="w-full h-9 px-3 rounded-lg border border-border bg-card font-mono"
                  />
                  <button type="submit" className="h-8 px-3 rounded-lg bg-primary text-primary-fg font-semibold">{tr("Verify & Enable")}</button>
                </form>
              )}
              {user?.totp_enabled && (
                <button
                  type="button"
                  onClick={async () => {
                    await apiFetch("/auth/2fa/disable", { method: "POST" });
                    await refresh();
                    setMsg(tr("2FA disabled"));
                  }}
                  className="h-9 px-3 rounded-lg border border-danger/30 text-danger hover:bg-danger-soft font-semibold"
                >
                  {tr("Disable 2FA")}
                </button>
              )}
            </div>
          </Section>
        </div>

        <Section title="Active Sessions & Login History" flush>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr>
                  <Th>IP Address</Th>
                  <Th>User Agent</Th>
                  <Th>Created</Th>
                  <Th>Status</Th>
                  <Th align="right">Action</Th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {sessions.map((s) => (
                  <tr key={s.id} className="hover:bg-app/40">
                    <td className="px-4 py-2.5 font-mono">{s.ip_address}</td>
                    <td className="px-4 py-2.5 truncate max-w-[260px] text-muted">{s.user_agent}</td>
                    <td className="px-4 py-2.5 tabular-nums">{s.created_at.slice(0, 19).replace("T", " ")}</td>
                    <td className="px-4 py-2.5"><Badge tone={s.is_active ? "success" : "neutral"}>{s.is_active ? "Active" : "Revoked"}</Badge></td>
                    <td className="px-4 py-2.5 text-right">
                      {s.is_active && (
                        <button
                          type="button"
                          onClick={async () => {
                            await apiFetch(`/auth/sessions/${s.id}`, { method: "DELETE" });
                            loadSessions();
                          }}
                          className="h-7 px-2 rounded-md border border-border hover:bg-danger-soft hover:text-danger inline-flex items-center gap-1"
                        >
                          <Trash2 className="h-3 w-3" /> {tr("Revoke")}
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
    </AppShell>
  );
}
