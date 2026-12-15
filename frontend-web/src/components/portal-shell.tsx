"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Briefcase, LogOut, Moon, Sun, UserCheck } from "lucide-react";
import { useWebAuth } from "./auth-provider";
import { LanguageSwitcher } from "./language-switcher";
import { tr } from "@/lib/i18n";

export function PortalShell({
  children,
  company,
}: {
  children: React.ReactNode;
  company?: { name?: string; phone?: string; email?: string; address?: string } | null;
}) {
  const { user, signOut } = useWebAuth();
  const pathname = usePathname();
  const router = useRouter();
  const [, setTick] = useState(0);
  const [dark, setDark] = useState(false);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    const onLoc = () => setTick((t) => t + 1);
    window.addEventListener("hpms-locale-change", onLoc);
    return () => window.removeEventListener("hpms-locale-change", onLoc);
  }, []);

  const toggleTheme = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    window.localStorage.setItem("hpms_web_theme", next ? "dark" : "light");
  };

  return (
    <div className="min-h-screen flex flex-col bg-app">
      <header className="sticky top-0 z-40 h-15 border-b border-border bg-card/95 backdrop-blur">
        <div className="max-w-6xl mx-auto h-full px-4 flex items-center justify-between gap-3">
          <Link href="/" className="flex items-center gap-2.5 font-bold text-sm tracking-tight whitespace-nowrap shrink-0">
            <span className="h-8 w-8 rounded-lg bg-primary text-primary-fg grid place-items-center">
              <Briefcase className="h-4 w-4" />
            </span>
            <span className="khmer-safe">{company?.name || tr("Mekong Enterprise Group")}</span>
          </Link>

          <nav className="flex items-center gap-1.5 overflow-x-auto">
            <Link
              href="/"
              className={`h-9 px-3 rounded-lg inline-flex items-center text-xs font-medium whitespace-nowrap shrink-0 khmer-safe ${
                pathname === "/" ? "bg-accent text-primary font-semibold" : "text-muted hover:text-current"
              }`}
            >
              {tr("Careers")}
            </Link>
            <Link
              href="/ess"
              className={`h-9 px-3 rounded-lg inline-flex items-center text-xs font-medium whitespace-nowrap shrink-0 khmer-safe ${
                pathname.startsWith("/ess") ? "bg-accent text-primary font-semibold" : "text-muted hover:text-current"
              }`}
            >
              {tr("Employee Self-Service")}
            </Link>
          </nav>

          <div className="flex items-center gap-2 shrink-0">
            <LanguageSwitcher />
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="h-9 w-9 rounded-lg border border-border bg-card grid place-items-center hover:bg-accent"
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            {user ? (
              <div className="flex items-center gap-2">
                <Link
                  href="/ess"
                  className="hidden sm:inline-flex items-center gap-1.5 h-9 px-3 rounded-lg bg-accent text-primary text-xs font-semibold whitespace-nowrap shrink-0"
                >
                  <UserCheck className="h-3.5 w-3.5" />
                  <span>{user.full_name}</span>
                </Link>
                <button
                  type="button"
                  onClick={async () => {
                    await signOut();
                    router.push("/login");
                  }}
                  className="h-9 px-2.5 rounded-lg border border-border text-xs font-medium inline-flex items-center gap-1 hover:bg-danger-soft hover:text-danger whitespace-nowrap shrink-0"
                >
                  <LogOut className="h-3.5 w-3.5" />
                  <span className="khmer-safe">{tr("Sign Out")}</span>
                </button>
              </div>
            ) : (
              <Link
                href="/login"
                className="h-9 px-3.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center whitespace-nowrap shrink-0 khmer-safe"
              >
                {tr("Employee Sign In")}
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1">{children}</main>

      <footer className="border-t border-border bg-card py-6 mt-12">
        <div className="max-w-6xl mx-auto px-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs text-muted">
          <div>
            <p className="font-semibold text-current khmer-safe">{company?.name || tr("Mekong Enterprise Group")}</p>
            {company?.address && <p>{company.address}</p>}
          </div>
          <div className="flex flex-wrap items-center gap-4">
            {company?.phone && <span>{company.phone}</span>}
            {company?.email && <span>{company.email}</span>}
            <span className="khmer-safe">{tr("HR & Payroll Self-Service Portal")}</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
