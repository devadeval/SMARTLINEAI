import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { Shield, Stethoscope, User, CheckCircle2, ArrowLeft } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Logo } from "@/components/brand/Logo";
import { Button } from "@/components/ui-kit/Button";
import { Field, Input } from "@/components/ui-kit/Field";
import { useAuth, roleHome } from "@/hooks/useAuth";
import { authService } from "@/services/authService";
import { cn } from "@/lib/utils";
import type { Role } from "@/types";

export const Route = createFileRoute("/login")({
  head: () => ({
    meta: [
      { title: "Sign in & Register — SmartLine AI" },
      { name: "description", content: "Sign in or register for SmartLine AI OPD queue services." },
      { property: "og:title", content: "Sign in & Register — SmartLine AI" },
      { property: "og:description", content: "Access your OPD queue, today's patient list or hospital operations view." },
    ],
  }),
  component: LoginPage,
});

const roles: { value: Role; label: string; icon: typeof User; hint: string }[] = [
  { value: "patient", label: "Patient", icon: User, hint: "Track your token and wait time" },
  { value: "doctor", label: "Doctor", icon: Stethoscope, hint: "Run today's consultation queue" },
  { value: "admin", label: "Admin", icon: Shield, hint: "Hospital-wide operations" },
];

function LoginPage() {
  const { signIn } = useAuth();
  const navigate = useNavigate();

  // Mode: "signin" | "register"
  const [isRegisterMode, setIsRegisterMode] = useState(false);

  // Sign In State
  const [role, setRole] = useState<Role>("patient");
  const [identifier, setIdentifier] = useState("aravind.kumar@gmail.com");
  const [password, setPassword] = useState("Patient@123");
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  // Registration State
  const [regName, setRegName] = useState("");
  const [regEmail, setRegEmail] = useState("");
  const [regPhone, setRegPhone] = useState("");
  const [regPassword, setRegPassword] = useState("");
  const [regConfirmPassword, setRegConfirmPassword] = useState("");
  const [regAge, setRegAge] = useState("");
  const [regGender, setRegGender] = useState("M");
  const [regSubmitting, setRegSubmitting] = useState(false);
  const [regError, setRegError] = useState<string | null>(null);
  const [regSuccess, setRegSuccess] = useState<string | null>(null);

  function handleRoleChange(selectedRole: Role) {
    setRole(selectedRole);
    if (selectedRole === "patient") {
      setIdentifier("aravind.kumar@gmail.com");
      setPassword("Patient@123");
    } else if (selectedRole === "doctor") {
      setIdentifier("dinesh.kumar@smartline.ai");
      setPassword("Doctor@123");
    } else if (selectedRole === "admin") {
      setIdentifier("admin@smartline.ai");
      setPassword("Admin@123");
    }
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!identifier || !password) {
      setMessage("Please enter your email or phone number and password.");
      return;
    }
    setMessage(null);
    setSubmitting(true);
    try {
      await signIn(identifier, password, role);
      navigate({ to: roleHome[role] });
    } catch {
      setMessage("We couldn't sign you in. Please check your credentials and try again.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleRegisterSubmit(event: FormEvent) {
    event.preventDefault();
    setRegError(null);
    setRegSuccess(null);

    if (!regName.trim()) {
      setRegError("Full Name is required.");
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!regEmail.trim() || !emailRegex.test(regEmail.trim())) {
      setRegError("Please enter a valid email address.");
      return;
    }

    const cleanPhone = regPhone.trim();
    if (!cleanPhone || cleanPhone.length < 8) {
      setRegError("Please enter a valid phone number (at least 8 digits).");
      return;
    }

    if (!regPassword || regPassword.length < 6) {
      setRegError("Password must be at least 6 characters long.");
      return;
    }

    if (regPassword !== regConfirmPassword) {
      setRegError("Passwords do not match. Please verify your password.");
      return;
    }

    setRegSubmitting(true);
    try {
      await authService.registerPatient({
        name: regName.trim(),
        email: regEmail.trim(),
        phone: cleanPhone,
        password: regPassword,
        age: regAge ? parseInt(regAge, 10) : 30,
        gender: regGender || "M",
        city: "Coimbatore",
      });

      setRegSuccess("Account created successfully! Switching to sign in...");
      setRole("patient");
      setIdentifier(regEmail.trim());
      setPassword(regPassword);
      setMessage("Account created successfully. Please sign in below.");

      // Clear form and switch to sign in view
      setRegName("");
      setRegEmail("");
      setRegPhone("");
      setRegPassword("");
      setRegConfirmPassword("");
      setRegAge("");

      setTimeout(() => {
        setIsRegisterMode(false);
      }, 1200);
    } catch (err: any) {
      const errMsg = err?.message || "Registration failed. Please try again.";
      setRegError(errMsg);
    } finally {
      setRegSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto max-w-6xl px-4 py-4 sm:px-6">
          <Link to="/">
            <Logo />
          </Link>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center px-4 py-12">
        {!isRegisterMode ? (
          <>
            <h1 className="text-2xl font-semibold text-foreground">Sign in</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Choose your role to open the right SmartLine AI workspace.
            </p>

            <form onSubmit={handleSubmit} className="mt-8 space-y-5">
              <fieldset>
                <legend className="mb-2 text-sm font-medium text-foreground">I am a</legend>
                <div className="grid gap-2 sm:grid-cols-3">
                  {roles.map((item) => (
                    <button
                      key={item.value}
                      type="button"
                      onClick={() => handleRoleChange(item.value)}
                      aria-pressed={role === item.value}
                      className={cn(
                        "flex min-h-11 flex-col items-start gap-1 rounded-xl border px-3 py-2.5 text-left transition-colors",
                        role === item.value
                          ? "border-primary bg-primary-soft"
                          : "border-border bg-surface hover:bg-muted",
                      )}
                    >
                      <span className="inline-flex items-center gap-2 text-sm font-semibold text-foreground">
                        <item.icon className="size-4 text-primary" aria-hidden />
                        {item.label}
                      </span>
                      <span className="text-xs text-muted-foreground">{item.hint}</span>
                    </button>
                  ))}
                </div>
              </fieldset>

              <Field label="Email or phone number">
                {(id) => (
                  <Input
                    id={id}
                    value={identifier}
                    onChange={(e) => setIdentifier(e.target.value)}
                    autoComplete="username"
                    placeholder="name@example.in or +91 98420 11234"
                  />
                )}
              </Field>

              <Field label="Password">
                {(id) => (
                  <Input
                    id={id}
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    autoComplete="current-password"
                  />
                )}
              </Field>

              {message ? (
                <p role="alert" className={cn(
                  "rounded-xl px-3 py-2 text-sm",
                  message.includes("successfully") ? "bg-emerald-50 text-emerald-700 border border-emerald-200" : "bg-danger-soft text-danger"
                )}>
                  {message}
                </p>
              ) : null}

              <Button type="submit" size="lg" block disabled={submitting}>
                {submitting ? "Signing in…" : "Sign In"}
              </Button>

              <div className="flex items-center justify-between text-sm">
                <button
                  type="button"
                  className="text-primary hover:underline"
                  onClick={() => setMessage("Password reset instructions have been sent to your registered contact.")}
                >
                  Forgot password?
                </button>
                <button
                  type="button"
                  className="font-medium text-primary hover:underline"
                  onClick={() => {
                    setMessage(null);
                    setIsRegisterMode(true);
                  }}
                >
                  Create Account
                </button>
              </div>
            </form>

            <p className="mt-8 rounded-xl bg-muted px-4 py-3 text-xs text-muted-foreground">
              Demo accounts available above. Pick a role to auto-populate credentials.
            </p>
          </>
        ) : (
          <>
            <div className="flex items-center justify-between">
              <h1 className="text-2xl font-semibold text-foreground">Create Patient Account</h1>
              <span className="rounded-full bg-primary-soft px-3 py-1 text-xs font-semibold text-primary">
                Patient Self-Registration
              </span>
            </div>
            <p className="mt-1 text-sm text-muted-foreground">
              Register your details to book OPD appointments and track real-time queue tokens.
            </p>

            <form onSubmit={handleRegisterSubmit} className="mt-6 space-y-4">
              <Field label="Full Name *">
                {(id) => (
                  <Input
                    id={id}
                    value={regName}
                    onChange={(e) => setRegName(e.target.value)}
                    placeholder="e.g. Anitha Ramachandran"
                    required
                  />
                )}
              </Field>

              <Field label="Email Address *">
                {(id) => (
                  <Input
                    id={id}
                    type="email"
                    value={regEmail}
                    onChange={(e) => setRegEmail(e.target.value)}
                    placeholder="name@example.in"
                    required
                  />
                )}
              </Field>

              <Field label="Phone Number *">
                {(id) => (
                  <Input
                    id={id}
                    type="tel"
                    value={regPhone}
                    onChange={(e) => setRegPhone(e.target.value)}
                    placeholder="e.g. 9876543210"
                    required
                  />
                )}
              </Field>

              <div className="grid gap-3 sm:grid-cols-2">
                <Field label="Age (Years)">
                  {(id) => (
                    <Input
                      id={id}
                      type="number"
                      min="1"
                      max="120"
                      value={regAge}
                      onChange={(e) => setRegAge(e.target.value)}
                      placeholder="e.g. 32"
                    />
                  )}
                </Field>

                <Field label="Gender">
                  {(id) => (
                    <select
                      id={id}
                      value={regGender}
                      onChange={(e) => setRegGender(e.target.value)}
                      className="flex h-11 w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm text-foreground focus:border-primary focus:outline-none"
                    >
                      <option value="M">Male</option>
                      <option value="F">Female</option>
                      <option value="O">Other</option>
                    </select>
                  )}
                </Field>
              </div>

              <Field label="Password *">
                {(id) => (
                  <Input
                    id={id}
                    type="password"
                    value={regPassword}
                    onChange={(e) => setRegPassword(e.target.value)}
                    placeholder="At least 6 characters"
                    required
                  />
                )}
              </Field>

              <Field label="Confirm Password *">
                {(id) => (
                  <Input
                    id={id}
                    type="password"
                    value={regConfirmPassword}
                    onChange={(e) => setRegConfirmPassword(e.target.value)}
                    placeholder="Repeat password"
                    required
                  />
                )}
              </Field>

              {regError ? (
                <p role="alert" className="rounded-xl bg-danger-soft px-3 py-2 text-sm text-danger">
                  {regError}
                </p>
              ) : null}

              {regSuccess ? (
                <div role="status" className="flex items-center gap-2 rounded-xl bg-emerald-50 border border-emerald-200 px-3 py-2.5 text-sm text-emerald-700">
                  <CheckCircle2 className="size-4 shrink-0 text-emerald-600" />
                  <span>{regSuccess}</span>
                </div>
              ) : null}

              <Button type="submit" size="lg" block disabled={regSubmitting}>
                {regSubmitting ? "Creating Account…" : "Create Patient Account"}
              </Button>

              <div className="pt-2 text-center">
                <button
                  type="button"
                  className="inline-flex items-center gap-1.5 text-sm font-medium text-primary hover:underline"
                  onClick={() => {
                    setRegError(null);
                    setIsRegisterMode(false);
                  }}
                >
                  <ArrowLeft className="size-4" />
                  Already have an account? Sign In
                </button>
              </div>
            </form>
          </>
        )}
      </main>
    </div>
  );
}

