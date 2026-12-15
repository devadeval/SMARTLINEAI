import { createFileRoute } from "@tanstack/react-router";
import { AlertTriangle, Coffee, Hourglass, PhoneCall, SkipForward, Square } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { SpeedBadge } from "@/components/common/StatusBadges";
import { Badge, StatusDot } from "@/components/ui-kit/Badge";
import { Button } from "@/components/ui-kit/Button";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { StatCard } from "@/components/ui-kit/StatCard";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { doctorService } from "@/services/doctorService";
import { queueService } from "@/services/queueService";
import { appointmentTypeLabels } from "@/utils/format";

export const Route = createFileRoute("/doctor/")({
  head: () => ({
    meta: [
      { title: "Consultation console — SmartLine AI" },
      { name: "description", content: "Current patient, next patient and today's consultation summary on a single screen." },
      { property: "og:title", content: "Consultation console — SmartLine AI" },
      { property: "og:description", content: "Call next, complete and manage breaks without leaving one screen." },
    ],
  }),
  component: DoctorDashboard,
});

function DoctorDashboard() {
  const { user } = useAuth();
  const doctorId = user?.linkedId ?? "";
  const doctor = useAsync(() => doctorService.getDoctor(doctorId), [doctorId]);
  const queue = useAsync(() => queueService.getQueueByDoctor(doctorId), [doctorId]);
  const [confirmEmergency, setConfirmEmergency] = useState(false);

  if (doctor.loading || queue.loading) return <SkeletonRows rows={5} />;

  const doc = doctor.data || {
    id: doctorId || "1",
    name: user?.name || "Dr. Dinesh Kumar",
    departmentName: "Cardiology",
    room: "Room 102",
    status: "available",
    avgConsultationMinutes: 7.5,
    todayAvgMinutes: 7.5,
    lifetimeAvgMinutes: 7.5,
    clearanceRatePct: 92,
  };

  const queueData = queue.data || {
    nowServing: "None",
    queueSpeed: "normal" as const,
    patientsWaiting: 0,
    entries: [],
  };

  const current = queueData.nowServing;
  const next = queueData.entries[0];

  return (
    <div className="space-y-8">
      <header className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4">
        <div className="min-w-0">
          <h1 className="truncate text-2xl font-semibold text-foreground sm:text-3xl">{doc.name}</h1>
          <p className="truncate text-sm text-muted-foreground">
            {doc.departmentName} · {doc.room}
          </p>
        </div>
        <StatusDot
          tone={doc.status === "available" || doc.status === "consulting" ? "success" : "warning"}
          label={doc.status === "consulting" ? "In consultation" : doc.status === "available" ? "Available" : "On break"}
        />
      </header>

      <Card className="shadow-lift">
        <CardHeader
          title="Current patient"
          description="Consultation timer runs from the moment you press start."
          action={<SpeedBadge speed={queueData.queueSpeed} />}
        />
        <CardBody>
          <div className="grid gap-6 md:grid-cols-[minmax(0,1fr)_auto] md:items-center">
            <div className="min-w-0">
              <p className="num text-5xl font-bold text-foreground sm:text-6xl">{current}</p>
              <p className="mt-2 truncate text-lg font-semibold text-foreground">Dinesh Kumar</p>
              <p className="text-sm text-muted-foreground">Follow-up · checked in 09:44 AM</p>
              <p className="num mt-4 text-sm text-muted-foreground">
                Consultation time <span className="text-base font-semibold text-foreground">04:12</span>
              </p>
            </div>
            <div className="flex flex-col gap-3 sm:flex-row md:flex-col">
              <Button size="xl" className="min-w-40" onClick={() => toast.success("Consultation started.")}>
                Start
              </Button>
              <Button
                size="xl"
                variant="success"
                className="min-w-40"
                onClick={() => toast.success(`${current} marked complete.`)}
              >
                Complete
              </Button>
            </div>
          </div>
        </CardBody>
      </Card>

      <section className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader title="Next patient" />
          <CardBody>
            {next ? (
              <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3">
                <div className="min-w-0">
                  <p className="num text-2xl font-bold text-foreground">{next.tokenNumber}</p>
                  <p className="truncate text-sm font-medium text-foreground">{next.patientName}</p>
                  <p className="text-xs text-muted-foreground">
                    {appointmentTypeLabels[next.appointmentType]}
                  </p>
                </div>
                <Badge tone="info">~{next.estimatedWaitMinutes} min</Badge>
              </div>
            ) : (
              <EmptyState icon={Hourglass} title="No patients currently waiting" />
            )}
          </CardBody>
        </Card>

        <Card>
          <CardHeader title="Quick actions" />
          <CardBody className="space-y-3">
            <div className="grid gap-3 sm:grid-cols-2">
              <Button size="lg" onClick={() => queueService.callNext(doctorId).then(() => toast.success("Next patient called."))}>
                <PhoneCall aria-hidden />
                Call next
              </Button>
              <Button
                size="lg"
                variant="success"
                onClick={() => queueService.completeCurrent(doctorId).then(() => toast.success("Consultation completed."))}
              >
                <Square aria-hidden />
                Complete
              </Button>
              <Button size="lg" variant="outline" onClick={() => toast.message("Consultation extended by 10 minutes.")}>
                <SkipForward aria-hidden />
                Extended consultation
              </Button>
              <Button size="lg" variant="danger" onClick={() => setConfirmEmergency(true)}>
                <AlertTriangle aria-hidden />
                Emergency
              </Button>
            </div>

            <div>
              <p className="mb-2 text-xs font-medium text-muted-foreground">Take a break</p>
              <div className="flex flex-wrap gap-2">
                {[15, 30, 60].map((minutes) => (
                  <Button
                    key={minutes}
                    variant="outline"
                    size="sm"
                    onClick={() =>
                      queueService
                        .takeBreak(doctorId, minutes)
                        .then(() => toast.success(`Break started · ${minutes} min. Waiting patients notified.`))
                    }
                  >
                    <Coffee aria-hidden />
                    {minutes} min
                  </Button>
                ))}
              </div>
            </div>

            {confirmEmergency ? (
              <div role="alertdialog" className="rounded-xl border border-danger/30 bg-danger-soft p-4">
                <p className="text-sm font-semibold text-danger">Insert an emergency case?</p>
                <p className="mt-1 text-sm text-foreground">
                  The current queue order will change and waiting patients will be notified of a revised
                  estimate.
                </p>
                <div className="mt-3 flex gap-2">
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => {
                      setConfirmEmergency(false);
                      toast.success("Emergency case inserted at the front of the queue.");
                    }}
                  >
                    Confirm emergency
                  </Button>
                  <Button variant="ghost" size="sm" onClick={() => setConfirmEmergency(false)}>
                    Cancel
                  </Button>
                </div>
              </div>
            ) : null}
          </CardBody>
        </Card>
      </section>

      <section>
        <h2 className="pb-4 text-lg font-semibold text-foreground">Today's summary</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Completed" value={18} hint="Consultations today" />
          <StatCard label="Average consultation" value={doc.todayAvgMinutes} unit="min" />
          <StatCard label="Remaining" value={queueData.patientsWaiting} hint="Patients in queue" />
          <StatCard label="Status" value="On track" tone="success" hint={`Clearance ${doc.clearanceRatePct}%`} />
        </div>
      </section>
    </div>
  );
}
