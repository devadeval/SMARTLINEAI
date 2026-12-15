import { createFileRoute } from "@tanstack/react-router";
import { LanguageSwitch } from "@/components/brand/LanguageSwitch";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";
import { SkeletonRows } from "@/components/ui-kit/Skeleton";
import { ErrorState } from "@/components/ui-kit/States";
import { useAsync } from "@/hooks/useAsync";
import { useAuth } from "@/hooks/useAuth";
import { patientService } from "@/services/patientService";

export const Route = createFileRoute("/patient/profile")({
  head: () => ({
    meta: [
      { title: "Profile — SmartLine AI" },
      { name: "description", content: "Your contact details and language preference for SmartLine AI queue updates." },
      { property: "og:title", content: "Profile — SmartLine AI" },
      { property: "og:description", content: "Manage the details SmartLine AI uses to send you queue updates." },
    ],
  }),
  component: ProfilePage,
});

function ProfilePage() {
  const { user } = useAuth();
  const { data, loading, error, reload } = useAsync(
    () => patientService.getProfile(user?.linkedId ?? ""),
    [user?.linkedId],
  );

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Profile</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          SmartLine AI stores only what is needed to manage your queue.
        </p>
      </header>

      {loading ? (
        <SkeletonRows rows={3} />
      ) : error || !data ? (
        <ErrorState title="Your profile could not be loaded." onRetry={reload} />
      ) : (
        <Card>
          <CardHeader title={data.name} description={`${data.age} years · ${data.city}`} />
          <CardBody>
            <dl className="divide-y divide-border">
              <Row label="Phone" value={data.phone} />
              <Row label="Email" value={data.email ?? "Not provided"} />
              <Row label="City" value={data.city} />
              <Row label="Patient ID" value={data.id} />
            </dl>
          </CardBody>
        </Card>
      )}

      <Card>
        <CardHeader title="Language" description="Choose the language for queue screens." />
        <CardBody>
          <LanguageSwitch />
        </CardBody>
      </Card>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 py-3">
      <dt className="text-sm text-muted-foreground">{label}</dt>
      <dd className="num text-sm font-semibold text-foreground">{value}</dd>
    </div>
  );
}
