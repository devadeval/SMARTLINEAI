import { Gauge } from "lucide-react";
import { Badge } from "@/components/ui-kit/Badge";
import type { QueueSpeed } from "@/types";
import { speedLabels, speedTone } from "@/utils/format";

export function QueueVelocity({
  speed,
  minutesPerPatient,
}: {
  speed: QueueSpeed;
  minutesPerPatient?: number | null;
}) {
  const hasValue = typeof minutesPerPatient === "number" && !isNaN(minutesPerPatient) && minutesPerPatient > 0;
  const speedKey = speed || "normal";

  return (
    <div className="flex items-center gap-3 rounded-xl border border-border bg-surface px-4 py-3">
      <span className="grid size-9 shrink-0 place-items-center rounded-lg bg-muted text-muted-foreground">
        <Gauge className="size-4" aria-hidden />
      </span>
      <div className="min-w-0">
        <p className="text-xs font-medium text-muted-foreground">Queue speed</p>
        <div className="mt-1 flex flex-wrap items-center gap-2">
          <Badge tone={speedTone[speedKey] || "info"} dot>
            {(speedLabels[speedKey] || speedKey).toUpperCase()}
          </Badge>
          <span className="num text-sm font-semibold text-foreground">
            {hasValue ? `~${minutesPerPatient} min/patient` : "Queue speed unavailable"}
          </span>
        </div>
      </div>
    </div>
  );
}
