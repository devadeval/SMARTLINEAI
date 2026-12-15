import { Activity } from "lucide-react";
import { cn } from "@/lib/utils";

export function Logo({ className, inverted = false }: { className?: string; inverted?: boolean }) {
  return (
    <span className={cn("inline-flex items-center gap-2.5", className)}>
      <span
        className={cn(
          "grid size-9 place-items-center rounded-xl",
          inverted ? "bg-navy-foreground text-navy" : "bg-primary text-primary-foreground",
        )}
        aria-hidden
      >
        <Activity className="size-5" />
      </span>
      <span className="flex flex-col leading-none">
        <span
          className={cn(
            "text-[15px] font-bold tracking-tight",
            inverted ? "text-navy-foreground" : "text-foreground",
          )}
        >
          SmartLine AI
        </span>
        <span
          className={cn(
            "mt-0.5 text-[11px] font-medium",
            inverted ? "text-navy-foreground/70" : "text-muted-foreground",
          )}
        >
          OPD Queue Intelligence
        </span>
      </span>
    </span>
  );
}
