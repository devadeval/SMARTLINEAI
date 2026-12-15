import { createFileRoute, Link } from "@tanstack/react-router";
import { QrCode, Ticket } from "lucide-react";
import { Button } from "@/components/ui-kit/Button";
import { Card, CardBody } from "@/components/ui-kit/Card";
import { SkeletonPrediction } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { useI18n } from "@/hooks/useI18n";
import { patientService } from "@/services/patientService";
import { predictionService } from "@/services/predictionService";

export const Route = createFileRoute("/patient/token")({
  head: () => ({
    meta: [
      { title: "Digital token — SmartLine AI" },
      { name: "description", content: "Your digital OPD token with queue position, patients ahead and estimated wait." },
      { property: "og:title", content: "Digital token — SmartLine AI" },
      { property: "og:description", content: "Show this token at the hospital reception desk." },
    ],
  }),
  component: TokenPage,
});

function TokenPage() {
  const { user } = useAuth();
  const { t } = useI18n();
  const appointment = useAsync(() => patientService.getActiveAppointment(user?.linkedId ?? ""), [user?.linkedId]);
  const prediction = useAsync(
    () => predictionService.getForAppointment(appointment.data?.id ?? ""),
    [appointment.data?.id],
  );

  if (appointment.loading || prediction.loading) return <SkeletonPrediction />;
  if (appointment.error || prediction.error) return <ErrorState onRetry={appointment.reload} />;
  if (!appointment.data || !prediction.data) {
    return (
      <EmptyState
        icon={Ticket}
        title="No active token"
        description="Your digital token appears here after you book and check in."
        action={
          <Button asChild>
            <Link to="/patient/book">Book an appointment</Link>
          </Button>
        }
      />
    );
  }

  const apt = appointment.data;

  return (
    <div className="mx-auto max-w-xl">
      <Card className="overflow-hidden">
        <div className="bg-navy px-6 py-8 text-center text-navy-foreground">
          <p className="text-sm uppercase tracking-[0.2em] text-navy-foreground/70">{t("queue.yourToken")}</p>
          <p className="ta text-sm text-navy-foreground/60">உங்கள் டோக்கன்</p>
          <p className="num mt-3 text-7xl font-bold leading-none">{apt.tokenNumber}</p>
          <p className="mt-4 text-base font-semibold">{apt.departmentName}</p>
          <p className="text-sm text-navy-foreground/70">{apt.doctorName}</p>
        </div>

        <CardBody className="space-y-6">
          <dl className="grid grid-cols-3 gap-3 text-center">
            <Stat label={t("queue.position")} value={String(apt.patientsAhead + 1)} />
            <Stat label={t("queue.patientsAhead")} value={String(apt.patientsAhead)} />
            <Stat label={t("queue.waitingTime")} value={`${prediction.data.finalPrediction} min`} />
          </dl>

          <div className="flex flex-col items-center gap-3 rounded-2xl border border-dashed border-border py-8">
            <span className="grid size-32 place-items-center rounded-xl bg-muted text-muted-foreground">
              <QrCode className="size-16" aria-hidden />
            </span>
            <p className="text-sm font-medium text-foreground">Show this token at the hospital.</p>
            <p className="ta text-xs text-muted-foreground">அறை எண் 3-க்கு வரவும்</p>
          </div>

          <Button asChild variant="outline" block>
            <Link to="/patient/queue">View live queue</Link>
          </Button>
        </CardBody>
      </Card>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl bg-muted px-2 py-3">
      <dt className="truncate text-xs text-muted-foreground">{label}</dt>
      <dd className="num mt-0.5 text-xl font-bold text-foreground">{value}</dd>
    </div>
  );
}
