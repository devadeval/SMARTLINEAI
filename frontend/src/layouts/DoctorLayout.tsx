import { Link, Outlet, useRouterState } from "@tanstack/react-router";
import { BarChart3, History, LayoutDashboard, ListOrdered, LogOut, User } from "lucide-react";
import { LanguageSwitch } from "@/components/brand/LanguageSwitch";
import { Logo } from "@/components/brand/Logo";
import { Button } from "@/components/ui-kit/Button";
import { useAuth } from "@/hooks/useAuth";
import { cn } from "@/lib/utils";
import { RoleGuard } from "./RoleGuard";

const nav = [
  { to: "/doctor", label: "Dashboard", icon: LayoutDashboard, exact: true },
  { to: "/doctor/queue", label: "Today's Queue", icon: ListOrdered, exact: false },
  { to: "/doctor/history", label: "History", icon: History, exact: false },
  { to: "/doctor/statistics", label: "Statistics", icon: BarChart3, exact: false },
  { to: "/doctor/profile", label: "Profile", icon: User, exact: false },
] as const;

export function DoctorLayout() {
  const { signOut } = useAuth();
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const isActive = (to: string, exact?: boolean) => (exact ? pathname === to : pathname.startsWith(to));

  return (
    <RoleGuard role="doctor">
      <div className="min-h-screen bg-background">
        <header className="sticky top-0 z-30 border-b border-border bg-surface">
          <div className="mx-auto grid max-w-5xl grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-4 py-3 sm:px-6">
            <Link to="/doctor" className="min-w-0">
              <Logo />
            </Link>
            <div className="flex shrink-0 items-center gap-2">
              <LanguageSwitch />
              <Button variant="ghost" size="icon" aria-label="Sign out" asChild>
                <Link to="/" onClick={signOut}>
                  <LogOut aria-hidden />
                </Link>
              </Button>
            </div>
          </div>
          <nav aria-label="Doctor" className="border-t border-border">
            <div className="mx-auto flex max-w-5xl gap-1 overflow-x-auto px-4 sm:px-6">
              {nav.map((item) => (
                <Link
                  key={item.to}
                  to={item.to}
                  className={cn(
                    "inline-flex items-center gap-2 whitespace-nowrap border-b-2 px-3 py-3 text-sm font-medium",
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

        <main className="mx-auto max-w-5xl px-4 py-6 sm:px-6">
          <Outlet />
        </main>
      </div>
    </RoleGuard>
  );
}
