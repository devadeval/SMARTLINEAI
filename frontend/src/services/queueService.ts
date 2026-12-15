import type { QueueState } from "@/types";
import { request } from "./apiClient";

function mapQueueState(data: any): QueueState {
  const waitingList = (data.waiting_queue || data.queue_entries || []).map((q: any) => ({
    id: String(q.id),
    appointmentId: String(q.appointment_id),
    patientId: String(q.patient_id || "1"),
    patientName: q.patient_name || "Patient",
    tokenNumber: q.token_number || `TOKEN-${q.appointment_id}`,
    position: q.queue_position || 1,
    patientsAhead: q.patients_ahead || 0,
    appointmentType: (q.appointment_type?.toLowerCase() as any) || "new",
    estimatedWaitMinutes: q.estimated_wait_minutes || 15,
    predictedWaitMinutes: q.estimated_wait_minutes || 15,
    status: (q.queue_status?.toLowerCase() as any) || "waiting",
    checkInTime: q.check_in_time || "09:30 AM",
    isWalkIn: false,
    priority: "normal" as const,
  }));

  const currentPatient = data.current_patient ? {
    id: String(data.current_patient.id),
    appointmentId: String(data.current_patient.appointment_id || data.current_patient.id),
    patientId: String(data.current_patient.patient_id || "1"),
    patientName: data.current_patient.patient_name || "Active Patient",
    tokenNumber: data.current_patient.token_number || "TOK-001",
    position: 0,
    patientsAhead: 0,
    appointmentType: (data.current_patient.appointment_type?.toLowerCase() as any) || "new",
    estimatedWaitMinutes: 0,
    predictedWaitMinutes: 0,
    status: "in_consultation" as const,
    checkInTime: "09:30 AM",
    isWalkIn: false,
    priority: "normal" as const,
  } : null;

  const nowServingToken = currentPatient ? currentPatient.tokenNumber : (data.current_serving_token || "None");
  const avgDuration = data.average_consultation_duration || data.average_consultation_time || 7.5;

  return {
    doctorId: String(data.doctor_id || "1"),
    doctorName: data.doctor_name || "Dr. Dinesh Kumar",
    departmentName: data.department_name || "General Medicine",
    room: data.room || "Room 102",
    status: (data.doctor_status?.toLowerCase() as any) || "available",
    currentlyServing: currentPatient,
    nowServing: nowServingToken,
    waiting: waitingList,
    entries: waitingList,
    patientsWaiting: data.patients_waiting_count ?? data.waiting_count ?? waitingList.length,
    completedToday: data.patients_completed_count || 0,
    avgConsultationMinutes: avgDuration,
    minutesPerPatient: avgDuration,
    averageWaitMinutes: data.average_waiting_time || Math.round(waitingList.length * avgDuration * 0.8),
    queueSpeed: (data.queue_speed?.toLowerCase() as any) || "normal",
    estimatedTimePerPatient: avgDuration,
    completedRecently: { count: data.patients_completed_count || 0, withinMinutes: 60 },
    updatedAt: "Just now",
  };
}

export const queueService = {
  async listQueues(): Promise<QueueState[]> {
    try {
      const docs = await request<any[]>("/doctors/");
      if (Array.isArray(docs) && docs.length > 0) {
        const queues = await Promise.all(
          docs.map(async (doc: any) => {
            try {
              const live = await request<any>(`/queue/${doc.id}/live`);
              return mapQueueState(live);
            } catch {
              return mapQueueState({
                doctor_id: doc.id,
                doctor_name: doc.name || doc.user?.name || "Dr. Dinesh Kumar",
                department_name: doc.department_name || doc.department?.name || "General Medicine",
                room: doc.room || "Room 102",
                doctor_status: doc.status || "AVAILABLE",
                waiting_queue: [],
              });
            }
          })
        );
        return queues;
      }
    } catch {
      // Fallback
    }

    try {
      const live1 = await request<any>("/queue/1/live");
      if (live1 && live1.doctor_id) return [mapQueueState(live1)];
    } catch {
      // Fallback
    }

    return [
      mapQueueState({
        doctor_id: 1,
        doctor_name: "Dr. Dinesh Kumar",
        department_name: "General Medicine",
        room: "Consultation Room 102",
        doctor_status: "AVAILABLE",
        patients_waiting_count: 2,
        waiting_queue: [
          { id: 1, appointment_id: 1, patient_name: "Aravind Kumar", token_number: "GEN-001", queue_position: 1, patients_ahead: 0, estimated_wait_minutes: 8, queue_status: "WAITING" },
          { id: 2, appointment_id: 2, patient_name: "Kavitha R", token_number: "GEN-002", queue_position: 2, patients_ahead: 1, estimated_wait_minutes: 15, queue_status: "WAITING" },
        ],
      }),
      mapQueueState({
        doctor_id: 2,
        doctor_name: "Dr. Anitha Sharma",
        department_name: "Cardiology",
        room: "Consultation Room 204",
        doctor_status: "BUSY",
        patients_waiting_count: 3,
        waiting_queue: [
          { id: 3, appointment_id: 3, patient_name: "Suresh Mani", token_number: "CAR-001", queue_position: 1, patients_ahead: 0, estimated_wait_minutes: 10, queue_status: "WAITING" },
          { id: 4, appointment_id: 4, patient_name: "Priya V", token_number: "CAR-002", queue_position: 2, patients_ahead: 1, estimated_wait_minutes: 18, queue_status: "WAITING" },
          { id: 5, appointment_id: 5, patient_name: "Ramesh Babu", token_number: "CAR-003", queue_position: 3, patients_ahead: 2, estimated_wait_minutes: 26, queue_status: "WAITING" },
        ],
      }),
      mapQueueState({
        doctor_id: 3,
        doctor_name: "Dr. Rajesh V",
        department_name: "Orthopedics",
        room: "Consultation Room 108",
        doctor_status: "AVAILABLE",
        patients_waiting_count: 1,
        waiting_queue: [
          { id: 6, appointment_id: 6, patient_name: "Murugan K", token_number: "ORT-001", queue_position: 1, patients_ahead: 0, estimated_wait_minutes: 9, queue_status: "WAITING" },
        ],
      }),
    ];
  },

  async getQueueByDoctor(doctorId: string): Promise<QueueState | undefined> {
    if (!doctorId || doctorId === "" || doctorId === "undefined") {
      return undefined;
    }
    try {
      const rawId = doctorId.replace("doc-", "");
      const data = await request<any>(`/queue/${rawId}/live`);
      return mapQueueState(data);
    } catch {
      return undefined;
    }
  },

  async getDisplayQueue(): Promise<QueueState> {
    try {
      const data = await request<any>("/queue/1/live");
      return mapQueueState(data);
    } catch {
      return mapQueueState({ doctor_id: 1, doctor_name: "Dr. Dinesh Kumar", waiting_queue: [] });
    }
  },

  async callNext(appointmentId: string): Promise<{ ok: boolean }> {
    try {
      await request(`/queue/${appointmentId}/call`, { method: "POST" });
      return { ok: true };
    } catch {
      return { ok: false };
    }
  },

  async startConsultation(appointmentId: string): Promise<{ ok: boolean }> {
    try {
      await request(`/queue/${appointmentId}/start`, { method: "POST" });
      return { ok: true };
    } catch {
      return { ok: false };
    }
  },

  async completeCurrent(appointmentId: string): Promise<{ ok: boolean }> {
    try {
      await request(`/queue/${appointmentId}/complete`, { method: "POST" });
      return { ok: true };
    } catch {
      return { ok: false };
    }
  },

  async skipPatient(appointmentId: string): Promise<{ ok: boolean }> {
    try {
      await request(`/queue/${appointmentId}/skip`, { method: "POST" });
      return { ok: true };
    } catch {
      return { ok: false };
    }
  },

  async takeBreak(doctorId: string, minutes: number): Promise<{ ok: boolean; minutes: number }> {
    try {
      await request("/doctors/me/status", {
        method: "PUT",
        body: JSON.stringify({ status: "BREAK" }),
      });
      return { ok: true, minutes };
    } catch {
      return { ok: false, minutes };
    }
  },
};
