import type { Appointment, AppointmentType } from "@/types";
import { request } from "./apiClient";

export interface BookingDraft {
  departmentId: string;
  doctorId: string;
  date: string;
  timeSlot: string;
  appointmentType: AppointmentType;
}

function mapAppointment(a: any): Appointment {
  return {
    id: String(a.id),
    tokenNumber: a.token_number || `CAR-${a.id}`,
    patientId: String(a.patient_id || "1"),
    patientName: a.patient_name || "Patient",
    doctorId: String(a.doctor_id || "1"),
    doctorName: a.doctor_name || "Dr. Dinesh Kumar",
    departmentId: String(a.department_id || "1"),
    departmentName: a.department_name || "Cardiology",
    appointmentDate: a.appointment_date || new Date().toISOString().slice(0, 10),
    timeSlot: a.appointment_time || "10:00 AM",
    appointmentType: (a.appointment_type as AppointmentType) || "new",
    status: (a.status?.toLowerCase() as any) || "upcoming",
    checkInTime: a.check_in_time || null,
    consultationStartTime: a.consultation_start_time || null,
    consultationEndTime: a.consultation_end_time || null,
    waitingTimeActual: a.consultation_duration_minutes || null,
  };
}

export const appointmentService = {
  async listByPatient(patientId: string): Promise<Appointment[]> {
    try {
      const data = await request<any[]>("/appointments/");
      return data.map(mapAppointment);
    } catch {
      return [];
    }
  },

  async listByDoctor(doctorId: string): Promise<Appointment[]> {
    try {
      const data = await request<any[]>("/appointments/");
      return data.map(mapAppointment);
    } catch {
      return [];
    }
  },

  async listAll(): Promise<Appointment[]> {
    try {
      const data = await request<any[]>("/appointments/");
      return data.map(mapAppointment);
    } catch {
      return [];
    }
  },

  async get(appointmentId: string): Promise<Appointment | undefined> {
    try {
      const data = await request<any>(`/appointments/${appointmentId}`);
      return mapAppointment(data);
    } catch {
      return undefined;
    }
  },

  async book(draft: BookingDraft, patientId: string): Promise<Appointment> {
    const rawDocId = draft.doctorId.replace("doc-", "");
    const rawDeptId = draft.departmentId.replace("dept-", "");

    const res = await request<any>("/appointments/", {
      method: "POST",
      body: JSON.stringify({
        doctor_id: parseInt(rawDocId, 10) || 1,
        department_id: parseInt(rawDeptId, 10) || 1,
        appointment_date: draft.date,
        appointment_time: draft.timeSlot,
        appointment_type: draft.appointmentType.toUpperCase(),
        is_walk_in: false,
      }),
    });

    return mapAppointment(res.appointment || res);
  },

  async cancel(appointmentId: string): Promise<{ ok: boolean; message?: string }> {
    try {
      await request(`/appointments/${appointmentId}/cancel`, { method: "PUT" });
      return { ok: true };
    } catch (err: any) {
      return { ok: false, message: err.message || "Failed to cancel appointment" };
    }
  },
};
