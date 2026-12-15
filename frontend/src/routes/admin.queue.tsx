import { createFileRoute } from "@tanstack/react-router";
import { Hourglass } from "lucide-react";
import { SpeedBadge } from "@/components/common/StatusBadges";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { queueService } from "@/services/queueService";
import { appointmentTypeLabels } from "@/utils/format";

export const Route = createFileRoute("/admin/queue")({
  head: () => ({
    meta: [
      { title: "Live queue — SmartLine AI" },
      { name: "description", content: "Department-by-department view of every waiting patient and predicted wait." },
      { property: "og:title", content: "Live queue — SmartLine AI" },
      { property: "og:description", content: "Every OPD queue in the hospital, side by side." },
    ],
  }),
  component: LiveQueue,
});

function LiveQueue() {
  const { data, loading, error, reload } = useAsync(() => queueService.listQueues());

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Live queue</h1>
        <p className="mt-1 text-sm text-muted-foreground">All departments currently consulting.</p>
      </header>

      {loading ? (
        <SkeletonRows rows={5} />
      ) : error ? (
        <ErrorState onRetry={reload} />
      ) : !data || data.length === 0 ? (
        <EmptyState icon={Hourglass} title="No active department queues" description="There are currently no active patient queues in any consulting room." />
      ) : (
        <div className="grid gap-4 xl:grid-cols-2">
          {data.map((queue) => (
            <Card key={queue.doctorId}>
              <CardHeader
                title={`${queue.departmentName} · ${queue.room}`}
                description={`${queue.doctorName} · now serving ${queue.nowServing}`}
                action={<SpeedBadge speed={queue.queueSpeed} />}
              />
              <CardBody className="p-0">
                {queue.entries.length === 0 ? (
                  <div className="p-5">
                    <EmptyState icon={Hourglass} title="No patients currently waiting" />
                  </div>
                ) : (
                  <ul className="divide-y divide-border">
                    {queue.entries.map((entry) => (
                      <li key={entry.tokenNumber} className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-5 py-3">
                        <div className="min-w-0">
                          <p className="num text-sm font-semibold text-foreground">{entry.tokenNumber}</p>
                          <p className="truncate text-xs text-muted-foreground">
                            {entry.patientName} · {appointmentTypeLabels[entry.appointmentType]}
                          </p>
                        </div>
                        <span className="num shrink-0 text-sm text-muted-foreground">
                          ~{entry.estimatedWaitMinutes} min
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </CardBody>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
