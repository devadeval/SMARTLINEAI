import { createFileRoute, Link } from "@tanstack/react-router";
import {
  ArrowRight,
  BarChart3,
  Bell,
  BrainCircuit,
  CheckCircle2,
  Languages,
  ShieldCheck,
  Stethoscope,
  Timer,
} from "lucide-react";
import { LanguageSwitch } from "@/components/brand/LanguageSwitch";
import { Logo } from "@/components/brand/Logo";
import { Button } from "@/components/ui-kit/Button";
import { Badge } from "@/components/ui-kit/Badge";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "SmartLine AI — Intelligent OPD Queue Management" },
      {
        name: "description",
        content:
          "AI-powered OPD queue prediction for Tamil Nadu hospitals. Patients see accurate wait times, doctors keep a clear queue, admins spot bottlenecks early.",
      },
      { property: "og:title", content: "SmartLine AI — Know when your turn is coming" },
      {
        property: "og:description",
        content:
          "Reducing patient waiting time through AI-powered queue prediction and smart hospital operations.",
      },
    ],
  }),
  component: Landing,
});

const steps = [
  {
    icon: Timer,
    title: "Book or walk in",
    body: "Patients pick a department, doctor and slot, and receive a digital token instantly.",
  },
  {
    icon: BrainCircuit,
    title: "The engine predicts",
    body: "Consultation pace, no-show risk and live queue movement are combined into one wait estimate.",
  },
  {
    icon: Bell,
    title: "Everyone stays informed",
    body: "Patients get updates when the estimate changes; staff see slowdowns before they become queues.",
  },
];

const features = [
  {
    icon: BrainCircuit,
    title: "AI-powered prediction",
    body: "An ensemble of gradient boosting, time-series and sequence models produces a wait estimate with a confidence range — not a fixed guess.",
  },
  {
    icon: Timer,
    title: "Live queue tracking",
    body: "Token position, patients ahead and queue velocity update through the session so patients can plan their time.",
  },
  {
    icon: Stethoscope,
    title: "Doctor workflow",
    body: "One screen: current patient, next patient, and large call/complete controls. No training required.",
  },
  {
    icon: BarChart3,
    title: "Hospital analytics",
    body: "Department comparison, doctor utilisation, no-show trends and prediction accuracy in one operations view.",
  },
  {
    icon: Languages,
    title: "Tamil and English",
    body: "Queue screens are prepared for bilingual delivery so every patient reads their token in a familiar language.",
  },
  {
    icon: ShieldCheck,
    title: "Trust and transparency",
    body: "SmartLine AI handles queues only — no medical records, prescriptions or diagnoses ever enter the system.",
  },
];

function Landing() {
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto grid max-w-6xl grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-4 py-4 sm:px-6">
          <Logo />
          <div className="flex shrink-0 items-center gap-2">
            <LanguageSwitch className="hidden sm:inline-flex" />
            <Button asChild variant="outline" size="sm">
              <Link to="/login">Sign in</Link>
            </Button>
          </div>
        </div>
      </header>

      <main>
        <section className="mx-auto max-w-6xl px-4 py-14 sm:px-6 sm:py-20">
          <div className="grid gap-12 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.95fr)] lg:items-center">
            <div>
              <Badge tone="info">Intelligent OPD Queue Management</Badge>
              <h1 className="mt-5 text-4xl font-bold leading-[1.08] text-foreground sm:text-5xl lg:text-6xl">
                Know when your turn is coming.
              </h1>
              <p className="mt-5 max-w-xl text-lg leading-relaxed text-muted-foreground">
                AI-powered OPD queue prediction that helps patients spend less time waiting and helps
                hospitals operate more efficiently.
              </p>
              <p className="ta mt-2 text-base text-muted-foreground">
                உங்கள் காத்திருப்பு நேரத்தை முன்கூட்டியே அறியுங்கள்.
              </p>

              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                <Button asChild size="lg">
                  <Link to="/login">
                    Book an Appointment
                    <ArrowRight aria-hidden />
                  </Link>
                </Button>
                <Button asChild variant="outline" size="lg">
                  <Link to="/display">View Queue</Link>
                </Button>
              </div>

              <dl className="mt-10 grid max-w-lg grid-cols-3 gap-4 border-t border-border pt-6">
                {[
                  { label: "AI Prediction Engine", value: "Active" },
                  { label: "Departments live", value: "5" },
                  { label: "Ensemble Models", value: "4" },
                ].map((item) => (
                  <div key={item.label}>
                    <dt className="text-xs text-muted-foreground">{item.label}</dt>
                    <dd className="num mt-1 text-2xl font-bold text-foreground">{item.value}</dd>
                  </div>
                ))}
              </dl>
            </div>

            <HeroPanel />
          </div>
        </section>

        <section className="border-y border-border bg-surface">
          <div className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
            <h2 className="text-2xl font-semibold text-foreground">How SmartLine AI works</h2>
            <div className="mt-8 grid gap-6 md:grid-cols-3">
              {steps.map((step, index) => (
                <div key={step.title}>
                  <span className="num text-sm font-semibold text-primary">0{index + 1}</span>
                  <h3 className="mt-2 flex items-center gap-2 text-base font-semibold text-foreground">
                    <step.icon className="size-4 text-primary" aria-hidden />
                    {step.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{step.body}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
          <h2 className="text-2xl font-semibold text-foreground">Built for the whole OPD</h2>
          <div className="mt-8 grid gap-x-10 gap-y-8 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((feature) => (
              <div key={feature.title}>
                <span className="grid size-10 place-items-center rounded-xl bg-primary-soft text-primary">
                  <feature.icon className="size-5" aria-hidden />
                </span>
                <h3 className="mt-3 text-base font-semibold text-foreground">{feature.title}</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-muted-foreground">{feature.body}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="border-t border-border bg-surface">
          <div className="mx-auto grid max-w-6xl gap-6 px-4 py-14 sm:px-6 md:grid-cols-[minmax(0,1fr)_auto] md:items-center">
            <div>
              <h2 className="text-2xl font-semibold text-foreground">
                Ready to shorten the wait at your hospital?
              </h2>
              <p className="mt-2 max-w-xl text-sm text-muted-foreground">
                Sign in with a patient, doctor or administrator account to explore each role.
              </p>
            </div>
            <Button asChild size="lg" className="justify-self-start md:justify-self-end">
              <Link to="/login">Get started</Link>
            </Button>
          </div>
        </section>
      </main>

      <footer className="border-t border-border bg-background">
        <div className="mx-auto flex max-w-6xl flex-col gap-2 px-4 py-8 text-sm text-muted-foreground sm:px-6">
          <Logo />
          <p className="mt-2">
            SmartLine AI · OPD queue management and prediction for Tamil Nadu hospitals. Not a medical
            records system.
          </p>
        </div>
      </footer>
    </div>
  );
}

/** Dashboard-inspired hero visual, not decorative AI artwork. */
function HeroPanel() {
  const upcoming = [
    { token: "C-019", eta: "10:42 AM" },
    { token: "C-020", eta: "10:48 AM" },
    { token: "C-021", eta: "10:54 AM" },
  ];

  return (
    <div className="rounded-3xl border border-border bg-card p-5 shadow-lift sm:p-6">
      <div className="flex items-center justify-between text-xs font-medium text-muted-foreground">
        <span>General Medicine · Room 3</span>
        <span className="inline-flex items-center gap-1.5">
          <span className="size-1.5 rounded-full bg-success" aria-hidden />
          Live
        </span>
      </div>

      <div className="mt-5">
        <p className="text-sm text-muted-foreground">Estimated wait for token C-024</p>
        <p className="num mt-1 flex items-baseline gap-2 text-5xl font-bold text-foreground">
          19<span className="text-xl font-semibold text-muted-foreground">min</span>
        </p>
        <p className="num mt-1 text-sm text-muted-foreground">Multi-Model Dynamic Ensemble</p>
      </div>

      <div className="mt-5 flex items-center gap-2" aria-hidden>
        {[0, 1, 2, 3, 4].map((i) => (
          <div key={i} className="flex flex-1 items-center last:flex-none">
            <span
              className={
                i === 4 ? "size-4 rounded-full bg-primary ring-4 ring-primary-soft" : "size-3 rounded-full bg-border-strong"
              }
            />
            {i === 4 ? null : <span className="h-0.5 flex-1 bg-border" />}
          </div>
        ))}
      </div>
      <p className="mt-3 text-sm text-muted-foreground">4 patients ahead · queue moving fast</p>

      <ul className="mt-5 divide-y divide-border border-t border-border">
        {upcoming.map((item) => (
          <li key={item.token} className="flex items-center justify-between py-2.5 text-sm">
            <span className="num font-semibold text-foreground">{item.token}</span>
            <span className="num text-muted-foreground">{item.eta}</span>
          </li>
        ))}
      </ul>

      <p className="mt-4 inline-flex items-center gap-1.5 text-xs text-muted-foreground">
        <CheckCircle2 className="size-3.5 text-success" aria-hidden />Live OPD queue synchronization active
      </p>
    </div>
  );
}
