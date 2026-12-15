"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import React, { useEffect, useRef, useState } from "react";
import {
  Award,
  BarChart3,
  Bell,
  Briefcase,
  Building2,
  CalendarDays,
  Check,
  ChevronDown,
  Clock,
  CreditCard,
  FileSpreadsheet,
  FileText,
  Landmark,
  LayoutDashboard,
  LogOut,
  Maximize2,
  Moon,
  PanelLeft,
  Plus,
  Search,
  Settings,
  ShieldCheck,
  Sun,
  Timer,
  UserCog,
  Users,
  Wallet,
} from "lucide-react";
import { useAdminAuth } from "./auth-provider";
import { LanguageSwitcher } from "./language-switcher";
import { DashboardSkeleton } from "./skeletons";
import { Tooltip } from "./ui";
import { apiFetch } from "@/lib/api";
import { tr } from "@/lib/i18n";

interface NavItem {
  href: string;
  label: string;
  module: string;
  icon: React.ComponentType<{ className?: string }>;
}

const NAV_GROUPS: { group: string; items: NavItem[] }[] = [
  {
    group: "Overview",
    items: [{ href: "/dashboard", label: "Dashboard", module: "dashboard", icon: LayoutDashboard }],
  },
  {
    group: "People & Organisation",
    items: [
      { href: "/employees", label: "Employees", module: "employees", icon: Users },
      { href: "/organisation", label: "Organisation", module: "organisation", icon: Building2 },
      { href: "/contracts", label: "Contracts", module: "contracts", icon: FileText },
      { href: "/recruitment", label: "Recruitment", module: "recruitment", icon: Briefcase },
      { href: "/talent", label: "Talent & Benefits", module: "benefits", icon: Award },
    ],
  },
  {
    group: "Time & Leave",
    items: [
      { href: "/attendance", label: "Attendance", module: "attendance", icon: Clock },
      { href: "/leave", label: "Leave Management", module: "leave", icon: CalendarDays },
      { href: "/overtime", label: "Overtime", module: "overtime", icon: Timer },
    ],
  },
  {
    group: "Payroll & Finance",
    items: [
      { href: "/payroll", label: "Payroll Runs", module: "payroll", icon: Wallet },
      { href: "/payslips", label: "Payslips", module: "payslips", icon: FileSpreadsheet },
      { href: "/payments", label: "Payment Batches", module: "payments", icon: Landmark },
      { href: "/loans", label: "Advances & Loans", module: "loans", icon: CreditCard },
    ],
  },
  {
    group: "Analytics & Control",
    items: [
      { href: "/reports", label: "Reports & Journal", module: "reports", icon: BarChart3 },
      { href: "/settings", label: "Settings & RBAC", module: "settings", icon: Settings },
    ],
  },
];

function useDismissPopover(open: boolean, ref: React.RefObject<HTMLDivElement | null>, onClose: () => void) {
  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) onClose();
    };
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onEsc);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onEsc);
    };
  }, [open, ref, onClose]);
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, loading, can, activeBranchId, setActiveBranchId, signOut } = useAdminAuth();
  const pathname = usePathname();
  const router = useRouter();
  const sidebarRef = useRef<HTMLDivElement>(null);

  const [collapsed, setCollapsed] = useState(false);
  const [quickOpen, setQuickOpen] = useState(false);
  const [branchOpen, setBranchOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [userOpen, setUserOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [notifs, setNotifs] = useState<any[]>([]);
  const [dark, setDark] = useState(false);
  const [accent, setAccent] = useState("blue");
  const [fontSize, setFontSize] = useState("md");
  const [, setTick] = useState(0);

  const quickRef = useRef<HTMLDivElement>(null);
  const branchRef = useRef<HTMLDivElement>(null);
  const notifRef = useRef<HTMLDivElement>(null);
  const userRef = useRef<HTMLDivElement>(null);

  useDismissPopover(quickOpen, quickRef, () => setQuickOpen(false));
  useDismissPopover(branchOpen, branchRef, () => setBranchOpen(false));
  useDismissPopover(notifOpen, notifRef, () => setNotifOpen(false));
  useDismissPopover(userOpen, userRef, () => setUserOpen(false));

  useEffect(() => {
    if (!loading && !user) router.push("/login");
  }, [loading, user, router]);

  // Preserve sidebar internal scroll across route navigation
  useEffect(() => {
    const saved = window.sessionStorage.getItem("hpms_sidebar_scroll");
    if (saved && sidebarRef.current) {
      sidebarRef.current.scrollTop = Number(saved);
    }
  }, [pathname]);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    setAccent(window.localStorage.getItem("hpms_admin_accent") || "blue");
    setFontSize(window.localStorage.getItem("hpms_admin_font_size") || "md");
    const onLoc = () => setTick((t) => t + 1);
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((v) => !v);
      }
    };
    window.addEventListener("hpms-admin-locale-change", onLoc);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("hpms-admin-locale-change", onLoc);
      window.removeEventListener("keydown", onKey);
    };
  }, []);

  useEffect(() => {
    if (user) {
      apiFetch<any[]>("/notifications").then(setNotifs).catch(() => {});
    }
  }, [user]);

  const applyTheme = (isDark: boolean) => {
    setDark(isDark);
    document.documentElement.classList.toggle("dark", isDark);
    window.localStorage.setItem("hpms_admin_theme", isDark ? "dark" : "light");
  };

  const applyAccent = (acc: string) => {
    setAccent(acc);
    document.documentElement.setAttribute("data-accent", acc);
    window.localStorage.setItem("hpms_admin_accent", acc);
  };

  const applyFontSize = (sz: string) => {
    const map: Record<string, string> = { sm: "15.5px", md: "17.5px", lg: "19px", xl: "20.5px" };
    setFontSize(sz);
    document.documentElement.style.setProperty("--root-font-size", map[sz] || "17.5px");
    window.localStorage.setItem("hpms_admin_font_size", sz);
  };

  if (loading || !user) {
    return <DashboardSkeleton />;
  }

  const allNavItems = NAV_GROUPS.flatMap((g) => g.items).filter((i) => can(i.module, "view"));
  const unreadCount = notifs.filter((n) => !n.is_read).length;
  const activeBranch = user.branches.find((b) => b.id === activeBranchId);
  const initials = user.full_name
    .split(" ")
    .map((p) => p[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="min-h-screen flex bg-app">
      {/* Sticky 100vh Collapsible Sidebar */}
      <aside
        className={`sticky top-0 h-screen shrink-0 border-r border-border bg-card flex flex-col transition-all duration-200 ${
          collapsed ? "w-16" : "w-60"
        }`}
      >
        <div className="h-14 px-3.5 border-b border-border flex items-center gap-2.5 shrink-0">
          <div className="h-8 w-8 rounded-lg bg-primary text-primary-fg grid place-items-center font-bold text-xs shrink-0">
            HP
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <div className="font-bold text-xs truncate">HPMS Enterprise</div>
              <div className="text-[10px] text-muted truncate">{user.company_name}</div>
            </div>
          )}
        </div>

        <nav
          ref={sidebarRef}
          onScroll={(e) => window.sessionStorage.setItem("hpms_sidebar_scroll", String(e.currentTarget.scrollTop))}
          className="flex-1 overflow-y-auto px-2 py-3 space-y-4"
        >
          {NAV_GROUPS.map((grp) => {
            const visible = grp.items.filter((i) => can(i.module, "view"));
            if (visible.length === 0) return null;
            return (
              <div key={grp.group} className="space-y-1">
                {!collapsed && (
                  <div className="px-2.5 text-[10px] font-semibold uppercase tracking-wider text-muted khmer-safe">
                    {tr(grp.group)}
                  </div>
                )}
                {visible.map((item) => {
                  const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
                  const linkEl = (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={`h-9 px-2.5 rounded-lg flex items-center gap-2.5 text-xs font-medium transition-colors ${
                        active ? "bg-accent text-primary font-semibold" : "text-muted hover:bg-app hover:text-current"
                      }`}
                    >
                      <item.icon className="h-4 w-4 shrink-0" />
                      {!collapsed && <span className="truncate khmer-safe">{tr(item.label)}</span>}
                    </Link>
                  );
                  return collapsed ? (
                    <Tooltip key={item.href} text={item.label}>
                      {linkEl}
                    </Tooltip>
                  ) : (
                    linkEl
                  );
                })}
              </div>
            );
          })}
        </nav>

        {/* Bottom-of-Sidebar Identity / Role / Branch Card */}
        <div className="p-2.5 border-t border-border shrink-0">
          <Link
            href="/account"
            className="flex items-center gap-2.5 p-2 rounded-xl bg-app hover:bg-accent/60 transition-colors"
          >
            <div className="h-8 w-8 rounded-lg bg-primary text-primary-fg grid place-items-center text-xs font-bold shrink-0">
              {initials}
            </div>
            {!collapsed && (
              <div className="min-w-0 flex-1">
                <div className="text-xs font-semibold truncate">{user.full_name}</div>
                <div className="text-[10px] text-muted truncate">{user.role_name}</div>
              </div>
            )}
          </Link>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 min-w-0 flex flex-col">
        {/* Single-Line Top Bar */}
        <header className="sticky top-0 z-30 h-14 px-4 border-b border-border bg-card/95 backdrop-blur flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 min-w-0">
            <Tooltip text="Toggle sidebar">
              <button
                type="button"
                onClick={() => setCollapsed((v) => !v)}
                className="h-9 w-9 rounded-lg border border-border bg-card grid place-items-center hover:bg-accent shrink-0"
              >
                <PanelLeft className="h-4 w-4" />
              </button>
            </Tooltip>

            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              className="h-9 px-3 rounded-lg border border-border bg-app text-xs text-muted inline-flex items-center gap-2 hover:bg-accent/50 whitespace-nowrap shrink-0"
            >
              <Search className="h-3.5 w-3.5" />
              <span className="hidden md:inline khmer-safe">{tr("Quick search...")}</span>
              <kbd className="hidden sm:inline px-1.5 py-0.5 rounded bg-card border border-border text-[10px] font-mono">Ctrl+K</kbd>
            </button>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {/* Quick Create Popover */}
            <div ref={quickRef} className="relative">
              <Tooltip text="Quick Create">
                <button
                  type="button"
                  onClick={() => setQuickOpen((v) => !v)}
                  className="h-9 w-9 rounded-lg bg-primary text-primary-fg grid place-items-center shrink-0"
                >
                  <Plus className="h-4 w-4" />
                </button>
              </Tooltip>
              {quickOpen && (
                <div className="absolute right-0 mt-1.5 w-48 rounded-xl border border-border bg-card shadow-xl py-1.5 z-50">
                  {[
                    { label: "New Employee", href: "/employees?new=1", mod: "employees" },
                    { label: "New Payroll Run", href: "/payroll?new=1", mod: "payroll" },
                    { label: "View Reports", href: "/reports", mod: "reports" },
                  ]
                    .filter((q) => can(q.mod, "view"))
                    .map((q) => (
                      <Link
                        key={q.href}
                        href={q.href}
                        onClick={() => setQuickOpen(false)}
                        className="block px-3.5 py-2 text-xs hover:bg-accent khmer-safe"
                      >
                        {tr(q.label)}
                      </Link>
                    ))}
                </div>
              )}
            </div>

            {/* Custom BranchSwitcher Popover */}
            <div ref={branchRef} className="relative hidden lg:block">
              <button
                type="button"
                onClick={() => setBranchOpen((v) => !v)}
                className="h-9 px-3 rounded-full border border-border bg-card text-xs font-medium inline-flex items-center gap-1.5 hover:bg-accent whitespace-nowrap shrink-0"
              >
                <Building2 className="h-3.5 w-3.5 text-primary" />
                <span className="px-1.5 py-0.5 rounded bg-accent text-primary text-[10px] font-mono font-bold">
                  {activeBranch ? activeBranch.code : "ALL"}
                </span>
                <span className="khmer-safe">{activeBranch ? activeBranch.name : tr("All Branches")}</span>
                <ChevronDown className="h-3.5 w-3.5 text-muted" />
              </button>
              {branchOpen && (
                <div role="listbox" className="absolute right-0 mt-1.5 w-60 rounded-xl border border-border bg-card shadow-xl py-1 z-50">
                  <button
                    type="button"
                    onClick={() => {
                      setActiveBranchId("ALL");
                      setBranchOpen(false);
                    }}
                    className="w-full px-3 py-2 text-xs text-left flex items-center justify-between hover:bg-accent"
                  >
                    <span className="khmer-safe">{tr("All Branches")}</span>
                    {activeBranchId === "ALL" && <Check className="h-3.5 w-3.5 text-primary" />}
                  </button>
                  {user.branches.map((b) => (
                    <button
                      key={b.id}
                      type="button"
                      onClick={() => {
                        setActiveBranchId(b.id);
                        setBranchOpen(false);
                      }}
                      className="w-full px-3 py-2 text-xs text-left flex items-center justify-between hover:bg-accent"
                    >
                      <span className="truncate">
                        <strong className="font-mono mr-1.5">{b.code}</strong>
                        {b.name}
                      </span>
                      {activeBranchId === b.id && <Check className="h-3.5 w-3.5 text-primary shrink-0" />}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Active Exchange Rate Pill */}
            <div className="hidden xl:inline-flex items-center h-9 px-2.5 rounded-lg border border-border bg-app text-[11px] font-semibold tabular-nums whitespace-nowrap shrink-0">
              1 USD = {user.exchange_rate_khr.toLocaleString()} KHR
            </div>

            {/* SVG Country Flag Language Dropdown */}
            <LanguageSwitcher />

            {/* Notifications Dropdown */}
            <div ref={notifRef} className="relative">
              <button
                type="button"
                onClick={() => setNotifOpen((v) => !v)}
                className="relative h-9 w-9 rounded-lg border border-border bg-card grid place-items-center hover:bg-accent shrink-0"
              >
                <Bell className="h-4 w-4" />
                {unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 h-4 min-w-4 px-1 rounded-full bg-danger text-white text-[10px] font-bold grid place-items-center">
                    {unreadCount}
                  </span>
                )}
              </button>
              {notifOpen && (
                <div className="absolute right-0 mt-1.5 w-80 rounded-xl border border-border bg-card shadow-xl overflow-hidden z-50">
                  <div className="px-3.5 py-2.5 border-b border-border flex items-center justify-between">
                    <span className="text-xs font-bold khmer-safe">{tr("Notifications")}</span>
                    <button
                      type="button"
                      onClick={async () => {
                        await apiFetch("/notifications/mark-all-read", { method: "POST" });
                        setNotifs((ns) => ns.map((n) => ({ ...n, is_read: true })));
                      }}
                      className="text-[11px] text-primary hover:underline khmer-safe"
                    >
                      {tr("Mark all read")}
                    </button>
                  </div>
                  <div className="max-h-72 overflow-y-auto divide-y divide-border">
                    {notifs.length === 0 ? (
                      <p className="p-4 text-xs text-muted text-center khmer-safe">{tr("All caught up")}</p>
                    ) : (
                      notifs.map((n) => (
                        <Link
                          key={n.id}
                          href={n.link || "/dashboard"}
                          onClick={() => setNotifOpen(false)}
                          className={`block px-3.5 py-2.5 text-xs hover:bg-accent/50 ${!n.is_read ? "bg-accent/30" : ""}`}
                        >
                          <div className="font-semibold">{n.title}</div>
                          <div className="text-[11px] text-muted line-clamp-2 mt-0.5">{n.body}</div>
                        </Link>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* User Menu */}
            <div ref={userRef} className="relative">
              <button
                type="button"
                onClick={() => setUserOpen((v) => !v)}
                className="h-9 px-2.5 rounded-lg border border-border bg-card inline-flex items-center gap-2 text-xs font-semibold hover:bg-accent shrink-0"
              >
                <span className="h-6 w-6 rounded-md bg-primary text-primary-fg grid place-items-center text-[10px] font-bold">
                  {initials}
                </span>
                <ChevronDown className="h-3.5 w-3.5 text-muted" />
              </button>
              {userOpen && (
                <div className="absolute right-0 mt-1.5 w-64 rounded-xl border border-border bg-card shadow-xl p-3 space-y-3 z-50 text-xs">
                  <div className="pb-2 border-b border-border">
                    <div className="font-bold">{user.full_name}</div>
                    <div className="text-[11px] text-muted">{user.email} · {user.role_code}</div>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-muted khmer-safe">{tr("Theme")}</span>
                    <div className="flex gap-1">
                      <button type="button" onClick={() => applyTheme(false)} className={`h-7 px-2 rounded-md border text-[11px] inline-flex items-center gap-1 ${!dark ? "border-primary text-primary" : "border-border"}`}>
                        <Sun className="h-3 w-3" /> {tr("Light")}
                      </button>
                      <button type="button" onClick={() => applyTheme(true)} className={`h-7 px-2 rounded-md border text-[11px] inline-flex items-center gap-1 ${dark ? "border-primary text-primary" : "border-border"}`}>
                        <Moon className="h-3 w-3" /> {tr("Dark")}
                      </button>
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-muted khmer-safe">{tr("Accent")}</span>
                    <div className="flex gap-1.5">
                      {[
                        { id: "blue", color: "#2563eb" },
                        { id: "emerald", color: "#059669" },
                        { id: "violet", color: "#7c3aed" },
                        { id: "amber", color: "#d97706" },
                      ].map((a) => (
                        <button
                          key={a.id}
                          type="button"
                          onClick={() => applyAccent(a.id)}
                          style={{ background: a.color }}
                          className={`h-5 w-5 rounded-full ${accent === a.id ? "ring-2 ring-offset-2 ring-current" : ""}`}
                        />
                      ))}
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-muted khmer-safe">{tr("Font Size")}</span>
                    <div className="flex gap-1">
                      {["sm", "md", "lg", "xl"].map((s) => (
                        <button
                          key={s}
                          type="button"
                          onClick={() => applyFontSize(s)}
                          className={`h-6 w-7 rounded border text-[10px] uppercase ${fontSize === s ? "border-primary bg-accent text-primary font-bold" : "border-border"}`}
                        >
                          {s}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="pt-2 border-t border-border space-y-1">
                    <button
                      type="button"
                      onClick={() => {
                        if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
                        else document.exitFullscreen?.();
                      }}
                      className="w-full h-8 px-2 rounded-lg flex items-center gap-2 hover:bg-accent"
                    >
                      <Maximize2 className="h-3.5 w-3.5" /> <span className="khmer-safe">{tr("Toggle Fullscreen")}</span>
                    </button>
                    <Link href="/account" onClick={() => setUserOpen(false)} className="w-full h-8 px-2 rounded-lg flex items-center gap-2 hover:bg-accent">
                      <UserCog className="h-3.5 w-3.5" /> <span className="khmer-safe">{tr("My Account & 2FA")}</span>
                    </Link>
                    <button
                      type="button"
                      onClick={async () => {
                        await signOut();
                        router.push("/login");
                      }}
                      className="w-full h-8 px-2 rounded-lg flex items-center gap-2 text-danger hover:bg-danger-soft"
                    >
                      <LogOut className="h-3.5 w-3.5" /> <span className="khmer-safe">{tr("Sign Out")}</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 p-5 sm:p-6 max-w-[1440px] w-full mx-auto">{children}</main>
      </div>

      {/* Ctrl+K Command Palette */}
      {searchOpen && (
        <div className="fixed inset-0 z-[150] bg-black/50 grid place-items-start justify-center pt-20 p-4" onClick={() => setSearchOpen(false)}>
          <div className="w-full max-w-md rounded-2xl border border-border bg-card shadow-2xl overflow-hidden" onClick={(e) => e.stopPropagation()}>
            <div className="px-4 py-3 border-b border-border flex items-center gap-2">
              <Search className="h-4 w-4 text-muted" />
              <input
                autoFocus
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={tr("Jump to workspace...")}
                className="w-full bg-transparent text-xs outline-none"
              />
            </div>
            <div className="max-h-72 overflow-y-auto py-1">
              {allNavItems
                .filter((i) => tr(i.label).toLowerCase().includes(searchQuery.toLowerCase()))
                .map((i) => (
                  <button
                    key={i.href}
                    type="button"
                    onClick={() => {
                      setSearchOpen(false);
                      setSearchQuery("");
                      router.push(i.href);
                    }}
                    className="w-full px-4 py-2.5 text-xs text-left flex items-center gap-2.5 hover:bg-accent"
                  >
                    <i.icon className="h-4 w-4 text-primary" />
                    <span className="khmer-safe">{tr(i.label)}</span>
                  </button>
                ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
