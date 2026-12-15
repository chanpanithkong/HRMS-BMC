"use client";

import kmDict from "./locales/km.json";
import zhDict from "./locales/zh.json";

export type Locale = "en" | "km" | "zh";

const DICTS: Record<Locale, Record<string, string>> = {
  en: {},
  km: kmDict as Record<string, string>,
  zh: zhDict as Record<string, string>,
};

export function getLocale(): Locale {
  if (typeof window === "undefined") return "en";
  const saved = window.localStorage.getItem("hpms_admin_locale");
  if (saved === "km" || saved === "zh" || saved === "en") return saved;
  return "en";
}

export function setLocale(loc: Locale): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem("hpms_admin_locale", loc);
  document.cookie = `hpms_admin_locale=${loc}; path=/; max-age=31536000`;
  document.documentElement.lang = loc;
  window.dispatchEvent(new Event("hpms-admin-locale-change"));
}

export function tr(key: string, locale?: Locale): string {
  const loc = locale || getLocale();
  if (loc === "en") return key;
  return DICTS[loc]?.[key] || key;
}

export function formatUSD(val: number | string | null | undefined): string {
  if (val === null || val === undefined) return "—";
  const n = Number(val);
  if (Number.isNaN(n)) return "—";
  return `$${n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

export function formatKHR(usdVal: number | null | undefined, rate = 4100): string {
  if (usdVal === null || usdVal === undefined) return "—";
  return `៛${Math.round(usdVal * rate).toLocaleString("en-US")}`;
}
