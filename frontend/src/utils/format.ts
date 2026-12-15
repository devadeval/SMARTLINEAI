import type { AppointmentStatus, AppointmentType, QueueSpeed, RiskLevel } from "@/types";

export const statusLabels: Record<AppointmentStatus, string> = {
  upcoming: "Upcoming",
  checked_in: "Checked In",
  waiting: "Waiting",
  in_consultation: "In Consultation",
  completed: "Completed",
  cancelled: "Cancelled",
  no_show: "No-Show",
};

export type Tone = "neutral" | "info" | "success" | "warning" | "danger";

export const statusTone: Record<AppointmentStatus, Tone> = {
  upcoming: "info",
  checked_in: "info",
  waiting: "warning",
  in_consultation: "success",
  completed: "success",
  cancelled: "neutral",
  no_show: "danger",
};

export const appointmentTypeLabels: Record<AppointmentType, string> = {
  new: "New",
  follow_up: "Follow-up",
  emergency: "Emergency",
};

export const speedLabels: Record<QueueSpeed, string> = {
  fast: "Fast",
  normal: "Normal",
  slow: "Slow",
};

export const speedTone: Record<QueueSpeed, Tone> = {
  fast: "success",
  normal: "info",
  slow: "danger",
};

export const riskLabels: Record<RiskLevel, string> = {
  low: "Low",
  medium: "Medium",
  high: "High",
  very_high: "Very High",
};

export const riskTone: Record<RiskLevel, Tone> = {
  low: "success",
  medium: "warning",
  high: "danger",
  very_high: "danger",
};

export function greeting(date = new Date()) {
  const hour = date.getHours();
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
}

export function formatMinutes(value: number) {
  if (value < 60) return `${value} min`;
  const hours = Math.floor(value / 60);
  const rest = value % 60;
  return rest ? `${hours} hr ${rest} min` : `${hours} hr`;
}
