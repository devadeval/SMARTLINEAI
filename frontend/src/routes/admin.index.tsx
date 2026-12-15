import { createFileRoute, Link } from "@tanstack/react-router";
import { AlertTriangle, Clock, Stethoscope, UserX, Users } from "lucide-react";
import { SpeedBadge } from "@/components/common/StatusBadges";
import { Button } from "@/components/ui-kit/Button";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { StatCard } from "@/components/ui-kit/StatCard";
import { useAsync } from "@/hooks/useAsync";
import { adminService } from "@/services/adminService";
import { queueService } from "@/services/queueService";

export const Route = createFileRoute("/admin/")({
  head: () => ({
    meta: [
      { title: "Hospital operations — SmartLine AI" },
      { name: "description", content: "Live OPD load, queue speed by doctor and bottleneck alerts across all departments." },
      { property: "og:title", content: "Hospital operations — SmartLine AI" },
      { property: "og:description", content: "Today's OPD volume, waiting times and bottlenecks in one operations view." },
    ],
  }),
  component: AdminOverview,
});

function AdminOverview() {
  const kpis = useAsync(() => adminService.getOverview());
  const queues = useAsync(() => queueService.listQueues());
  const alerts = useAsync(() => adminService.getBottlenecks());

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Dashboard</h1>
        <p className="mt-1 text-sm text-muted-foreground">Live OPD operations · 07/08/2026</p>
      </header>

      {kpis.loading ? (
        <SkeletonRows rows={2} />
      ) : kpis.error || !kpis.data ? (
        <ErrorState title="Today's summary is temporarily unavailable." onRetry={kpis.reload} />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatCard label="Total patients today" value={kpis.data.totalPatientsToday} icon={Users} tone="info" />
          <StatCard label="Average wait" value={kpis.data.averageWaitMinutes} unit="min" icon={Clock} tone="warning" />
          <StatCard label="Doctors active" value={kpis.data.doctorsActive} icon={Stethoscope} tone="success" />
          <StatCard label="High-risk no-shows" value={kpis.data.highRiskNoShows} icon={UserX} tone="danger" />
        </div>
      )}

      <Card>
        <CardHeader title="Live queue status" description="Every consulting doctor, updated continuously" />
        <CardBody className="p-0">
          {queues.loading ? (
            <div className="p-5">
              <SkeletonRows rows={4} />
            </div>
          ) : queues.error || !queues.data ? (
            <div className="p-5">
              <ErrorState onRetry={queues.reload} />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-200 text-sm">
                <thead className="bg-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
                  <tr>
                    <th className="px-4 py-3 font-semibold">Doctor</th>
                    <th className="px-4 py-3 font-semibold">Department</th>
                    <th className="px-4 py-3 font-semibold">Current token</th>
                    <th className="px-4 py-3 font-semibold">Waiting</th>
                    <th className="px-4 py-3 font-semibold">Average wait</th>
                    <th className="px-4 py-3 font-semibold">Queue speed</th>
                    <th className="px-4 py-3 font-semibold">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {queues.data.map((row) => (
                    <tr key={row.doctorId}>
                      <td className="px-4 py-3 font-medium text-foreground">{row.doctorName}</td>
                      <td className="px-4 py-3 text-muted-foreground">{row.departmentName}</td>
                      <td className="num px-4 py-3 font-semibold text-foreground">{row.nowServing}</td>
                      <td className="num px-4 py-3 text-muted-foreground">{row.patientsWaiting} waiting</td>
                      <td className="num px-4 py-3 text-muted-foreground">{row.averageWaitMinutes} min</td>
                      <td className="px-4 py-3">
                        <SpeedBadge speed={row.queueSpeed} />
                      </td>
                      <td className="px-4 py-3 text-muted-foreground">
                        {row.queueSpeed === "slow" ? "Needs attention" : "On track"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardBody>
      </Card>

      <section>
        <h2 className="pb-4 text-lg font-semibold text-foreground">Bottleneck alerts</h2>
        {alerts.loading ? (
          <SkeletonRows rows={2} />
        ) : alerts.error ? (
          <ErrorState title="Alerts are temporarily unavailable." onRetry={alerts.reload} />
        ) : !alerts.data || alerts.data.length === 0 ? (
          <EmptyState icon={AlertTriangle} title="No bottlenecks detected" description="All departments are moving within expected wait times." />
        ) : (
          <ul className="space-y-3">
            {alerts.data.map((alert) => (
              <li
                key={alert.id}
                className={`rounded-2xl border p-5 ${
                  alert.severity === "danger" ? "border-danger/30 bg-danger-soft" : "border-warning/30 bg-warning-soft"
                }`}
              >
                <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-4">
                  <div className="min-w-0">
                    <p className={`text-xs font-bold uppercase tracking-wide ${alert.severity === "danger" ? "text-danger" : "text-warning"}`}>
                      Bottleneck detected
                    </p>
                    <p className="mt-1 text-base font-semibold text-foreground">{alert.department}</p>
                    <p className="num text-sm text-foreground">Average wait: {alert.averageWaitMinutes} min</p>
                    <p className="mt-2 text-sm text-foreground">{alert.suggestedAction}</p>
                  </div>
                  <Button asChild variant="outline" size="sm">
                    <Link to="/admin/queue">Review</Link>
                  </Button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
