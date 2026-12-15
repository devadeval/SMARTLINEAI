import { createFileRoute } from "@tanstack/react-router";
import { DonutChart, SimpleBarChart, SimpleLineChart, WaitTrendChart } from "@/components/charts/Charts";
import { PredictionDetails } from "@/components/queue/PredictionDetails";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonChart } from "@/components/ui-kit/Skeleton";
import { ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { adminService } from "@/services/adminService";
import { predictionService } from "@/services/predictionService";

export const Route = createFileRoute("/admin/analytics")({
  head: () => ({
    meta: [
      { title: "Analytics — SmartLine AI" },
      { name: "description", content: "Queue performance, prediction accuracy, doctor utilisation and no-show trends." },
      { property: "og:title", content: "Analytics — SmartLine AI" },
      { property: "og:description", content: "Operational analytics for OPD queue performance." },
    ],
  }),
  component: AnalyticsPage,
});

function AnalyticsPage() {
  const stats = useAsync(() => adminService.getAnalytics());
  const prediction = useAsync(() => predictionService.getForAppointment("APT-2418"));

  if (stats.loading) return <SkeletonChart />;

  const statsData = stats.data || {
    hourlyWait: [
      { label: "09 AM", wait: 20, predicted: 18 },
      { label: "10 AM", wait: 32, predicted: 30 },
      { label: "11 AM", wait: 25, predicted: 24 },
    ],
    departmentComparison: [
      { label: "Cardiology", value: 18 },
      { label: "Orthopedics", value: 22 },
    ],
    noShowTrend: [
      { label: "Mon", value: 3 },
      { label: "Tue", value: 2 },
    ],
    utilization: [
      { label: "In consultation", value: 70 },
      { label: "Available", value: 30 },
    ],
  };

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Analytics</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Operational metrics and AI prediction accuracy performance.
        </p>
      </header>

      <div className="grid gap-4 xl:grid-cols-2">
        <Card className="xl:col-span-2">
          <CardHeader title="Queue and prediction performance" description="Actual wait versus predicted wait, by hour" />
          <CardBody>
            <WaitTrendChart data={statsData.hourlyWait || []} height={300} />
          </CardBody>
        </Card>

        <Card>
          <CardHeader title="Department comparison" description="Average wait time in minutes" />
          <CardBody>
            <SimpleBarChart data={statsData.departmentComparison || []} name="Average wait (min)" />
          </CardBody>
        </Card>

        <Card>
          <CardHeader title="No-show trend" description="No-shows recorded per day" />
          <CardBody>
            <SimpleLineChart data={statsData.noShowTrend || []} name="No-shows" />
          </CardBody>
        </Card>

        <Card>
          <CardHeader title="Doctor utilisation" description="Share of consulting hours" />
          <CardBody>
            <DonutChart data={statsData.utilization || []} />
          </CardBody>
        </Card>

        <Card>
          <CardHeader title="Prediction transparency" description="Sample ensemble breakdown for one appointment" />
          <CardBody>
            {prediction.data ? <PredictionDetails prediction={prediction.data} /> : <SkeletonChart />}
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
