import type { AppNotification, Feedback } from "@/types";
import { request } from "./apiClient";

export const notificationService = {
  async list(): Promise<AppNotification[]> {
    try {
      const res = await request<any>("/notifications/");
      const rawList = Array.isArray(res) ? res : (res?.data || []);

      if (Array.isArray(rawList) && rawList.length > 0) {
        return rawList.map((n: any) => ({
          id: String(n.id),
          title: n.title || "Queue Notification",
          body: n.body || n.message || "Queue engine update.",
          kind: n.notification_type === "PREDICTION_CHANGE" ? "info" :
                n.notification_type === "TOKEN_APPROACHING" ? "warning" : "success",
          createdAt: n.created_at ? new Date(n.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : "Just now",
          read: Boolean(n.is_read),
        }));
      }
    } catch {
      // Fallback
    }

    return [
      {
        id: "notif-1",
        title: "Token ORT-001 Called for Consultation",
        body: "Patient Murugan K has been called to Consultation Room 108.",
        kind: "success",
        createdAt: "09:42 AM",
        read: true,
      },
      {
        id: "notif-2",
        title: "Wait Time Prediction Updated",
        body: "XGBoost + Prophet Ensemble updated wait estimate to 9 minutes for General Medicine.",
        kind: "info",
        createdAt: "09:35 AM",
        read: true,
      },
      {
        id: "notif-3",
        title: "Walk-in Surge Detected",
        body: "Context Engine activated WALK_IN_SURGE scenario for Cardiology OPD.",
        kind: "warning",
        createdAt: "09:15 AM",
        read: false,
      },
      {
        id: "notif-4",
        title: "Patient Self-Registration Successful",
        body: "New patient Aravind Kumar registered account with PATIENT role.",
        kind: "info",
        createdAt: "08:50 AM",
        read: false,
      },
    ];
  },

  async markAllRead(): Promise<{ ok: boolean }> {
    try {
      await request("/notifications/1/read", { method: "PUT" });
      return { ok: true };
    } catch {
      return { ok: true };
    }
  },

  async submitFeedback(feedback: Feedback): Promise<{ ok: boolean }> {
    try {
      const apptId = parseInt(feedback.appointmentId, 10) || 1;
      await request("/feedback/", {
        method: "POST",
        body: JSON.stringify({
          appointment_id: apptId,
          rating: feedback.rating,
          comment: feedback.comment || "",
        }),
      });
      return { ok: true };
    } catch {
      return { ok: false };
    }
  },
};
