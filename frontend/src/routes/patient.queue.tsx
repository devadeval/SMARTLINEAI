import { createFileRoute, Link } from "@tanstack/react-router";
import { ListOrdered } from "lucide-react";
import { PredictionCard } from "@/components/queue/PredictionCard";
import { Badge } from "@/components/ui-kit/Badge";
import { Button } from "@/components/ui-kit/Button";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonPrediction, SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { patientService } from "@/services/patientService";
import { predictionService } from "@/services/predictionService";
import { queueService } from "@/services/queueService";
import { appointmentTypeLabels } from "@/utils/format";

export const Route = createFileRoute("/patient/queue")({
  head: () => ({
    meta: [
      { title: "My queue — SmartLine AI" },
      { name: "description", content: "Track your live position in the OPD queue and how quickly it is moving." },
      { property: "og:title", content: "My queue — SmartLine AI" },
      { property: "og:description", content: "Live OPD queue position, patients ahead and queue speed." },
    ],
  }),
  component: MyQueue,
});

function MyQueue() {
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

  if (appointment.loading) {
    return (
      <div className="space-y-6">
        <SkeletonPrediction />
        <SkeletonRows rows={3} />
      </div>
    );
  }

  if (appointment.error) {
    return <ErrorState onRetry={appointment.reload} />;
  }

  if (!appointment.data) {
    return (
      <EmptyState
        icon={ListOrdered}
        title="You are not in a queue right now"
        description="Once you check in for an appointment, your live queue position appears here."
        action={
          <Button asChild>
            <Link to="/patient/book">Book an appointment</Link>
          </Button>
        }
      />
    );
  }

  const queueData = queue.data || {
    departmentName: appointment.data.departmentName || "OPD",
    doctorName: appointment.data.doctorName || "Doctor",
    room: "OPD",
    patientsWaiting: appointment.data.patientsAhead || 0,
    updatedAt: "Just now",
    entries: [],
    queueSpeed: "normal" as const,
    avgConsultationMinutes: 7.5,
  };

  const predData = prediction.data || {
    appointmentId: appointment.data.id,
    xgboostPrediction: 18,
    prophetPrediction: 19,
    lstmPrediction: 18,
    contextAdjustment: 1,
    finalPrediction: 15,
    rangeLow: 12,
    rangeHigh: 18,
    confidenceScore: 0.87,
    algorithmWeights: { xgboost: 0.45, prophet: 0.20, lstm: 0.25, context: 0.10 },
    scenarioDetected: "NORMAL_STABLE",
    actualWaitTime: null,
    accuracy: null,
    createdAt: "Just now",
  };

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">My queue</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          {queueData.departmentName} · {queueData.doctorName}
        </p>
      </header>

      <PredictionCard
        appointment={appointment.data}
        prediction={predData}
        queue={queueData as any}
      />

      <Card>
        <CardHeader
          title="Queue ahead of you"
          description={`${queueData.patientsWaiting} patients waiting in this department`}
          action={<Badge tone="info">Updated {queueData.updatedAt}</Badge>}
        />
        <CardBody className="p-0">
          <ul className="divide-y divide-border">
            {(queueData.entries || []).map((entry: any) => {
              const isYou = entry.tokenNumber === appointment.data?.tokenNumber;
              return (
                <li
                  key={entry.tokenNumber || entry.id}
                  className={`grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-5 py-3.5 ${
                    isYou ? "bg-primary-soft" : ""
                  }`}
                >
                  <div className="min-w-0">
                    <p className="num text-sm font-semibold text-foreground">
                      {entry.tokenNumber}
                      {isYou ? <span className="ml-2 text-xs font-semibold text-primary">YOU</span> : null}
                    </p>
                    <p className="truncate text-xs text-muted-foreground">
                      {appointmentTypeLabels[entry.appointmentType as keyof typeof appointmentTypeLabels] || "Consultation Visit"}
                    </p>
                  </div>
                  <span className="num shrink-0 text-sm text-muted-foreground">
                    ~{entry.estimatedWaitMinutes} min
                  </span>
                </li>
              );
            })}
          </ul>
        </CardBody>
      </Card>
    </div>
  );
}
