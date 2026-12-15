import { createFileRoute } from "@tanstack/react-router";
import { SpeedBadge } from "@/components/common/StatusBadges";
import { Card, CardBody } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { doctorService } from "@/services/doctorService";
import { queueService } from "@/services/queueService";

export const Route = createFileRoute("/admin/departments")({
  head: () => ({
    meta: [
      { title: "Departments — SmartLine AI" },
      { name: "description", content: "OPD departments, consulting capacity and current waiting load." },
      { property: "og:title", content: "Departments — SmartLine AI" },
      { property: "og:description", content: "Capacity and live load for every OPD department." },
    ],
  }),
  component: DepartmentsPage,
});

function DepartmentsPage() {
  const departments = useAsync(() => doctorService.listDepartments());
  const queues = useAsync(() => queueService.listQueues());

  if (departments.loading || queues.loading) return <SkeletonRows rows={4} />;
  if (departments.error || !departments.data) {
    return <ErrorState title="Departments are temporarily unavailable." onRetry={departments.reload} />;
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Departments</h1>
        <p className="mt-1 text-sm text-muted-foreground">Consulting capacity and live waiting load.</p>
      </header>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {departments.data.map((dept) => {
          const queue = queues.data?.find((q) => q.departmentName === dept.name);
          return (
            <Card key={dept.id}>
              <CardBody>
                <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
                  <div className="min-w-0">
                    <p className="truncate text-base font-semibold text-foreground">{dept.name}</p>
                    <p className="ta truncate text-sm text-muted-foreground">{dept.nameTa}</p>
                  </div>
                  {queue ? <SpeedBadge speed={queue.queueSpeed} /> : null}
                </div>
                <dl className="mt-4 grid grid-cols-3 gap-3">
                  <Metric label="Token prefix" value={dept.code} />
                  <Metric label="Avg consult" value={dept.averageConsultationMinutes ? `${dept.averageConsultationMinutes}m` : "7.5m"} />
                  <Metric label="Waiting" value={queue ? String(queue.patientsWaiting) : "0"} />
                </dl>
              </CardBody>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl bg-muted px-3 py-2">
      <dt className="truncate text-xs text-muted-foreground">{label}</dt>
      <dd className="num mt-0.5 text-base font-bold text-foreground">{value}</dd>
    </div>
  );
}
