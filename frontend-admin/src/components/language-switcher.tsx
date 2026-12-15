"use client";

import { useEffect, useRef, useState } from "react";
import { ChevronDown } from "lucide-react";
import { getLocale, Locale, setLocale } from "@/lib/i18n";

function FlagIcon({ code }: { code: Locale }) {
  if (code === "km") {
    return (
      <svg viewBox="0 0 24 16" className="h-4 w-6 rounded-[2px] shrink-0 border border-border">
        <rect width="24" height="4" y="0" fill="#032EA1" />
        <rect width="24" height="8" y="4" fill="#E00025" />
        <rect width="24" height="4" y="12" fill="#032EA1" />
        <path d="M8 10.5h8v-1h-1.2V7.8l-1-.8v-.8l-1.8-1-1.8 1V7l-1 .8v1.7H8z" fill="#FFFFFF" />
      </svg>
    );
  }
  if (code === "zh") {
    return (
      <svg viewBox="0 0 24 16" className="h-4 w-6 rounded-[2px] shrink-0 border border-border">
        <rect width="24" height="16" fill="#DE2910" />
        <polygon points="4.5,2.5 5.2,4.6 7.4,4.6 5.6,5.9 6.3,8 4.5,6.7 2.7,8 3.4,5.9 1.6,4.6 3.8,4.6" fill="#FFDE00" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 24 16" className="h-4 w-6 rounded-[2px] shrink-0 border border-border">
      <rect width="24" height="16" fill="#012169" />
      <path d="M0 0l24 16M24 0L0 16" stroke="#FFFFFF" strokeWidth="2.8" />
      <path d="M0 0l24 16M24 0L0 16" stroke="#C8102E" strokeWidth="1.2" />
      <path d="M12 0v16M0 8h24" stroke="#FFFFFF" strokeWidth="4.4" />
      <path d="M12 0v16M0 8h24" stroke="#C8102E" strokeWidth="2.4" />
    </svg>
  );
}

const OPTIONS: { code: Locale; label: string }[] = [
  { code: "en", label: "EN" },
  { code: "km", label: "ខ្មែរ" },
  { code: "zh", label: "中文" },
];

export function LanguageSwitcher() {
  const [open, setOpen] = useState(false);
  const [loc, setLoc] = useState<Locale>("en");
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setLoc(getLocale());
    const onDoc = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", onDoc);
    document.addEventListener("keydown", onEsc);
    return () => {
      document.removeEventListener("mousedown", onDoc);
      document.removeEventListener("keydown", onEsc);
    };
  }, []);

  const current = OPTIONS.find((o) => o.code === loc) || OPTIONS[0];

  return (
    <div ref={ref} className="relative shrink-0">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="inline-flex items-center gap-1.5 h-9 px-2.5 rounded-lg border border-border bg-card text-xs font-medium whitespace-nowrap shrink-0 hover:bg-accent transition-colors"
      >
        <FlagIcon code={current.code} />
        <span className="khmer-safe">{current.label}</span>
        <ChevronDown className="h-3.5 w-3.5 text-muted" />
      </button>
      {open && (
        <div className="absolute right-0 mt-1.5 w-32 rounded-xl border border-border bg-card shadow-lg py-1 z-[120]">
          {OPTIONS.map((opt) => (
            <button
              key={opt.code}
              type="button"
              onClick={() => {
                setLocale(opt.code);
                setLoc(opt.code);
                setOpen(false);
              }}
              className={`w-full flex items-center gap-2 px-3 py-2 text-xs text-left hover:bg-accent ${
                opt.code === loc ? "font-semibold text-primary" : ""
              }`}
            >
              <FlagIcon code={opt.code} />
              <span className="khmer-safe">{opt.label}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
