import { createFileRoute } from "@tanstack/react-router";
import { Hourglass } from "lucide-react";
import { SpeedBadge } from "@/components/common/StatusBadges";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { queueService } from "@/services/queueService";
import { appointmentTypeLabels } from "@/utils/format";

export const Route = createFileRoute("/doctor/queue")({
  head: () => ({
    meta: [
      { title: "Today's queue — SmartLine AI" },
      { name: "description", content: "The patients waiting for you today, in order, with predicted wait times." },
      { property: "og:title", content: "Today's queue — SmartLine AI" },
      { property: "og:description", content: "Ordered consultation queue with token, type and predicted wait." },
    ],
  }),
  component: DoctorQueue,
});

function DoctorQueue() {
  const { user } = useAuth();
  const queueAsync = useAsync(
    () => queueService.getQueueByDoctor(user?.linkedId ?? ""),
    [user?.linkedId],
  );

  if (queueAsync.loading) return <SkeletonRows rows={5} />;

  const data = queueAsync.data || {
    nowServing: "None",
    patientsWaiting: 0,
    minutesPerPatient: 7.5,
    queueSpeed: "normal" as const,
    entries: [],
  };

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Today's queue</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Now serving <span className="num font-semibold text-foreground">{data.nowServing}</span> ·{" "}
          {data.patientsWaiting} waiting
        </p>
      </header>

      <Card>
        <CardHeader
          title="Up next"
          description={`Average ${data.minutesPerPatient} min per patient`}
          action={<SpeedBadge speed={data.queueSpeed} />}
        />
        <CardBody className="p-0">
          {data.entries.length === 0 ? (
            <div className="p-5">
              <EmptyState icon={Hourglass} title="No patients currently waiting" />
            </div>
          ) : (
            <ul className="divide-y divide-border">
              {data.entries.map((entry, index) => (
                <li key={entry.tokenNumber} className="grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4 px-5 py-4">
                  <span className="num grid size-9 shrink-0 place-items-center rounded-xl bg-muted text-sm font-semibold text-muted-foreground">
                    {index + 1}
                  </span>
                  <div className="min-w-0">
                    <p className="num text-sm font-semibold text-foreground">{entry.tokenNumber}</p>
                    <p className="truncate text-sm text-foreground">{entry.patientName}</p>
                    <p className="text-xs text-muted-foreground">
                      {appointmentTypeLabels[entry.appointmentType]}
                    </p>
                  </div>
                  <span className="num shrink-0 text-sm font-medium text-muted-foreground">
                    ~{entry.estimatedWaitMinutes} min
                  </span>
                </li>
              ))}
            </ul>
          )}
        </CardBody>
      </Card>
    </div>
  );
}
