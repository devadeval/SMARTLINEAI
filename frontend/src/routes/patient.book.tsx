import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { Check, ChevronLeft } from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui-kit/Button";
import { Card, CardBody } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { cn } from "@/lib/utils";
import { appointmentService } from "@/services/appointmentService";
import { doctorService } from "@/services/doctorService";
import type { AppointmentType } from "@/types";
import { appointmentTypeLabels } from "@/utils/format";

export const Route = createFileRoute("/patient/book")({
  head: () => ({
    meta: [
      { title: "Book an appointment — SmartLine AI" },
      { name: "description", content: "Choose a department, doctor, date and slot, and get your OPD token with an initial wait estimate." },
      { property: "og:title", content: "Book an appointment — SmartLine AI" },
      { property: "og:description", content: "Six simple steps to an OPD token with a predicted waiting time." },
    ],
  }),
  component: BookAppointment,
});

const stepLabels = ["Department", "Doctor", "Date", "Time", "Type", "Confirm"];

function nextDates(count = 6) {
  return Array.from({ length: count }).map((_, index) => {
    const date = new Date();
    date.setDate(date.getDate() + index);
    const yyyy = date.getFullYear();
    const mm = String(date.getMonth() + 1).padStart(2, "0");
    const dd = String(date.getDate()).padStart(2, "0");
    return {
      value: `${yyyy}-${mm}-${dd}`,
      weekday: date.toLocaleDateString("en-IN", { weekday: "short" }),
      day: date.getDate(),
      month: date.toLocaleDateString("en-IN", { month: "short" }),
    };
  });
}

function BookAppointment() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [departmentId, setDepartmentId] = useState("");
  const [doctorId, setDoctorId] = useState("");
  const [date, setDate] = useState("");
  const [timeSlot, setTimeSlot] = useState("");
  const [type, setType] = useState<AppointmentType>("new");
  const [submitting, setSubmitting] = useState(false);

  const departments = useAsync(() => doctorService.listDepartments());
  const doctors = useAsync(() => doctorService.listDoctors(departmentId || undefined), [departmentId]);
  const slots = useAsync(() => doctorService.getAvailableSlots(doctorId, date), [doctorId, date]);
  const dates = nextDates();

  useEffect(() => {
    setDoctorId("");
  }, [departmentId]);

  const doctor = doctors.data?.find((d) => d.id === doctorId);
  const department = departments.data?.find((d) => d.id === departmentId);

  async function confirm() {
    setSubmitting(true);
    try {
      await appointmentService.book({ departmentId, doctorId, date, timeSlot, appointmentType: type }, user?.linkedId ?? "");
      toast.success("Appointment confirmed. Your token is ready.");
      navigate({ to: "/patient/token" });
    } catch {
      toast.error("We couldn't confirm your appointment. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  const canContinue = [
    Boolean(departmentId),
    Boolean(doctorId),
    Boolean(date),
    Boolean(timeSlot),
    Boolean(type),
    true,
  ][step];

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Book an appointment</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Step {step + 1} of {stepLabels.length} · {stepLabels[step]}
        </p>
      </header>

      <ol className="flex flex-wrap items-center gap-x-2 gap-y-2 text-xs">
        {stepLabels.map((label, index) => (
          <li key={label} className="flex items-center gap-2">
            <span
              className={cn(
                "num grid size-6 place-items-center rounded-full font-semibold",
                index < step
                  ? "bg-success text-success-foreground"
                  : index === step
                    ? "bg-primary text-primary-foreground"
                    : "bg-muted text-muted-foreground",
              )}
            >
              {index < step ? <Check className="size-3.5" aria-hidden /> : index + 1}
            </span>
            <span className={index === step ? "font-semibold text-foreground" : "text-muted-foreground"}>
              {label}
            </span>
          </li>
        ))}
      </ol>

      <Card>
        <CardBody className="space-y-4">
          {step === 0 &&
            (departments.loading ? (
              <SkeletonRows rows={3} />
            ) : (
              <div className="grid gap-3 sm:grid-cols-2">
                {departments.data?.map((item) => (
                  <Option
                    key={item.id}
                    selected={departmentId === item.id}
                    onClick={() => setDepartmentId(item.id)}
                    title={item.name}
                    subtitle={item.nameTa}
                    meta={
                      item.averageConsultationMinutes
                        ? `~${item.averageConsultationMinutes} min per consultation`
                        : "Consultation time unavailable"
                    }
                    tamil
                  />
                ))}
              </div>
            ))}

          {step === 1 &&
            (doctors.loading ? (
              <SkeletonRows rows={3} />
            ) : (
              <div className="grid gap-3 sm:grid-cols-2">
                {doctors.data?.map((item) => (
                  <Option
                    key={item.id}
                    selected={doctorId === item.id}
                    onClick={() => setDoctorId(item.id)}
                    title={item.name}
                    subtitle={item.qualification}
                    meta={
                      item.avgConsultationMinutes
                        ? `${item.room || 'OPD'} · avg ${item.avgConsultationMinutes} min`
                        : "Consultation time unavailable"
                    }
                  />
                ))}
              </div>
            ))}

          {step === 2 && (
            <div className="grid grid-cols-3 gap-3 sm:grid-cols-6">
              {dates.map((item) => (
                <button
                  key={item.value}
                  type="button"
                  onClick={() => setDate(item.value)}
                  aria-pressed={date === item.value}
                  className={cn(
                    "rounded-xl border px-2 py-3 text-center transition-colors",
                    date === item.value
                      ? "border-primary bg-primary-soft"
                      : "border-border bg-surface hover:bg-muted",
                  )}
                >
                  <span className="block text-xs text-muted-foreground">{item.weekday}</span>
                  <span className="num block text-lg font-bold text-foreground">{item.day}</span>
                  <span className="block text-xs text-muted-foreground">{item.month}</span>
                </button>
              ))}
            </div>
          )}

          {step === 3 &&
            (slots.loading ? (
              <SkeletonRows rows={2} />
            ) : (
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                {slots.data?.map((slot) => (
                  <button
                    key={slot}
                    type="button"
                    onClick={() => setTimeSlot(slot)}
                    aria-pressed={timeSlot === slot}
                    className={cn(
                      "num min-h-11 rounded-xl border px-3 text-sm font-semibold transition-colors",
                      timeSlot === slot
                        ? "border-primary bg-primary-soft text-primary"
                        : "border-border bg-surface text-foreground hover:bg-muted",
                    )}
                  >
                    {slot}
                  </button>
                ))}
              </div>
            ))}

          {step === 4 && (
            <div className="grid gap-3 sm:grid-cols-3">
              {(["new", "follow_up", "emergency"] as AppointmentType[]).map((item) => (
                <Option
                  key={item}
                  selected={type === item}
                  onClick={() => setType(item)}
                  title={appointmentTypeLabels[item]}
                  subtitle={
                    item === "emergency"
                      ? "Triaged by hospital staff"
                      : item === "follow_up"
                        ? "Reviewing an earlier visit"
                        : "First visit for this concern"
                  }
                />
              ))}
            </div>
          )}

          {step === 5 && (
            <dl className="divide-y divide-border">
              <Summary label="Department" value={department?.name ?? "—"} />
              <Summary label="Doctor" value={doctor?.name ?? "—"} />
              <Summary label="Date" value={date} />
              <Summary label="Time" value={timeSlot} />
              <Summary label="Appointment type" value={appointmentTypeLabels[type]} />
              <Summary label="Token" value="Assigned at confirmation" />
              <Summary
                label="Estimated initial wait"
                value={doctor ? `~${Math.round(doctor.avgConsultationMinutes * 3)} min` : "—"}
              />
            </dl>
          )}
        </CardBody>
      </Card>

      <div className="flex flex-col gap-3 sm:flex-row sm:justify-between">
        <Button
          variant="outline"
          onClick={() => setStep((s) => Math.max(0, s - 1))}
          disabled={step === 0}
        >
          <ChevronLeft aria-hidden />
          Back
        </Button>
        {step === stepLabels.length - 1 ? (
          <Button size="lg" onClick={confirm} disabled={submitting}>
            {submitting ? "Confirming…" : "Confirm Appointment"}
          </Button>
        ) : (
          <Button size="lg" onClick={() => setStep((s) => s + 1)} disabled={!canContinue}>
            Continue
          </Button>
        )}
      </div>
    </div>
  );
}

function Option({
  title,
  subtitle,
  meta,
  selected,
  onClick,
  tamil,
}: {
  title: string;
  subtitle?: string;
  meta?: string;
  selected: boolean;
  onClick: () => void;
  tamil?: boolean;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={selected}
      className={cn(
        "rounded-xl border px-4 py-3 text-left transition-colors",
        selected ? "border-primary bg-primary-soft" : "border-border bg-surface hover:bg-muted",
      )}
    >
      <span className="block text-sm font-semibold text-foreground">{title}</span>
      {subtitle ? (
        <span className={cn("mt-0.5 block text-xs text-muted-foreground", tamil && "ta")}>{subtitle}</span>
      ) : null}
      {meta ? <span className="mt-1 block text-xs text-muted-foreground">{meta}</span> : null}
    </button>
  );
}

function Summary({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 py-2.5">
      <dt className="text-sm text-muted-foreground">{label}</dt>
      <dd className="text-right text-sm font-semibold text-foreground">{value}</dd>
    </div>
  );
}
