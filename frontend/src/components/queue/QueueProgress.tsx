import { cn } from "@/lib/utils";

/**
 * Horizontal queue progression. Adapts to any queue length returned by the
 * backend — the number of nodes is never hard-coded.
 */
export function QueueProgress({
  nowServing,
  yourToken,
  patientsAhead,
  completedRecently,
}: {
  nowServing: string;
  yourToken: string;
  patientsAhead: number;
  completedRecently?: { count: number; withinMinutes: number };
}) {
  const safeAhead = typeof patientsAhead === "number" && !isNaN(patientsAhead) ? Math.max(0, patientsAhead) : 0;
  const nodes = Math.min(Math.max(safeAhead + 1, 2), 8);
  const hiddenAhead = Math.max(safeAhead + 1 - nodes, 0);
  const displayServing = nowServing || "—";
  const displayYourToken = yourToken || "—";

  return (
    <div>
      <div className="flex items-center justify-between text-xs font-medium text-muted-foreground">
        <span>
          Now serving <span className="num font-semibold text-foreground">{displayServing}</span>
        </span>
        <span>
          You <span className="num font-semibold text-foreground">{displayYourToken}</span>
        </span>
      </div>

      <div className="mt-3 flex items-center" aria-hidden>
        {Array.from({ length: nodes }).map((_, index) => {
          const isYou = index === nodes - 1;
          return (
            <div key={index} className="flex flex-1 items-center last:flex-none">
              <span
                className={cn(
                  "size-3 shrink-0 rounded-full",
                  isYou ? "size-4 bg-primary ring-4 ring-primary-soft" : "bg-border-strong",
                )}
              />
              {isYou ? null : <span className="h-0.5 flex-1 bg-border" />}
            </div>
          );
        })}
      </div>

      <p className="mt-3 text-sm text-muted-foreground">
        <span className="num font-semibold text-foreground">{safeAhead}</span>{" "}
        {safeAhead === 1 ? "patient" : "patients"} ahead of you
        {hiddenAhead > 0 ? ` (${hiddenAhead} not shown)` : ""}.
        {completedRecently ? (
          <>
            {" "}
            {completedRecently.count} completed in the last {completedRecently.withinMinutes} minutes.
          </>
        ) : null}
      </p>
    </div>
  );
}
