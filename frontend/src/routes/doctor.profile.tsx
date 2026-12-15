import { createFileRoute } from "@tanstack/react-router";
import { LanguageSwitch } from "@/components/brand/LanguageSwitch";
import { StatusDot } from "@/components/ui-kit/Badge";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { doctorService } from "@/services/doctorService";

export const Route = createFileRoute("/doctor/profile")({
  head: () => ({
    meta: [
      { title: "Doctor profile — SmartLine AI" },
      { name: "description", content: "Your department, consulting room, availability and OPD slot pattern." },
      { property: "og:title", content: "Doctor profile — SmartLine AI" },
      { property: "og:description", content: "Department, room and consulting slots used by the queue engine." },
    ],
  }),
  component: DoctorProfile,
});

function DoctorProfile() {
  const { user } = useAuth();
  const { data, loading, error, reload } = useAsync(
    () => doctorService.getDoctor(user?.linkedId ?? ""),
    [user?.linkedId],
  );

  if (loading) return <SkeletonRows rows={3} />;
  if (error || !data) return <ErrorState title="Your profile could not be loaded." onRetry={reload} />;

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Profile</h1>
      </header>

      <Card>
        <CardHeader
          title={data.name}
          description={`${data.qualification} · ${data.departmentName}`}
          action={<StatusDot tone={data.status === "break" ? "warning" : "success"} label={data.room} />}
        />
        <CardBody>
          <dl className="divide-y divide-border">
            <Row label="Average consultation" value={`${data.avgConsultationMinutes} min`} />
            <Row label="Lifetime average" value={`${data.lifetimeAvgMinutes} min`} />
            <Row label="Patient satisfaction" value={`${data.satisfaction} / 5`} />
            <Row label="Consulting slots" value={data.slots.join(", ")} />
          </dl>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title="Language" description="Preferred language for queue screens." />
        <CardBody>
          <LanguageSwitch />
        </CardBody>
      </Card>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="grid grid-cols-[minmax(0,1fr)_auto] gap-4 py-3">
      <dt className="text-sm text-muted-foreground">{label}</dt>
      <dd className="text-right text-sm font-semibold text-foreground">{value}</dd>
    </div>
  );
}
