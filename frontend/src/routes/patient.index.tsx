import { createFileRoute, Link } from "@tanstack/react-router";
import { CalendarPlus, CheckCircle2 } from "lucide-react";
import { AppointmentCard } from "@/components/common/AppointmentCard";
import { PredictionCard } from "@/components/queue/PredictionCard";
import { Button } from "@/components/ui-kit/Button";
import { SkeletonPrediction } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { SectionHeading } from "@/components/ui-kit/StatCard";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { patientService } from "@/services/patientService";
import { predictionService } from "@/services/predictionService";
import { queueService } from "@/services/queueService";
import { greeting } from "@/utils/format";

export const Route = createFileRoute("/patient/")({
  head: () => ({
    meta: [
      { title: "Your queue — SmartLine AI" },
      { name: "description", content: "See your token, queue position and AI-predicted waiting time in one glance." },
      { property: "og:title", content: "Your queue — SmartLine AI" },
      { property: "og:description", content: "Live token position and predicted waiting time for your OPD appointment." },
    ],
  }),
  component: PatientDashboard,
});

function PatientDashboard() {
  const { user } = useAuth();
  const patientId = user?.linkedId ?? "";

  const appointment = useAsync(() => patientService.getActiveAppointment(patientId), [patientId], 10000);
  const prediction = useAsync(
    async () => {
      if (!appointment.data?.id) return null;
      return predictionService.getForAppointment(appointment.data.id);
    },
    [appointment.data?.id],
    10000
  );
  const queue = useAsync(
    async () => {
      if (!appointment.data?.doctorId) return null;
      return (await queueService.getQueueByDoctor(appointment.data.doctorId)) ?? null;
    },
    [appointment.data?.doctorId],
    10000
  );

  const loading = appointment.loading;
  const failed = appointment.error;

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">
          {greeting()}, {user?.name}
        </h1>
        {appointment.data ? (
          <p className="mt-1 inline-flex items-center gap-2 text-sm text-muted-foreground">
            <CheckCircle2 className="size-4 text-success" aria-hidden />
            Your appointment is on track.
          </p>
        ) : null}
      </header>

      {loading ? (
        <SkeletonPrediction />
      ) : failed ? (
        <ErrorState onRetry={appointment.reload} />
      ) : !appointment.data ? (
        <EmptyState
          icon={CalendarPlus}
          title="No active appointment"
          description="Book an OPD appointment to receive a token and live wait prediction."
          action={
            <Button asChild>
              <Link to="/patient/book">Book an appointment</Link>
            </Button>
          }
        />
      ) : (
        <>
          {queue.data && prediction.data ? (
            <PredictionCard
              appointment={appointment.data}
              prediction={prediction.data}
              queue={queue.data}
            />
          ) : null}

          <section>
            <SectionHeading
              title="Today's appointment"
              description="Details for the visit you are currently queued for."
            />
            <AppointmentCard appointment={appointment.data} showQueueLink />
          </section>
        </>
      )}
    </div>
  );
}
