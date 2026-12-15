"use client";

import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Check, ChevronDown, ChevronLeft, ChevronRight, Search, X } from "lucide-react";
import { tr } from "@/lib/i18n";

export function PageHeader({
  icon: Icon,
  title,
  subtitle,
  action,
}: {
  icon: React.ComponentType<{ className?: string }>;
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
      <div className="flex items-center gap-3 min-w-0">
        <div className="h-10 w-10 rounded-xl bg-accent text-primary grid place-items-center shrink-0">
          <Icon className="h-5 w-5" />
        </div>
        <div className="min-w-0">
          <h1 className="text-xl font-bold tracking-tight truncate khmer-safe">{tr(title)}</h1>
          {subtitle && <p className="text-xs text-muted truncate khmer-safe">{tr(subtitle)}</p>}
        </div>
      </div>
      {action && <div className="flex items-center gap-2 shrink-0 flex-wrap">{action}</div>}
    </div>
  );
}

export function StatCard({
  label,
  value,
  subvalue,
  footer,
  icon: Icon,
  accent = "primary",
}: {
  label: string;
  value: React.ReactNode;
  subvalue?: string;
  footer?: string;
  icon: React.ComponentType<{ className?: string }>;
  accent?: "primary" | "success" | "warning" | "danger" | "info";
}) {
  const accentMap = {
    primary: "bg-accent text-primary",
    success: "bg-success-soft text-success",
    warning: "bg-warning-soft text-warning",
    danger: "bg-danger-soft text-danger",
    info: "bg-info-soft text-info",
  };
  return (
    <div className="rounded-2xl border border-border bg-card p-4 flex flex-col justify-between gap-3 hover:border-primary/40 transition-colors">
      <div className="flex items-start justify-between gap-2">
        <span className="text-xs font-medium text-muted khmer-safe">{tr(label)}</span>
        <span className={`h-8 w-8 rounded-lg grid place-items-center shrink-0 ${accentMap[accent]}`}>
          <Icon className="h-4 w-4" />
        </span>
      </div>
      <div>
        <div className="text-2xl font-bold tracking-tight tabular-nums">{value}</div>
        {subvalue && <div className="text-[11px] text-muted tabular-nums mt-0.5 khmer-safe">{subvalue}</div>}
      </div>
      {footer && <div className="text-[11px] text-muted border-t border-border pt-2 khmer-safe">{tr(footer)}</div>}
    </div>
  );
}

export function Section({
  title,
  description,
  actions,
  flush = false,
  children,
}: {
  title: string;
  description?: string;
  actions?: React.ReactNode;
  flush?: boolean;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-2xl border border-border bg-card overflow-hidden">
      <div className="px-5 py-3.5 border-b border-border flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div className="min-w-0">
          <h2 className="text-sm font-bold truncate khmer-safe">{tr(title)}</h2>
          {description && <p className="text-xs text-muted truncate khmer-safe">{tr(description)}</p>}
        </div>
        {actions && <div className="flex items-center gap-2 shrink-0">{actions}</div>}
      </div>
      <div className={flush ? "" : "p-5"}>{children}</div>
    </section>
  );
}

export function Badge({
  children,
  tone = "info",
  dot = false,
}: {
  children: React.ReactNode;
  tone?: "success" | "warning" | "danger" | "info" | "neutral";
  dot?: boolean;
}) {
  const styles = {
    success: "border-success/25 bg-success-soft text-success",
    warning: "border-warning/30 bg-warning-soft text-warning",
    danger: "border-danger/25 bg-danger-soft text-danger",
    info: "border-info/25 bg-info-soft text-info",
    neutral: "border-border bg-app text-muted",
  }[tone];
  const label = typeof children === "string" ? tr(children) : children;
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full border text-[11px] font-semibold whitespace-nowrap ${styles}`}>
      {dot && <span className="h-1.5 w-1.5 rounded-full bg-current" />}
      <span className="khmer-safe">{label}</span>
    </span>
  );
}

export function Tooltip({ text, children }: { text: string; children: React.ReactNode }) {
  const [pos, setPos] = useState<{ top: number; left: number } | null>(null);
  const triggerRef = useRef<HTMLSpanElement>(null);

  const show = () => {
    const el = triggerRef.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    setPos({ top: r.top - 8, left: Math.min(Math.max(r.left + r.width / 2, 70), window.innerWidth - 70) });
  };

  return (
    <span
      ref={triggerRef}
      onMouseEnter={show}
      onMouseLeave={() => setPos(null)}
      className="inline-flex items-center"
    >
      {children}
      {pos && typeof document !== "undefined" &&
        createPortal(
          <div
            style={{ top: pos.top, left: pos.left, transform: "translate(-50%, -100%)" }}
            className="fixed z-[140] px-2.5 py-1 rounded-lg bg-slate-900 text-white text-[11px] font-medium shadow-lg pointer-events-none whitespace-nowrap"
          >
            {tr(text)}
          </div>,
          document.body
        )}
    </span>
  );
}

export interface SelectOption {
  value: string;
  label: string;
}

export function Select({
  value,
  onChange,
  options,
  placeholder = "Select...",
  searchable,
  compact = false,
  className = "",
}: {
  value: string;
  onChange: (val: string) => void;
  options: SelectOption[];
  placeholder?: string;
  searchable?: boolean;
  compact?: boolean;
  className?: string;
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [coords, setCoords] = useState<{ top: number; left: number; width: number }>({ top: 0, left: 0, width: 180 });
  const btnRef = useRef<HTMLButtonElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  const showSearch = searchable ?? options.length >= 8;
  const filtered = query
    ? options.filter((o) => tr(o.label).toLowerCase().includes(query.toLowerCase()))
    : options;
  const selected = options.find((o) => o.value === value);

  const openMenu = () => {
    const r = btnRef.current?.getBoundingClientRect();
    if (r) {
      setCoords({ top: r.bottom + 4, left: r.left, width: Math.max(r.width, 160) });
    }
    setOpen((v) => !v);
  };

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (!btnRef.current?.contains(e.target as Node) && !menuRef.current?.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onEsc, true);
    return () => {
      document.removeEventListener("mousedown", onDown);
      document.removeEventListener("keydown", onEsc, true);
    };
  }, [open]);

  return (
    <>
      <button
        ref={btnRef}
        type="button"
        onClick={openMenu}
        className={`inline-flex items-center justify-between gap-2 rounded-lg border border-border bg-card text-xs hover:bg-accent/50 transition-colors ${
          compact ? "h-8 px-2.5" : "h-9 px-3"
        } ${className}`}
      >
        <span className="truncate khmer-safe">{selected ? tr(selected.label) : tr(placeholder)}</span>
        <ChevronDown className="h-3.5 w-3.5 text-muted shrink-0" />
      </button>
      {open && typeof document !== "undefined" &&
        createPortal(
          <div
            ref={menuRef}
            style={{ top: coords.top, left: coords.left, width: coords.width }}
            className="fixed z-[130] rounded-xl border border-border bg-card shadow-xl overflow-hidden"
          >
            {showSearch && (
              <div className="p-2 border-b border-border flex items-center gap-1.5">
                <Search className="h-3.5 w-3.5 text-muted" />
                <input
                  autoFocus
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={tr("Search...")}
                  className="w-full bg-transparent text-xs outline-none"
                />
              </div>
            )}
            <div className="max-h-60 overflow-y-auto py-1">
              {filtered.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => {
                    onChange(opt.value);
                    setOpen(false);
                    setQuery("");
                  }}
                  className={`w-full px-3 py-1.5 text-xs text-left flex items-center justify-between hover:bg-accent ${
                    opt.value === value ? "text-primary font-semibold" : ""
                  }`}
                >
                  <span className="truncate khmer-safe">{tr(opt.label)}</span>
                  {opt.value === value && <Check className="h-3.5 w-3.5 shrink-0" />}
                </button>
              ))}
            </div>
          </div>,
          document.body
        )}
    </>
  );
}

export function Modal({
  open,
  onClose,
  title,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
}) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-[120] bg-black/50 grid place-items-center p-4">
      <div className="w-full max-w-lg rounded-2xl border border-border bg-card shadow-2xl overflow-hidden">
        <div className="px-5 py-4 border-b border-border flex items-center justify-between">
          <h3 className="font-bold text-sm khmer-safe">{tr(title)}</h3>
          <button type="button" onClick={onClose} className="h-7 w-7 rounded-lg hover:bg-accent grid place-items-center">
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="p-5 max-h-[75vh] overflow-y-auto">{children}</div>
      </div>
    </div>
  );
}

export function Th({ children, align = "left" }: { children: React.ReactNode; align?: "left" | "right" | "center" }) {
  const txt = typeof children === "string" ? tr(children) : children;
  const cls = align === "right" ? "text-right" : align === "center" ? "text-center" : "text-left";
  return (
    <th className={`px-4 py-2.5 text-[11px] font-semibold uppercase tracking-wider text-muted border-b border-border bg-app/50 whitespace-nowrap khmer-safe ${cls}`}>
      {txt}
    </th>
  );
}

export function PaginationBar({
  page,
  pageSize,
  total,
  onPageChange,
}: {
  page: number;
  pageSize: number;
  total: number;
  onPageChange: (p: number) => void;
}) {
  const pages = Math.max(Math.ceil(total / pageSize), 1);
  return (
    <div className="px-4 py-3 border-t border-border flex items-center justify-between text-xs text-muted">
      <span className="tabular-nums">
        {tr("Showing")} {total === 0 ? 0 : (page - 1) * pageSize + 1}–{Math.min(page * pageSize, total)} {tr("of")} {total}
      </span>
      <div className="flex items-center gap-1.5">
        <button
          type="button"
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
          className="h-8 w-8 rounded-lg border border-border grid place-items-center disabled:opacity-40 hover:bg-accent"
        >
          <ChevronLeft className="h-4 w-4" />
        </button>
        <span className="px-2 tabular-nums font-medium">{page} / {pages}</span>
        <button
          type="button"
          disabled={page >= pages}
          onClick={() => onPageChange(page + 1)}
          className="h-8 w-8 rounded-lg border border-border grid place-items-center disabled:opacity-40 hover:bg-accent"
        >
          <ChevronRight className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}
