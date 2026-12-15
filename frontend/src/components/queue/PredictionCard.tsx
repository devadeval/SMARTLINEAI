import { Clock } from "lucide-react";
import { Link } from "@tanstack/react-router";
import { AiStatus } from "./AiStatus";
import { QueueProgress } from "./QueueProgress";
import { QueueVelocity } from "./QueueVelocity";
import { Button } from "@/components/ui-kit/Button";
import { useI18n } from "@/hooks/useI18n";
import type { Appointment, Prediction, QueueState } from "@/types";

export function PredictionCard({
  appointment,
  prediction,
  queue,
  showTokenLink = true,
}: {
  appointment: Appointment;
  prediction: Prediction;
  queue: QueueState;
  showTokenLink?: boolean;
}) {
  const { t, language } = useI18n();

  const safeAhead = typeof appointment.patientsAhead === "number" && !isNaN(appointment.patientsAhead)
    ? appointment.patientsAhead
    : 0;

  const rawPos = (appointment as any).queuePosition ?? (appointment as any).position;
  const safePosition = typeof rawPos === "number" && !isNaN(rawPos)
    ? rawPos
    : safeAhead + 1;

  const displayPosition = isNaN(safePosition) ? "—" : String(safePosition);
  const displayAhead = isNaN(safeAhead) ? "0" : String(safeAhead);
  const nowServingToken = queue.currentlyServing?.tokenNumber || (queue as any).nowServing || "—";
  const minutesPerPatient = queue.avgConsultationMinutes || (queue as any).minutesPerPatient || 7.5;

  return (
    <section className="overflow-hidden rounded-3xl border border-border bg-card shadow-lift">
      <div className="border-b border-border px-5 py-4 sm:px-7">
        <AiStatus secondsAgo={32} />
      </div>

      <div className="px-5 py-6 sm:px-7">
        <div className="grid gap-6 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)] lg:gap-10">
          <div>
            <p className="text-sm font-medium text-muted-foreground">
              {t("queue.waitingTime")}
              {language === "ta" ? null : <span className="ta ml-2 text-muted-foreground">காத்திருப்பு நேரம்</span>}
            </p>
            <p className="num mt-1 flex items-baseline gap-2 text-6xl font-bold text-foreground sm:text-7xl">
              {prediction.finalPrediction}
              <span className="text-2xl font-semibold text-muted-foreground">min</span>
            </p>
            <p className="num mt-2 text-sm text-muted-foreground">
              Expected between {prediction.rangeLow}–{prediction.rangeHigh} min · Confidence{" "}
              {Math.round(prediction.confidenceScore * 100)}%
            </p>
            <p className="mt-1 inline-flex items-center gap-1.5 text-sm text-muted-foreground">
              <Clock className="size-3.5" aria-hidden />
              Last updated {prediction.createdAt}
            </p>

            <div className="mt-5 grid grid-cols-3 gap-3">
              <Stat label={t("queue.yourToken")} value={appointment.tokenNumber || "—"} />
              <Stat label={t("queue.position")} value={displayPosition} />
              <Stat label={t("queue.patientsAhead")} value={displayAhead} />
            </div>
          </div>

          <div className="space-y-5">
            <QueueProgress
              nowServing={nowServingToken}
              yourToken={appointment.tokenNumber || "—"}
              patientsAhead={safeAhead}
              completedRecently={queue.completedRecently}
            />
            <QueueVelocity speed={queue.queueSpeed || "normal"} minutesPerPatient={minutesPerPatient} />
            {showTokenLink ? (
              <Button asChild variant="navy" block>
                <Link to="/patient/token">View digital token</Link>
              </Button>
            ) : null}
          </div>
        </div>
      </div>
    </section>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl bg-muted px-3 py-2.5">
      <p className="truncate text-xs font-medium text-muted-foreground">{label}</p>
      <p className="num mt-0.5 text-xl font-bold text-foreground">{value}</p>
    </div>
  );
}
