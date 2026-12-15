import { createFileRoute } from "@tanstack/react-router";
import { LanguageSwitch } from "@/components/brand/LanguageSwitch";
import { Card, CardBody, CardHeader } from "@/components/ui-kit/Card";

export const Route = createFileRoute("/admin/settings")({
  head: () => ({
    meta: [
      { title: "Settings — SmartLine AI" },
      { name: "description", content: "Hospital profile, queue thresholds and language settings for SmartLine AI." },
      { property: "og:title", content: "Settings — SmartLine AI" },
      { property: "og:description", content: "Configure queue thresholds and display language." },
    ],
  }),
  component: SettingsPage,
});

function SettingsPage() {
  return (
    <div className="max-w-3xl space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Settings</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Configuration is read-only in this build and will be served by the API.
        </p>
      </header>

      <Card>
        <CardHeader title="Hospital" description="Details shown on tokens and public displays." />
        <CardBody>
          <dl className="divide-y divide-border">
            <Row label="Hospital" value="Government OPD Centre, Coimbatore" />
            <Row label="Departments live" value="5" />
            <Row label="Time zone" value="Asia/Kolkata (IST)" />
            <Row label="Date format" value="DD/MM/YYYY" />
          </dl>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title="Queue thresholds" description="When the system flags a bottleneck." />
        <CardBody>
          <dl className="divide-y divide-border">
            <Row label="Fast queue" value="under 5 min per patient" />
            <Row label="Normal queue" value="5–8 min per patient" />
            <Row label="Slow queue" value="over 8 min per patient" />
            <Row label="Bottleneck alert" value="average wait above 30 min" />
          </dl>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title="Language" description="Default language for patient-facing screens." />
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
