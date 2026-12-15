import type { ComponentProps } from "react";
import { cn } from "@/lib/utils";

export function Skeleton({ className, ...props }: ComponentProps<"div">) {
  return <div className={cn("animate-pulse rounded-lg bg-muted", className)} {...props} />;
}

export function SkeletonPrediction() {
  return (
    <div className="rounded-2xl border border-border bg-card p-6 shadow-card">
      <Skeleton className="h-4 w-28" />
      <Skeleton className="mt-6 h-16 w-44" />
      <Skeleton className="mt-3 h-4 w-56" />
      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3">
        <Skeleton className="h-14" />
        <Skeleton className="h-14" />
        <Skeleton className="h-14" />
      </div>
    </div>
  );
}

export function SkeletonRows({ rows = 4, className }: { rows?: number; className?: string }) {
  return (
    <div className={cn("space-y-3", className)}>
      {Array.from({ length: rows }).map((_, index) => (
        <Skeleton key={index} className="h-16 w-full" />
      ))}
    </div>
  );
}

export function SkeletonChart() {
  return <Skeleton className="h-64 w-full" />;
}
