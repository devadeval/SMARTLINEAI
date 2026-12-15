import type { AuthUser, Role } from "@/types";
import { request, setAuthToken, clearAuthToken } from "./apiClient";

const STORAGE_KEY = "smartline.auth";

export const authService = {
  async signIn(identifier: string, password: string, role: Role): Promise<AuthUser> {
    const res = await request<{
      token: string;
      user: {
        id: number;
        name: string;
        email: string;
        role: string;
        patient_info?: { id: number };
        doctor_info?: { id: number };
      };
    }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email: identifier, password }),
    });

    setAuthToken(res.token);

    const userRole: Role = (res.user.role.toLowerCase() as Role) || role;
    const linkedId = res.user.patient_info ? `pat-${res.user.patient_info.id}` :
                     res.user.doctor_info ? `doc-${res.user.doctor_info.id}` :
                     `usr-${res.user.id}`;

    const authUser: AuthUser = {
      id: String(res.user.id),
      name: res.user.name,
      role: userRole,
      email: res.user.email,
      linkedId: linkedId,
    };

    authService.persist(authUser);
    return authUser;
  },

  async registerPatient(data: {
    name: string;
    email: string;
    phone: string;
    password: string;
    age?: number;
    gender?: string;
    city?: string;
  }): Promise<{ user: AuthUser; token: string }> {
    const res = await request<{
      token: string;
      user: {
        id: number;
        name: string;
        email: string;
        phone: string;
        role: string;
        patient_info?: { id: number };
      };
    }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({
        name: data.name,
        email: data.email,
        phone: data.phone,
        password: data.password,
        role: "PATIENT",
        age: data.age || 30,
        gender: data.gender || "M",
        city: data.city || "Coimbatore"
      }),
    });

    const linkedId = res.user.patient_info ? `pat-${res.user.patient_info.id}` : `usr-${res.user.id}`;
    const authUser: AuthUser = {
      id: String(res.user.id),
      name: res.user.name,
      role: "patient",
      email: res.user.email,
      linkedId: linkedId,
    };

    return { user: authUser, token: res.token };
  },

  async signUp(name: string, identifier: string, role: Role, password = "Password@123"): Promise<AuthUser> {
    const res = await request<{
      token: string;
      user: {
        id: number;
        name: string;
        email: string;
        role: string;
      };
    }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({
        name,
        email: identifier,
        phone: "9876543210",
        password,
        role: role.toUpperCase(),
        age: 30,
        gender: "M",
        city: "Coimbatore"
      }),
    });

    setAuthToken(res.token);

    const authUser: AuthUser = {
      id: String(res.user.id),
      name: res.user.name,
      role: role,
      email: res.user.email,
      linkedId: `usr-${res.user.id}`,
    };

    authService.persist(authUser);
    return authUser;
  },

  async requestPasswordReset(identifier: string): Promise<{ sent: boolean }> {
    return { sent: Boolean(identifier) };
  },

  persist(user: AuthUser) {
    if (typeof window === "undefined") return;
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
  },

  current(): AuthUser | null {
    if (typeof window === "undefined") return null;
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    try {
      return JSON.parse(raw) as AuthUser;
    } catch {
      return null;
    }
  },

  signOut() {
    clearAuthToken();
    if (typeof window === "undefined") return;
    window.localStorage.removeItem(STORAGE_KEY);
  },
};
