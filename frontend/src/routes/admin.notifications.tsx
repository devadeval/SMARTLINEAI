import { createFileRoute } from "@tanstack/react-router";
import { Bell } from "lucide-react";
import { Card } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { notificationService } from "@/services/notificationService";

export const Route = createFileRoute("/admin/notifications")({
  head: () => ({
    meta: [
      { title: "Notifications — SmartLine AI" },
      { name: "description", content: "Messages sent to patients and staff about queue changes and delays." },
      { property: "og:title", content: "Notifications — SmartLine AI" },
      { property: "og:description", content: "Outbound queue notification log." },
    ],
  }),
  component: AdminNotifications,
});

function AdminNotifications() {
  const { data, loading, error, reload } = useAsync(() => notificationService.list());

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Notifications</h1>
        <p className="mt-1 text-sm text-muted-foreground">Messages sent by the queue engine today.</p>
      </header>

      {loading ? (
        <SkeletonRows rows={4} />
      ) : error ? (
        <ErrorState title="Notification log is temporarily unavailable." onRetry={reload} />
      ) : !data || data.length === 0 ? (
        <EmptyState icon={Bell} title="No notifications sent yet" />
      ) : (
        <Card className="divide-y divide-border">
          {data.map((item) => (
            <div key={item.id} className="grid grid-cols-[minmax(0,1fr)_auto] gap-4 p-4">
              <div className="min-w-0">
                <p className="text-sm font-semibold text-foreground">{item.title}</p>
                <p className="mt-0.5 text-sm text-muted-foreground">{item.body}</p>
              </div>
              <span className="num shrink-0 text-xs text-muted-foreground">{item.createdAt}</span>
            </div>
          ))}
        </Card>
      )}
    </div>
  );
}
