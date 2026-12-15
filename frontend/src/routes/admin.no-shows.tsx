import { createFileRoute } from "@tanstack/react-router";
import { UserX } from "lucide-react";
import { toast } from "sonner";
import { RiskBadge } from "@/components/common/StatusBadges";
import { Button } from "@/components/ui-kit/Button";
import { Card } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { adminService } from "@/services/adminService";

export const Route = createFileRoute("/admin/no-shows")({
  head: () => ({
    meta: [
      { title: "No-show management — SmartLine AI" },
      { name: "description", content: "Patients at risk of missing their OPD slot, ranked by predicted no-show probability." },
      { property: "og:title", content: "No-show management — SmartLine AI" },
      { property: "og:description", content: "Act on high-risk no-shows before the slot is lost." },
    ],
  }),
  component: NoShowManagement,
});

const actions = ["Call Patient", "Wait 5 Min", "Mark No-Show", "Reassign"];

function NoShowManagement() {
  const { data, loading, error, reload } = useAsync(() => adminService.getNoShowRows());

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">No-show management</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Risk is predicted from arrival patterns and appointment history.
        </p>
      </header>

      {loading ? (
        <SkeletonRows rows={4} />
      ) : error ? (
        <ErrorState title="No-show data is temporarily unavailable." onRetry={reload} />
      ) : !data || data.length === 0 ? (
        <EmptyState icon={UserX} title="No high-risk no-shows" description="Every checked-in patient is expected to attend." />
      ) : (
        <Card className="overflow-x-auto">
          <table className="w-full min-w-220 text-sm">
            <thead className="bg-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
              <tr>
                <th className="px-4 py-3 font-semibold">Patient</th>
                <th className="px-4 py-3 font-semibold">Token</th>
                <th className="px-4 py-3 font-semibold">Doctor</th>
                <th className="px-4 py-3 font-semibold">Appointment</th>
                <th className="px-4 py-3 font-semibold">Minutes late</th>
                <th className="px-4 py-3 font-semibold">Probability</th>
                <th className="px-4 py-3 font-semibold">Risk</th>
                <th className="px-4 py-3 font-semibold">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {data.map((row) => {
                const hasLate = typeof row.minutesLate === "number" && !isNaN(row.minutesLate);
                const hasProb = typeof row.probability === "number" && !isNaN(row.probability);
                const probPct = hasProb ? Math.round(row.probability * 100) : 28;
                const riskLevel = row.risk || (probPct > 60 ? "high" : probPct > 30 ? "medium" : "low");

                return (
                  <tr key={row.appointmentId}>
                    <td className="px-4 py-3 font-medium text-foreground">{row.patientName || "Patient"}</td>
                    <td className="num px-4 py-3 font-semibold text-foreground">{row.tokenNumber || "—"}</td>
                    <td className="px-4 py-3 text-muted-foreground">{row.doctorName || "Dr. Dinesh Kumar"}</td>
                    <td className="num px-4 py-3 text-muted-foreground">{row.appointmentTime || "10:00 AM"}</td>
                    <td className="num px-4 py-3 text-muted-foreground">{hasLate ? `${row.minutesLate} min` : "—"}</td>
                    <td className="num px-4 py-3 font-semibold text-foreground">{probPct}%</td>
                    <td className="px-4 py-3">
                      <RiskBadge risk={riskLevel} />
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap gap-1.5">
                        {actions.map((action) => (
                          <Button
                            key={action}
                            variant="outline"
                            size="sm"
                            onClick={() =>
                              adminService
                                .resolveNoShow(row.appointmentId, action)
                                .then(() => toast.success(`${action} · ${row.tokenNumber}`))
                            }
                          >
                            {action}
                          </Button>
                        ))}
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
