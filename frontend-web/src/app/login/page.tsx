"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Lock } from "lucide-react";
import { PortalShell } from "@/components/portal-shell";
import { apiFetch, setWebTokens } from "@/lib/api";
import { useWebAuth } from "@/components/auth-provider";
import { tr } from "@/lib/i18n";

export default function WebLoginPage() {
  const router = useRouter();
  const { refresh } = useWebAuth();
  const [identifier, setIdentifier] = useState("employee@hpms.local");
  const [password, setPassword] = useState("Admin@1234");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await apiFetch<any>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ identifier, password, portal: "web" }),
      });
      setWebTokens(res.access_token, res.refresh_token);
      await refresh();
      router.push("/ess");
    } catch (err: any) {
      setError(err.message || tr("Incorrect username or password"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <PortalShell>
      <div className="max-w-md mx-auto px-4 py-16">
        <form onSubmit={onSubmit} className="rounded-2xl border border-border bg-card p-6 space-y-5 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-accent text-primary grid place-items-center">
              <Lock className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold khmer-safe">{tr("Employee Self-Service")}</h1>
              <p className="text-xs text-muted khmer-safe">{tr("Sign in to view payslips, leave and attendance")}</p>
            </div>
          </div>

          {error && (
            <div className="rounded-xl border border-danger/25 bg-danger-soft text-danger px-3 py-2 text-xs">{error}</div>
          )}

          <div className="space-y-3">
            <label className="block space-y-1">
              <span className="text-xs font-medium khmer-safe">{tr("Work Email or Username")}</span>
              <input
                required
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs"
              />
            </label>
            <label className="block space-y-1">
              <span className="text-xs font-medium khmer-safe">{tr("Password")}</span>
              <input
                required
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs"
              />
            </label>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full h-10 rounded-xl bg-primary text-primary-fg text-xs font-semibold khmer-safe"
          >
            {loading ? tr("Signing in...") : tr("Sign In")}
          </button>

          <p className="text-[11px] text-muted text-center">
            Demo Employee: <code>employee@hpms.local</code> / <code>Admin@1234</code>
          </p>
        </form>
      </div>
    </PortalShell>
  );
}
