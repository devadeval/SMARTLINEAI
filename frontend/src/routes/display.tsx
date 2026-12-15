import { createFileRoute } from "@tanstack/react-router";
import { useAsync } from "@/hooks/useAsync";
import { queueService } from "@/services/queueService";
import { Skeleton } from "@/components/ui-kit/Skeleton";
import { ErrorState } from "@/components/ui-kit/States";
import { speedLabels } from "@/utils/format";

export const Route = createFileRoute("/display")({
  head: () => ({
    meta: [
      { title: "Live OPD Queue — SmartLine AI" },
      { name: "description", content: "Public waiting-area display showing the token now being served and the tokens coming up next." },
      { property: "og:title", content: "Live OPD Queue — SmartLine AI" },
      { property: "og:description", content: "Now serving, up next and current queue speed for the OPD waiting area." },
    ],
  }),
  component: DisplayScreen,
});

function DisplayScreen() {
  const { data, loading, error, reload } = useAsync(() => queueService.getDisplayQueue());

  return (
    <div className="min-h-screen bg-navy px-6 py-8 text-navy-foreground sm:px-10">
      <header className="flex flex-wrap items-end justify-between gap-4 border-b border-navy-foreground/20 pb-6">
        <div>
          <p className="text-xl font-bold tracking-tight sm:text-2xl">SMARTLINE AI</p>
          <p className="text-base text-navy-foreground/70 sm:text-lg">LIVE OPD QUEUE</p>
        </div>
        <p className="ta text-lg text-navy-foreground/70 sm:text-xl">அறை எண் 3-க்கு வரவும்</p>
      </header>

      {loading ? (
        <div className="mt-10 space-y-6">
          <Skeleton className="h-52 w-full bg-navy-foreground/10" />
          <Skeleton className="h-40 w-full bg-navy-foreground/10" />
        </div>
      ) : error || !data ? (
        <div className="mt-16">
          <ErrorState onRetry={reload} />
        </div>
      ) : (
        <div className="mt-10 grid gap-10 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
          <section>
            <p className="text-lg font-semibold uppercase tracking-[0.2em] text-navy-foreground/60">
              Now serving
            </p>
            <p className="num mt-3 text-[6rem] font-bold leading-none sm:text-[9rem]">{data.nowServing}</p>
            <p className="mt-3 text-2xl font-semibold text-navy-foreground/80 sm:text-3xl">{data.room}</p>
            <p className="mt-1 text-lg text-navy-foreground/60">{data.departmentName} · {data.doctorName}</p>
          </section>

          <section>
            <p className="text-lg font-semibold uppercase tracking-[0.2em] text-navy-foreground/60">
              Up next
            </p>
            <ul className="mt-4 divide-y divide-navy-foreground/15">
              {data.entries.slice(0, 4).map((entry, index) => (
                <li key={entry.tokenNumber} className="flex items-center justify-between py-4">
                  <span className="num text-4xl font-bold sm:text-5xl">{entry.tokenNumber}</span>
                  <span className="num text-2xl text-navy-foreground/70 sm:text-3xl">
                    ~{data.entries[0] ? formatEta(index, data.minutesPerPatient) : ""}
                  </span>
                </li>
              ))}
            </ul>

            <div className="mt-8 grid grid-cols-2 gap-4">
              <div className="rounded-2xl bg-navy-foreground/10 px-5 py-4">
                <p className="text-sm uppercase tracking-wide text-navy-foreground/60">Queue speed</p>
                <p className="mt-1 text-3xl font-bold uppercase">{speedLabels[data.queueSpeed]}</p>
              </div>
              <div className="rounded-2xl bg-navy-foreground/10 px-5 py-4">
                <p className="text-sm uppercase tracking-wide text-navy-foreground/60">Average wait</p>
                <p className="num mt-1 text-3xl font-bold">{data.averageWaitMinutes} min</p>
              </div>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

function formatEta(index: number, minutesPerPatient: number) {
  const base = new Date();
  base.setMinutes(base.getMinutes() + minutesPerPatient * (index + 1));
  return base.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
}
