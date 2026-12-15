import { createFileRoute } from "@tanstack/react-router";
import { History } from "lucide-react";
import { AppointmentStatusBadge } from "@/components/common/StatusBadges";
import { Card } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { appointmentService } from "@/services/appointmentService";
import { appointmentTypeLabels } from "@/utils/format";

export const Route = createFileRoute("/doctor/history")({
  head: () => ({
    meta: [
      { title: "Consultation history — SmartLine AI" },
      { name: "description", content: "Completed, cancelled and missed consultations from your OPD queue." },
      { property: "og:title", content: "Consultation history — SmartLine AI" },
      { property: "og:description", content: "Queue outcomes for your past OPD sessions." },
    ],
  }),
  component: DoctorHistory,
});

function DoctorHistory() {
  const { user } = useAuth();
  const { data, loading, error, reload } = useAsync(
    () => appointmentService.listByDoctor(user?.linkedId ?? ""),
    [user?.linkedId],
  );

  const rows = (data ?? []).filter((a) => ["completed", "cancelled", "no_show"].includes(a.status));

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">History</h1>
        <p className="mt-1 text-sm text-muted-foreground">Queue outcomes only — no clinical information.</p>
      </header>

      {loading ? (
        <SkeletonRows rows={4} />
      ) : error ? (
        <ErrorState title="History is temporarily unavailable." onRetry={reload} />
      ) : rows.length === 0 ? (
        <EmptyState icon={History} title="No past consultations yet" description="Completed visits appear here." />
      ) : (
        <Card className="overflow-x-auto">
          <table className="w-full min-w-140 text-sm">
            <thead className="bg-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
              <tr>
                <th className="px-4 py-3 font-semibold">Token</th>
                <th className="px-4 py-3 font-semibold">Patient</th>
                <th className="px-4 py-3 font-semibold">Date</th>
                <th className="px-4 py-3 font-semibold">Type</th>
                <th className="px-4 py-3 font-semibold">Waited</th>
                <th className="px-4 py-3 font-semibold">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {rows.map((row) => (
                <tr key={row.id}>
                  <td className="num px-4 py-3 font-semibold text-foreground">{row.tokenNumber}</td>
                  <td className="px-4 py-3 text-foreground">{row.patientName}</td>
                  <td className="num px-4 py-3 text-muted-foreground">{row.appointmentDate}</td>
                  <td className="px-4 py-3 text-muted-foreground">
                    {appointmentTypeLabels[row.appointmentType]}
                  </td>
                  <td className="num px-4 py-3 text-muted-foreground">
                    {row.waitingTimeActual !== null ? `${row.waitingTimeActual} min` : "—"}
                  </td>
                  <td className="px-4 py-3">
                    <AppointmentStatusBadge status={row.status} />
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
