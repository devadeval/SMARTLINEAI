// Domain types for SmartLine AI. Shaped to match the future Flask REST API
// payloads so mock data can be swapped for live responses without UI changes.

export type Role = "patient" | "doctor" | "admin";

export type QueueSpeed = "fast" | "normal" | "slow";

export type RiskLevel = "low" | "medium" | "high" | "very_high";

export type AppointmentStatus =
  | "upcoming"
  | "checked_in"
  | "waiting"
  | "in_consultation"
  | "completed"
  | "cancelled"
  | "no_show";

export type AppointmentType = "new" | "follow_up" | "emergency";

export type DoctorStatus = "available" | "consulting" | "break" | "offline";

export interface Department {
  id: string;
  name: string;
  nameTa: string;
  code: string;
  averageConsultationMinutes: number;
}

export interface Patient {
  id: string;
  name: string;
  age: number;
  gender: "male" | "female" | "other";
  phone: string;
  city: string;
  email?: string;
}

export interface Doctor {
  id: string;
  name: string;
  departmentId: string;
  departmentName: string;
  qualification: string;
  room: string;
  status: DoctorStatus;
  avgConsultationMinutes: number;
  lifetimeAvgMinutes: number;
  todayAvgMinutes: number;
  clearanceRatePct: number;
  idleMinutes: number;
  noShowRatePct: number;
  satisfaction: number;
  slots: string[];
}

export interface Appointment {
  id: string;
  patientId: string;
  patientName: string;
  doctorId: string;
  doctorName: string;
  departmentId: string;
  departmentName: string;
  appointmentDate: string; // DD/MM/YYYY
  timeSlot: string; // e.g. "10:45 AM"
  tokenNumber: string; // e.g. "C-024"
  appointmentType: AppointmentType;
  status: AppointmentStatus;
  checkInTime: string | null;
  consultationStartTime: string | null;
  consultationEndTime: string | null;
  waitingTimeActual: number | null;
  patientsAhead: number;
  noShowRisk: RiskLevel;
  noShowProbability: number;
  isWalkIn: boolean;
  isReassigned: boolean;
}

export interface Prediction {
  appointmentId: string;
  xgboostPrediction: number;
  prophetPrediction: number;
  lstmPrediction: number;
  contextAdjustment: number;
  finalPrediction: number;
  rangeLow: number;
  rangeHigh: number;
  confidenceScore: number;
  algorithmWeights: { xgboost: number; prophet: number; lstm: number };
  scenarioDetected: string;
  actualWaitTime: number | null;
  accuracy: number | null;
  createdAt: string;
}

export interface QueueEntry {
  tokenNumber: string;
  patientName: string;
  appointmentType: AppointmentType;
  estimatedWaitMinutes: number;
  status: AppointmentStatus;
}

export interface QueueState {
  doctorId: string;
  doctorName: string;
  departmentName: string;
  room: string;
  nowServing: string;
  queueSpeed: QueueSpeed;
  minutesPerPatient: number;
  averageWaitMinutes: number;
  patientsWaiting: number;
  completedRecently: { count: number; withinMinutes: number };
  updatedAt: string;
  entries: QueueEntry[];
}

export interface AppNotification {
  id: string;
  title: string;
  body: string;
  kind: "info" | "success" | "warning" | "danger";
  createdAt: string;
  read: boolean;
}

export interface Feedback {
  appointmentId: string;
  rating: number;
  comment?: string;
}

export interface AuthUser {
  id: string;
  name: string;
  role: Role;
  email: string;
  linkedId: string; // patientId or doctorId
}

export interface KpiPoint {
  label: string;
  value: number;
}

export interface DepartmentLoad {
  department: string;
  waiting: number;
  averageWait: number;
  speed: QueueSpeed;
}

export interface BottleneckAlert {
  id: string;
  department: string;
  averageWaitMinutes: number;
  severity: "warning" | "danger";
  suggestedAction: string;
}

export interface NoShowRow {
  appointmentId: string;
  patientName: string;
  tokenNumber: string;
  doctorName: string;
  appointmentTime: string;
  minutesLate: number;
  probability: number;
  risk: RiskLevel;
}
