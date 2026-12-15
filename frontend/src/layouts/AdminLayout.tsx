import { Link, Outlet, useRouterState } from "@tanstack/react-router";
import {
  Bell,
  Building2,
  CalendarRange,
  ChartNoAxesCombined,
  LayoutDashboard,
  LogOut,
  Menu,
  MonitorPlay,
  PanelsTopLeft,
  Settings,
  Stethoscope,
  UserX,
} from "lucide-react";
import { useState } from "react";
import { LanguageSwitch } from "@/components/brand/LanguageSwitch";
import { Logo } from "@/components/brand/Logo";
import { Button } from "@/components/ui-kit/Button";
import { useAuth } from "@/hooks/useAuth";
import { cn } from "@/lib/utils";
import { RoleGuard } from "./RoleGuard";

const nav = [
  { to: "/admin", label: "Dashboard", icon: LayoutDashboard, exact: true },
  { to: "/admin/queue", label: "Live Queue", icon: PanelsTopLeft, exact: false },
  { to: "/admin/no-shows", label: "No-Show Management", icon: UserX, exact: false },
  { to: "/admin/doctors", label: "Doctors", icon: Stethoscope, exact: false },
  { to: "/admin/departments", label: "Departments", icon: Building2, exact: false },
  { to: "/admin/analytics", label: "Analytics", icon: ChartNoAxesCombined, exact: false },
  { to: "/admin/appointments", label: "Appointments", icon: CalendarRange, exact: false },
  { to: "/admin/notifications", label: "Notifications", icon: Bell, exact: false },
  { to: "/admin/settings", label: "Settings", icon: Settings, exact: false },
] as const;

export function AdminLayout() {
  const { user, signOut } = useAuth();
  const [open, setOpen] = useState(false);
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const isActive = (to: string, exact?: boolean) => (exact ? pathname === to : pathname.startsWith(to));

  return (
    <RoleGuard role="admin">
      <div className="min-h-screen bg-background lg:flex">
        <aside
          className={cn(
            "fixed inset-y-0 left-0 z-40 w-64 shrink-0 border-r border-border bg-surface transition-transform lg:static lg:translate-x-0",
            open ? "translate-x-0" : "-translate-x-full",
          )}
        >
          <div className="flex h-16 items-center border-b border-border px-4">
            <Link to="/admin" onClick={() => setOpen(false)}>
              <Logo />
            </Link>
          </div>
          <nav aria-label="Admin" className="space-y-0.5 overflow-y-auto p-3">
            {nav.map((item) => (
              <Link
                key={item.to}
                to={item.to}
                onClick={() => setOpen(false)}
                className={cn(
                  "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors",
                  isActive(item.to, item.exact)
                    ? "bg-primary-soft text-primary"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground",
                )}
              >
                <item.icon className="size-4 shrink-0" aria-hidden />
                <span className="truncate">{item.label}</span>
              </Link>
            ))}
            <Link
              to="/display"
              className="mt-2 flex items-center gap-3 rounded-xl border border-border px-3 py-2.5 text-sm font-medium text-muted-foreground hover:text-foreground"
            >
              <MonitorPlay className="size-4 shrink-0" aria-hidden />
              Public display
            </Link>
          </nav>
        </aside>

        {open ? (
          <button
            type="button"
            aria-label="Close navigation"
            className="fixed inset-0 z-30 bg-navy/30 lg:hidden"
            onClick={() => setOpen(false)}
          />
        ) : null}

        <div className="min-w-0 flex-1">
          <header className="sticky top-0 z-20 flex h-16 items-center gap-3 border-b border-border bg-surface px-4 sm:px-6">
            <Button
              variant="ghost"
              size="icon"
              className="lg:hidden"
              aria-label="Open navigation"
              onClick={() => setOpen(true)}
            >
              <Menu aria-hidden />
            </Button>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold text-foreground">Hospital Operations</p>
              <p className="truncate text-xs text-muted-foreground">
                {user?.name} · Administrator · Coimbatore
              </p>
            </div>
            <LanguageSwitch className="hidden sm:inline-flex" />
            <Button variant="ghost" size="icon" aria-label="Sign out" asChild>
              <Link to="/" onClick={signOut}>
                <LogOut aria-hidden />
              </Link>
            </Button>
          </header>

          <main className="p-4 sm:p-6">
            <Outlet />
          </main>
        </div>
      </div>
    </RoleGuard>
  );
}
