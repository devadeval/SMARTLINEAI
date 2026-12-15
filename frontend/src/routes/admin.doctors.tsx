import { createFileRoute } from "@tanstack/react-router";
import { SimpleBarChart } from "@/components/charts/Charts";
import { StatusDot } from "@/components/ui-kit/Badge";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { adminService } from "@/services/adminService";
import { doctorService } from "@/services/doctorService";

export const Route = createFileRoute("/admin/doctors")({
  head: () => ({
    meta: [
      { title: "Doctor performance — SmartLine AI" },
      { name: "description", content: "Consultation pace, clearance rate, idle time and satisfaction across the OPD team." },
      { property: "og:title", content: "Doctor performance — SmartLine AI" },
      { property: "og:description", content: "Operational measures for each consulting doctor." },
    ],
  }),
  component: DoctorsPage,
});

function DoctorsPage() {
  const doctors = useAsync(() => doctorService.listDoctors());
  const stats = useAsync(() => adminService.getAnalytics());

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Doctors</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Operational measures to support scheduling — not a performance ranking.
        </p>
      </header>

      {doctors.loading ? (
        <SkeletonRows rows={4} />
      ) : doctors.error || !doctors.data ? (
        <ErrorState title="Doctor data is temporarily unavailable." onRetry={doctors.reload} />
      ) : (
        <Card className="overflow-x-auto">
          <table className="w-full min-w-220 text-sm">
            <thead className="bg-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
              <tr>
                <th className="px-4 py-3 font-semibold">Doctor</th>
                <th className="px-4 py-3 font-semibold">Department</th>
                <th className="px-4 py-3 font-semibold">Today avg</th>
                <th className="px-4 py-3 font-semibold">Lifetime avg</th>
                <th className="px-4 py-3 font-semibold">Clearance</th>
                <th className="px-4 py-3 font-semibold">Idle</th>
                <th className="px-4 py-3 font-semibold">No-show</th>
                <th className="px-4 py-3 font-semibold">Satisfaction</th>
                <th className="px-4 py-3 font-semibold">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {doctors.data.map((doc) => (
                <tr key={doc.id}>
                  <td className="px-4 py-3 font-medium text-foreground">{doc.name}</td>
                  <td className="px-4 py-3 text-muted-foreground">{doc.departmentName}</td>
                  <td className="num px-4 py-3 text-foreground">{doc.todayAvgMinutes} min</td>
                  <td className="num px-4 py-3 text-muted-foreground">{doc.lifetimeAvgMinutes} min</td>
                  <td className="num px-4 py-3 text-muted-foreground">{doc.clearanceRatePct}%</td>
                  <td className="num px-4 py-3 text-muted-foreground">{doc.idleMinutes} min</td>
                  <td className="num px-4 py-3 text-muted-foreground">{doc.noShowRatePct}%</td>
                  <td className="num px-4 py-3 text-muted-foreground">{doc.satisfaction} / 5</td>
                  <td className="px-4 py-3">
                    <StatusDot
                      tone={doc.status === "break" ? "warning" : doc.status === "offline" ? "neutral" : "success"}
                      label={doc.status === "break" ? "On break" : doc.status === "consulting" ? "Consulting" : "Available"}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}

      {stats.data ? (
        <div className="grid gap-4 lg:grid-cols-2">
          <Card>
            <CardHeader title="Morning vs afternoon pace" description="Average minutes per consultation" />
            <CardBody>
              <SimpleBarChart data={stats.data.doctorPace} name="Minutes" />
            </CardBody>
          </Card>
          <Card>
            <CardHeader title="Weekly consultation trend" description="Consultations completed per day" />
            <CardBody>
              <SimpleBarChart data={stats.data.weeklyConsultations} name="Consultations" color="var(--color-chart-2)" />
            </CardBody>
          </Card>
        </div>
      ) : null}
    </div>
  );
}
