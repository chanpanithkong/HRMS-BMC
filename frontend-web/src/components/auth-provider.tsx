"use client";

import { createContext, useContext, useEffect, useState } from "react";
import { apiFetch, clearWebTokens, getWebToken } from "@/lib/api";

export interface WebUser {
  id: string;
  email: string;
  full_name: string;
  role_code: string;
  role_name: string;
  company_name: string;
  employee_id: string | null;
}

interface AuthCtx {
  user: WebUser | null;
  loading: boolean;
  refresh: () => Promise<void>;
  signOut: () => Promise<void>;
}

const Ctx = createContext<AuthCtx>({
  user: null,
  loading: true,
  refresh: async () => {},
  signOut: async () => {},
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<WebUser | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = async () => {
    const tok = getWebToken();
    if (!tok) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiFetch<WebUser>("/auth/me");
      setUser(me);
    } catch {
      clearWebTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  const signOut = async () => {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } catch {}
    clearWebTokens();
    setUser(null);
  };

  useEffect(() => {
    refresh();
  }, []);

  return <Ctx.Provider value={{ user, loading, refresh, signOut }}>{children}</Ctx.Provider>;
}

export const useWebAuth = () => useContext(Ctx);
