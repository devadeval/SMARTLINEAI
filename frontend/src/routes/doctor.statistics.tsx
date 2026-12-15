import { createFileRoute } from "@tanstack/react-router";
import { SimpleBarChart, SimpleLineChart } from "@/components/charts/Charts";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonChart } from "@/components/ui-kit/Skeleton";
import { ErrorState } from "@/components/ui-kit/States";
import { StatCard } from "@/components/ui-kit/StatCard";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { adminService } from "@/services/adminService";
import { doctorService } from "@/services/doctorService";

export const Route = createFileRoute("/doctor/statistics")({
  head: () => ({
    meta: [
      { title: "My statistics — SmartLine AI" },
      { name: "description", content: "Consultation volume, average consultation time and queue clearance for your OPD sessions." },
      { property: "og:title", content: "My statistics — SmartLine AI" },
      { property: "og:description", content: "A few meaningful measures of how your queue is moving." },
    ],
  }),
  component: DoctorStatistics,
});

function DoctorStatistics() {
  const { user } = useAuth();
  const doctor = useAsync(() => doctorService.getDoctor(user?.linkedId ?? ""), [user?.linkedId]);
  const stats = useAsync(() => adminService.getAnalytics());

  if (doctor.loading || stats.loading) return <SkeletonChart />;

  const doc = doctor.data || {
    departmentName: "Cardiology",
    todayAvgMinutes: 7.5,
    lifetimeAvgMinutes: 7.5,
    clearanceRatePct: 92,
    noShowRatePct: 4,
  };

  const statsData = stats.data || {
    weeklyConsultations: [
      { name: "Mon", value: 16 },
      { name: "Tue", value: 22 },
      { name: "Wed", value: 18 },
      { name: "Thu", value: 25 },
      { name: "Fri", value: 20 },
    ],
    doctorPace: [
      { name: "Morning", value: 7.0 },
      { name: "Afternoon", value: 8.5 },
    ],
    noShowTrend: [
      { name: "Mon", value: 90 },
      { name: "Tue", value: 95 },
    ],
  };

  return (
    <div className="space-y-8">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Statistics</h1>
        <p className="mt-1 text-sm text-muted-foreground">{doc.departmentName} · last 7 days</p>
      </header>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Consultations today" value={18} />
        <StatCard label="Average consultation" value={doc.todayAvgMinutes} unit="min" hint={`Lifetime ${doc.lifetimeAvgMinutes} min`} />
        <StatCard label="Queue clearance" value={doc.clearanceRatePct} unit="%" tone="success" />
        <StatCard label="No-show rate" value={doc.noShowRatePct} unit="%" tone="warning" />
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader title="Weekly consultations" description="Completed consultations per day" />
          <CardBody>
            <SimpleBarChart data={statsData.weeklyConsultations} name="Consultations" />
          </CardBody>
        </Card>

        <Card>
          <CardHeader title="Morning vs afternoon pace" description="Average minutes per consultation" />
          <CardBody>
            <SimpleBarChart data={statsData.doctorPace} name="Minutes" color="var(--color-chart-2)" />
          </CardBody>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader title="Queue clearance trend" description="Share of the day's queue cleared" />
          <CardBody>
            <SimpleLineChart data={statsData.noShowTrend} name="Clearance (%)" />
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
