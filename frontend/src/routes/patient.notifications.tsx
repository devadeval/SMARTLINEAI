import { createFileRoute } from "@tanstack/react-router";
import { Bell, CheckCheck } from "lucide-react";
import { Button } from "@/components/ui-kit/Button";
import { Card } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { EmptyState, ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { notificationService } from "@/services/notificationService";
import { cn } from "@/lib/utils";
import type { AppNotification } from "@/types";

export const Route = createFileRoute("/patient/notifications")({
  head: () => ({
    meta: [
      { title: "Notifications — SmartLine AI" },
      { name: "description", content: "Queue updates, token alerts and appointment reminders from SmartLine AI." },
      { property: "og:title", content: "Notifications — SmartLine AI" },
      { property: "og:description", content: "Stay informed when your token approaches or your wait estimate changes." },
    ],
  }),
  component: NotificationsPage,
});

const kindStyles: Record<AppNotification["kind"], string> = {
  info: "bg-info-soft text-info",
  success: "bg-success-soft text-success",
  warning: "bg-warning-soft text-warning",
  danger: "bg-danger-soft text-danger",
};

function NotificationsPage() {
  const { data, loading, error, reload } = useAsync(() => notificationService.list());

  return (
    <div className="space-y-6">
      <header className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3">
        <div className="min-w-0">
          <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Notifications</h1>
          <p className="mt-1 text-sm text-muted-foreground">Queue and appointment updates.</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => notificationService.markAllRead()}>
          <CheckCheck aria-hidden />
          Mark all read
        </Button>
      </header>

      {loading ? (
        <SkeletonRows rows={4} />
      ) : error ? (
        <ErrorState title="Notifications are temporarily unavailable." onRetry={reload} />
      ) : !data || data.length === 0 ? (
        <EmptyState icon={Bell} title="No notifications" description="Queue updates will appear here." />
      ) : (
        <ul className="space-y-3">
          {data.map((item) => (
            <li key={item.id}>
              <Card className={cn("p-4", !item.read && "border-primary/30")}>
                <div className="grid grid-cols-[auto_minmax(0,1fr)_auto] items-start gap-3">
                  <span className={cn("grid size-9 shrink-0 place-items-center rounded-xl", kindStyles[item.kind])}>
                    <Bell className="size-4" aria-hidden />
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-foreground">{item.title}</p>
                    <p className="mt-0.5 text-sm text-muted-foreground">{item.body}</p>
                  </div>
                  <span className="num shrink-0 text-xs text-muted-foreground">{item.createdAt}</span>
                </div>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
