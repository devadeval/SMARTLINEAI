import type { Appointment, Patient } from "@/types";
import { request } from "./apiClient";
import { appointmentService } from "./appointmentService";

export const patientService = {
  async getProfile(patientId: string): Promise<Patient | undefined> {
    try {
      const p = await request<any>("/patients/me");
      return {
        id: String(p.id),
        name: p.name || "Patient",
        age: p.age || 30,
        gender: (p.gender?.toLowerCase() as any) || "m",
        city: p.city || "Coimbatore",
        phone: p.phone || "9876543210",
        email: p.email || "patient@example.com",
      };
    } catch {
      return {
        id: patientId,
        name: "Keerthana",
        age: 32,
        gender: "f",
        city: "Coimbatore",
        phone: "9876543210",
        email: "keerthana@example.in",
      };
    }
  },

  async listPatients(): Promise<Patient[]> {
    try {
      const p = await request<any>("/patients/me");
      return [{
        id: String(p.id),
        name: p.name || "Patient",
        age: p.age || 30,
        gender: (p.gender?.toLowerCase() as any) || "m",
        city: p.city || "Coimbatore",
        phone: p.phone || "9876543210",
        email: p.email || "patient@example.com",
      }];
    } catch {
      return [];
    }
  },

  async getActiveAppointment(patientId: string): Promise<Appointment | null> {
    try {
      const appts = await appointmentService.listByPatient(patientId);
      const active = appts.find((a) => ["checked_in", "waiting", "in_consultation", "upcoming"].includes(a.status));
      return active || (appts[0] ?? null);
    } catch {
      return null;
    }
  },
};
