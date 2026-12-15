"use client";

import { createContext, useContext, useEffect, useState } from "react";
import { apiFetch, clearAdminTokens, getAdminToken } from "@/lib/api";

export interface AdminUser {
  id: string;
  email: string;
  username: string;
  full_name: string;
  company_id: string;
  company_name: string;
  branch_id: string | null;
  role_code: string;
  role_name: string;
  data_scope: string;
  is_staff: boolean;
  totp_enabled: boolean;
  exchange_rate_khr: number;
  permissions: Record<string, string[]>;
  branches: { id: string; code: string; name: string; name_km?: string; name_zh?: string }[];
}

interface AdminAuthCtx {
  user: AdminUser | null;
  loading: boolean;
  activeBranchId: string;
  setActiveBranchId: (id: string) => void;
  can: (module: string, action?: string) => boolean;
  refresh: () => Promise<void>;
  signOut: () => Promise<void>;
}

const ACTION_MAP: Record<string, string> = {
  view: "V",
  create: "C",
  update: "U",
  delete: "D",
  approve: "A",
  execute: "X",
  export: "E",
  manage: "M",
};

const Ctx = createContext<AdminAuthCtx>({
  user: null,
  loading: true,
  activeBranchId: "ALL",
  setActiveBranchId: () => {},
  can: () => false,
  refresh: async () => {},
  signOut: async () => {},
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AdminUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeBranchId, setActiveBranchId] = useState("ALL");

  const refresh = async () => {
    const tok = getAdminToken();
    if (!tok) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiFetch<AdminUser>("/auth/me");
      if (!me.is_staff) {
        clearAdminTokens();
        setUser(null);
      } else {
        setUser(me);
      }
    } catch {
      clearAdminTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  const signOut = async () => {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } catch {}
    clearAdminTokens();
    setUser(null);
  };

  const can = (module: string, action = "view") => {
    if (!user) return false;
    if (user.role_code === "OWNER") return true;
    const flag = ACTION_MAP[action.toLowerCase()] || action.toUpperCase();
    const list = user.permissions[module] || [];
    return list.includes(flag) || list.includes("M");
  };

  useEffect(() => {
    refresh();
  }, []);

  return (
    <Ctx.Provider value={{ user, loading, activeBranchId, setActiveBranchId, can, refresh, signOut }}>
      {children}
    </Ctx.Provider>
  );
}

export const useAdminAuth = () => useContext(Ctx);
