import { createFileRoute, Link } from "@tanstack/react-router";
import { CalendarDays, AlertTriangle } from "lucide-react";
import { useMemo, useState } from "react";
import { AppointmentStatusBadge } from "@/components/common/StatusBadges";
import { Button } from "@/components/ui-kit/Button";
import { Card } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { appointmentService } from "@/services/appointmentService";
import { cn } from "@/lib/utils";
import { appointmentTypeLabels } from "@/utils/format";
import type { AppointmentStatus, Appointment } from "@/types";

export const Route = createFileRoute("/patient/appointments")({
  head: () => ({
    meta: [
      { title: "My appointments — SmartLine AI" },
      { name: "description", content: "Your OPD appointment and queue history: tokens, times, departments and queue status." },
      { property: "og:title", content: "My appointments — SmartLine AI" },
      { property: "og:description", content: "Queue history for your OPD visits. No medical records are stored." },
    ],
  }),
  component: MyAppointments,
});

const filters: { label: string; statuses: AppointmentStatus[] | null }[] = [
  { label: "All", statuses: null },
  { label: "Active", statuses: ["upcoming", "checked_in", "waiting", "in_consultation"] },
  { label: "Completed", statuses: ["completed"] },
  { label: "Missed", statuses: ["cancelled", "no_show"] },
];

function isCancellationEligible(a: Appointment): boolean {
  if (["in_consultation", "completed", "cancelled", "no_show"].includes(a.status)) {
    return false;
  }
  
  try {
    const dateTime = new Date(`${a.appointmentDate} ${a.timeSlot}`);
    if (isNaN(dateTime.getTime())) return false;
    const now = new Date();
    const diffMins = (dateTime.getTime() - now.getTime()) / 1000 / 60;
    return diffMins >= 30;
  } catch {
    return false;
  }
}

function MyAppointments() {
  const { user } = useAuth();
  const { data, loading, error, reload } = useAsync(
    () => appointmentService.listByPatient(user?.linkedId ?? ""),
    [user?.linkedId],
  );
  const [filter, setFilter] = useState(0);
  const [cancellingId, setCancellingId] = useState<string | null>(null);
  const [isCancelling, setIsCancelling] = useState(false);

  const rows = useMemo(() => {
    const statuses = filters[filter]?.statuses;
    const list = data ?? [];
    return statuses ? list.filter((a) => statuses.includes(a.status)) : list;
  }, [data, filter]);

  const handleCancel = async () => {
    if (!cancellingId) return;
    setIsCancelling(true);
    const res = await appointmentService.cancel(cancellingId);
    setIsCancelling(false);
    if (res.ok) {
      alert("Appointment cancelled successfully.");
      setCancellingId(null);
      reload();
    } else {
      alert(res.message || "Cancellation failed.");
      setCancellingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">My appointments</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Queue history only — SmartLine AI does not store prescriptions, diagnoses or reports.
        </p>
      </header>

      <div className="flex flex-wrap gap-2">
        {filters.map((item, index) => (
          <button
            key={item.label}
            type="button"
            onClick={() => setFilter(index)}
            aria-pressed={filter === index}
            className={cn(
              "min-h-11 rounded-xl border px-4 text-sm font-medium transition-colors",
              filter === index
                ? "border-primary bg-primary-soft text-primary"
                : "border-border bg-surface text-muted-foreground hover:text-foreground",
            )}
          >
            {item.label}
          </button>
        ))}
      </div>

      {loading ? (
        <SkeletonRows rows={4} />
      ) : error ? (
        <ErrorState
          title="Your appointments could not be loaded."
          description="Please try again in a moment."
          onRetry={reload}
        />
      ) : rows.length === 0 ? (
        <EmptyState
          icon={CalendarDays}
          title="No appointments here yet"
          description="Appointments you book will appear in this list with their token and queue status."
          action={
            <Button asChild>
              <Link to="/patient/book">Book an appointment</Link>
            </Button>
          }
        />
      ) : (
        <>
          <div className="hidden overflow-hidden rounded-2xl border border-border bg-card md:block">
            <table className="w-full text-sm">
              <thead className="bg-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
                <tr>
                  <th className="px-4 py-3 font-semibold">Appointment</th>
                  <th className="px-4 py-3 font-semibold">Doctor</th>
                  <th className="px-4 py-3 font-semibold">Date &amp; time</th>
                  <th className="px-4 py-3 font-semibold">Status</th>
                  <th className="px-4 py-3 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {rows.map((row) => {
                  const eligible = isCancellationEligible(row);
                  return (
                    <tr key={row.id}>
                      <td className="px-4 py-3">
                        <div className="font-medium text-foreground">Token {row.tokenNumber}</div>
                        <div className="text-muted-foreground">{row.departmentName}</div>
                      </td>
                      <td className="px-4 py-3 text-muted-foreground">{row.doctorName}</td>
                      <td className="num px-4 py-3 text-muted-foreground">
                        {row.appointmentDate} <br /> {row.timeSlot}
                      </td>
                      <td className="px-4 py-3">
                        <AppointmentStatusBadge status={row.status} />
                      </td>
                      <td className="px-4 py-3 text-right">
                        {eligible ? (
                          <Button 
                            variant="secondary" 
                            tone="danger" 
                            size="sm" 
                            onClick={() => setCancellingId(row.id)}
                          >
                            Cancel Appointment
                          </Button>
                        ) : row.status === "upcoming" || row.status === "waiting" || row.status === "checked_in" ? (
                          <span className="text-xs text-muted-foreground">
                            Cancellation is no longer available for this appointment.
                          </span>
                        ) : null}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="space-y-3 md:hidden">
            {rows.map((row) => {
              const eligible = isCancellationEligible(row);
              return (
                <Card key={row.id} className="p-4">
                  <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-foreground">{row.doctorName}</p>
                      <p className="truncate text-xs text-muted-foreground">{row.departmentName}</p>
                    </div>
                    <AppointmentStatusBadge status={row.status} />
                  </div>
                  <p className="num mt-3 text-sm text-muted-foreground">
                    {row.appointmentDate} · {row.timeSlot} · Token{" "}
                    <span className="font-semibold text-foreground">{row.tokenNumber}</span>
                  </p>
                  
                  {eligible ? (
                    <div className="mt-4 pt-3 border-t border-border">
                      <Button 
                        variant="secondary" 
                        tone="danger" 
                        className="w-full"
                        onClick={() => setCancellingId(row.id)}
                      >
                        Cancel Appointment
                      </Button>
                    </div>
                  ) : row.status === "upcoming" || row.status === "waiting" || row.status === "checked_in" ? (
                    <p className="mt-3 text-xs text-muted-foreground bg-muted p-2 rounded text-center">
                      Cancellation is no longer available for this appointment.
                    </p>
                  ) : null}
                </Card>
              );
            })}
          </div>
        </>
      )}

      {cancellingId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 p-4 backdrop-blur-sm">
          <div className="w-full max-w-sm rounded-2xl border border-border bg-card p-6 shadow-xl animate-in fade-in zoom-in-95">
            <div className="flex items-center gap-3 mb-4">
              <div className="flex size-10 shrink-0 items-center justify-center rounded-full bg-danger/10 text-danger">
                <AlertTriangle className="size-5" />
              </div>
              <h2 className="text-lg font-semibold text-foreground">Cancel Appointment</h2>
            </div>
            <p className="text-sm text-muted-foreground mb-6">
              Are you sure you want to cancel this appointment? This action cannot be undone and you will lose your token position.
            </p>
            <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
              <Button 
                variant="secondary" 
                onClick={() => setCancellingId(null)} 
                disabled={isCancelling}
              >
                Keep Appointment
              </Button>
              <Button 
                variant="primary" 
                tone="danger" 
                onClick={handleCancel} 
                disabled={isCancelling}
                loading={isCancelling}
              >
                Cancel Appointment
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
