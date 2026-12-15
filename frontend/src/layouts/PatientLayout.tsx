import { Link, Outlet, useRouterState } from "@tanstack/react-router";
import {
  Bell,
  CalendarDays,
  Home,
  ListOrdered,
  LogOut,
  MessageSquareHeart,
  Plus,
  User,
} from "lucide-react";
import { LanguageSwitch } from "@/components/brand/LanguageSwitch";
import { Logo } from "@/components/brand/Logo";
import { Button } from "@/components/ui-kit/Button";
import { useAuth } from "@/hooks/useAuth";
import { cn } from "@/lib/utils";
import { RoleGuard } from "./RoleGuard";

const nav = [
  { to: "/patient", label: "Dashboard", icon: Home, exact: true },
  { to: "/patient/book", label: "Book", icon: Plus, exact: false },
  { to: "/patient/queue", label: "My Queue", icon: ListOrdered, exact: false },
  { to: "/patient/appointments", label: "Appointments", icon: CalendarDays, exact: false },
  { to: "/patient/notifications", label: "Alerts", icon: Bell, exact: false },
  { to: "/patient/feedback", label: "Feedback", icon: MessageSquareHeart, exact: false },
  { to: "/patient/profile", label: "Profile", icon: User, exact: false },
] as const;

const mobileNav = [nav[0], nav[2], nav[3], nav[4], nav[6]];

export function PatientLayout() {
  const { user, signOut } = useAuth();
  const pathname = useRouterState({ select: (s) => s.location.pathname });

  const isActive = (to: string, exact?: boolean) =>
    exact ? pathname === to : pathname === to || pathname.startsWith(`${to}/`);

  return (
    <RoleGuard role="patient">
      <div className="min-h-screen bg-background">
        <header className="sticky top-0 z-30 border-b border-border bg-surface/95 backdrop-blur">
          <div className="mx-auto grid max-w-6xl grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-4 py-3 sm:px-6">
            <Link to="/patient" className="min-w-0">
              <Logo />
            </Link>
            <div className="flex shrink-0 items-center gap-2">
              <LanguageSwitch />
              <Button variant="ghost" size="icon" aria-label="Sign out" onClick={signOut} asChild>
                <Link to="/" onClick={signOut}>
                  <LogOut aria-hidden />
                </Link>
              </Button>
            </div>
          </div>

          <nav aria-label="Patient" className="hidden border-t border-border md:block">
            <div className="mx-auto flex max-w-6xl gap-1 overflow-x-auto px-4 sm:px-6">
              {nav.map((item) => (
                <Link
                  key={item.to}
                  to={item.to}
                  className={cn(
                    "inline-flex items-center gap-2 whitespace-nowrap border-b-2 px-3 py-3 text-sm font-medium transition-colors",
                    isActive(item.to, item.exact)
                      ? "border-primary text-primary"
                      : "border-transparent text-muted-foreground hover:text-foreground",
                  )}
                >
                  <item.icon className="size-4" aria-hidden />
                  {item.label}
                </Link>
              ))}
            </div>
          </nav>
        </header>

        <main className="mx-auto max-w-6xl px-4 pb-28 pt-6 sm:px-6 md:pb-12">
          <Outlet />
        </main>

        <nav
          aria-label="Patient mobile"
          className="fixed inset-x-0 bottom-0 z-30 border-t border-border bg-surface md:hidden"
        >
          <div className="grid grid-cols-5">
            {mobileNav.map((item) => (
              <Link
                key={item.to}
                to={item.to}
                className={cn(
                  "flex min-h-16 flex-col items-center justify-center gap-1 px-1 text-[11px] font-medium",
                  isActive(item.to, item.exact) ? "text-primary" : "text-muted-foreground",
                )}
              >
                <item.icon className="size-5" aria-hidden />
                <span className="truncate">{item.label}</span>
              </Link>
            ))}
          </div>
        </nav>

        <span className="sr-only">Signed in as {user?.name}</span>
      </div>
    </RoleGuard>
  );
}
