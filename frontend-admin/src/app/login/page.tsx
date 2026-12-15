"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ShieldCheck } from "lucide-react";
import { apiFetch, setAdminTokens } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { LanguageSwitcher } from "@/components/language-switcher";
import { tr } from "@/lib/i18n";

export default function AdminLoginPage() {
  const router = useRouter();
  const { refresh } = useAdminAuth();
  const [identifier, setIdentifier] = useState("owner@hpms.local");
  const [password, setPassword] = useState("Admin@1234");
  const [totpCode, setTotpCode] = useState("");
  const [mfaStep, setMfaStep] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await apiFetch<any>("/auth/login", {
        method: "POST",
        body: JSON.stringify({
          identifier,
          password,
          totp_code: mfaStep ? totpCode : undefined,
          portal: "admin",
        }),
      });
      if (res.mfa_required) {
        setMfaStep(true);
        return;
      }
      setAdminTokens(res.access_token, res.refresh_token);
      await refresh();
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || tr("Incorrect username or password"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-app flex flex-col items-center justify-center p-4">
      <div className="w-full max-w-md space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 font-bold text-sm">
            <span className="h-8 w-8 rounded-lg bg-primary text-primary-fg grid place-items-center text-xs">HP</span>
            <span>HPMS Admin Console</span>
          </div>
          <LanguageSwitcher />
        </div>

        <form onSubmit={onSubmit} className="rounded-2xl border border-border bg-card p-6 space-y-5 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-accent text-primary grid place-items-center">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold khmer-safe">{tr("Staff Console Sign In")}</h1>
              <p className="text-xs text-muted khmer-safe">{tr("HR, Payroll, Finance & Management Access")}</p>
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
            {mfaStep && (
              <label className="block space-y-1">
                <span className="text-xs font-medium khmer-safe">{tr("6-Digit Authenticator Code")}</span>
                <input
                  required
                  value={totpCode}
                  onChange={(e) => setTotpCode(e.target.value)}
                  placeholder="000000"
                  className="w-full h-10 px-3 rounded-lg border border-border bg-app text-xs font-mono tracking-widest"
                />
              </label>
            )}
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full h-10 rounded-xl bg-primary text-primary-fg text-xs font-semibold khmer-safe"
          >
            {loading ? tr("Signing in...") : mfaStep ? tr("Verify 2FA & Sign In") : tr("Sign In")}
          </button>

          <div className="pt-2 border-t border-border text-[11px] text-muted space-y-1">
            <div className="font-semibold">{tr("Quick Demo Accounts")} (Password: <code>Admin@1234</code>)</div>
            <div className="flex flex-wrap gap-1.5">
              {["owner@hpms.local", "hrdir@hpms.local", "paymgr@hpms.local", "payoff@hpms.local", "auditor@hpms.local"].map((em) => (
                <button
                  key={em}
                  type="button"
                  onClick={() => setIdentifier(em)}
                  className="px-2 py-0.5 rounded bg-app border border-border hover:border-primary text-[10px]"
                >
                  {em.split("@")[0]}
                </button>
              ))}
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
