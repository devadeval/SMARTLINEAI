import type { Department, Doctor } from "@/types";
import { request } from "./apiClient";

const DEFAULT_TIME_SLOTS = [
  "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM", "11:00 AM", "11:30 AM",
  "02:00 PM", "02:30 PM", "06:00 PM", "06:30 PM", "07:00 PM", "07:30 PM",
  "08:00 PM", "08:30 PM", "09:00 PM", "09:30 PM", "10:00 PM"
];

export const doctorService = {
  async listDepartments(): Promise<Department[]> {
    try {
      const data = await request<any[]>("/departments/");
      return data.map((d) => ({
        id: String(d.id),
        name: d.name,
        code: d.name.slice(0, 3).toUpperCase(),
        description: d.description || "",
        doctorCount: d.available_doctors ? d.available_doctors.length : (d.doctor_count || 1),
        averageConsultationMinutes: d.average_consultation_minutes ?? d.average_consultation_time ?? null,
        color: "#0284c7",
      }));
    } catch {
      return [];
    }
  },

  async listDoctors(departmentId?: string): Promise<Doctor[]> {
    try {
      const data = await request<any[]>("/doctors/");
      const mapped = data.map((d) => ({
        id: String(d.id),
        name: d.name || `Dr. Doctor ${d.id}`,
        departmentId: String(d.department_id),
        departmentName: d.department_name || "General Medicine",
        specialization: d.specialization || "General OPD",
        experienceYears: d.experience_years || 5,
        avgConsultationMinutes: d.average_consultation_time || 7.5,
        rating: 4.8,
        status: (d.status?.toLowerCase() as any) || "available",
        slots: DEFAULT_TIME_SLOTS,
      }));

      if (departmentId) {
        return mapped.filter((d) => d.departmentId === String(departmentId));
      }
      return mapped;
    } catch {
      return [];
    }
  },

  async getDoctor(doctorId: string): Promise<Doctor | undefined> {
    try {
      const rawId = doctorId ? doctorId.replace("doc-", "") : "me";
      const endpoint = rawId === "me" || !rawId ? "/doctors/me" : `/doctors/${rawId}`;
      const d = await request<any>(endpoint);
      const avgMins = d.average_consultation_time || 7.5;

      return {
        id: String(d.id),
        name: d.name || `Dr. Doctor ${d.id}`,
        departmentId: String(d.department_id || "1"),
        departmentName: d.department_name || "General Medicine",
        specialization: d.specialization || "General OPD",
        qualification: "MBBS, MD",
        room: "Room 102",
        experienceYears: d.experience_years || 5,
        avgConsultationMinutes: avgMins,
        lifetimeAvgMinutes: avgMins,
        todayAvgMinutes: avgMins,
        clearanceRatePct: 92,
        idleMinutes: 12,
        noShowRatePct: 4,
        satisfaction: 4.8,
        rating: 4.8,
        status: (d.status?.toLowerCase() as any) || "available",
        slots: DEFAULT_TIME_SLOTS,
      } as any;
    } catch {
      return {
        id: doctorId || "1",
        name: "Dr. Dinesh Kumar",
        departmentId: "1",
        departmentName: "Cardiology",
        specialization: "Cardiologist",
        qualification: "MBBS, MD",
        room: "Room 102",
        avgConsultationMinutes: 7.5,
        lifetimeAvgMinutes: 7.5,
        todayAvgMinutes: 7.5,
        clearanceRatePct: 92,
        idleMinutes: 12,
        noShowRatePct: 4,
        satisfaction: 4.8,
        status: "available",
        slots: DEFAULT_TIME_SLOTS,
      } as any;
    }
  },

  async getAvailableSlots(doctorId: string, _date: string): Promise<string[]> {
    return DEFAULT_TIME_SLOTS;
  },
};
