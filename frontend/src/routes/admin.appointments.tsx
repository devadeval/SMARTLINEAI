import { createFileRoute } from "@tanstack/react-router";
import { CalendarRange } from "lucide-react";
import { AppointmentStatusBadge, RiskBadge } from "@/components/common/StatusBadges";
import { Card } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { appointmentService } from "@/services/appointmentService";
import { appointmentTypeLabels } from "@/utils/format";

export const Route = createFileRoute("/admin/appointments")({
  head: () => ({
    meta: [
      { title: "Appointments — SmartLine AI" },
      { name: "description", content: "Every OPD appointment with token, department, queue status and no-show risk." },
      { property: "og:title", content: "Appointments — SmartLine AI" },
      { property: "og:description", content: "Hospital-wide OPD appointment register." },
    ],
  }),
  component: AdminAppointments,
});

function AdminAppointments() {
  const { data, loading, error, reload } = useAsync(() => appointmentService.listAll());

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Appointments</h1>
        <p className="mt-1 text-sm text-muted-foreground">Queue register across all departments.</p>
      </header>

      {loading ? (
        <SkeletonRows rows={6} />
      ) : error ? (
        <ErrorState title="Appointments are temporarily unavailable." onRetry={reload} />
      ) : !data || data.length === 0 ? (
        <EmptyState icon={CalendarRange} title="No appointments today" />
      ) : (
        <Card className="overflow-x-auto">
          <table className="w-full min-w-220 text-sm">
            <thead className="bg-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
              <tr>
                <th className="px-4 py-3 font-semibold">ID</th>
                <th className="px-4 py-3 font-semibold">Patient</th>
                <th className="px-4 py-3 font-semibold">Doctor</th>
                <th className="px-4 py-3 font-semibold">Department</th>
                <th className="px-4 py-3 font-semibold">Date &amp; time</th>
                <th className="px-4 py-3 font-semibold">Token</th>
                <th className="px-4 py-3 font-semibold">Type</th>
                <th className="px-4 py-3 font-semibold">Status</th>
                <th className="px-4 py-3 font-semibold">No-show risk</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {data.map((row) => (
                <tr key={row.id}>
                  <td className="num px-4 py-3 font-medium text-foreground">{row.id}</td>
                  <td className="px-4 py-3 text-foreground">{row.patientName}</td>
                  <td className="px-4 py-3 text-muted-foreground">{row.doctorName}</td>
                  <td className="px-4 py-3 text-muted-foreground">{row.departmentName}</td>
                  <td className="num px-4 py-3 text-muted-foreground">
                    {row.appointmentDate} · {row.timeSlot}
                  </td>
                  <td className="num px-4 py-3 font-semibold text-foreground">{row.tokenNumber}</td>
                  <td className="px-4 py-3 text-muted-foreground">
                    {appointmentTypeLabels[row.appointmentType]}
                  </td>
                  <td className="px-4 py-3">
                    <AppointmentStatusBadge status={row.status} />
                  </td>
                  <td className="px-4 py-3">
                    <RiskBadge risk={row.noShowRisk} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
