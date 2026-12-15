import { Sparkles } from "lucide-react";

export function AiStatus({ secondsAgo, active = true }: { secondsAgo: number; active?: boolean }) {
  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted-foreground">
      <span className="inline-flex items-center gap-1.5 font-semibold text-info">
        <Sparkles className="size-3.5" aria-hidden />
        AI PREDICTION
      </span>
      <span>Updated {secondsAgo} seconds ago</span>
      <span className="inline-flex items-center gap-1.5">
        <span
          className={active ? "size-1.5 rounded-full bg-success" : "size-1.5 rounded-full bg-muted-foreground"}
          aria-hidden
        />
        {active ? "Prediction engine active" : "Prediction engine offline"}
      </span>
    </div>
  );
}
