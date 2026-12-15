import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { authService } from "@/services/authService";
import type { AuthUser, Role } from "@/types";

interface AuthContextValue {
  user: AuthUser | null;
  ready: boolean;
  signIn: (identifier: string, password: string, role: Role) => Promise<AuthUser>;
  signUp: (name: string, identifier: string, role: Role) => Promise<AuthUser>;
  signOut: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    setUser(authService.current());
    setReady(true);
  }, []);

  const signIn = useCallback(async (identifier: string, password: string, role: Role) => {
    const next = await authService.signIn(identifier, password, role);
    setUser(next);
    return next;
  }, []);

  const signUp = useCallback(async (name: string, identifier: string, role: Role) => {
    const next = await authService.signUp(name, identifier, role);
    setUser(next);
    return next;
  }, []);

  const signOut = useCallback(() => {
    authService.signOut();
    setUser(null);
  }, []);

  const value = useMemo(() => ({ user, ready, signIn, signUp, signOut }), [user, ready, signIn, signUp, signOut]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}

export const roleHome: Record<Role, string> = {
  patient: "/patient",
  doctor: "/doctor",
  admin: "/admin",
};
