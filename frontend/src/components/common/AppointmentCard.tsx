import { Link } from "@tanstack/react-router";
import { CalendarDays, Clock, Stethoscope } from "lucide-react";
import { AppointmentStatusBadge } from "@/components/common/StatusBadges";
import { Button } from "@/components/ui-kit/Button";
import { Card } from "@/components/ui-kit/Card";
import type { Appointment } from "@/types";
import { appointmentTypeLabels } from "@/utils/format";

export function AppointmentCard({
  appointment,
  showQueueLink = false,
}: {
  appointment: Appointment;
  showQueueLink?: boolean;
}) {
  return (
    <Card className="p-5">
      <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
        <div className="min-w-0">
          <p className="truncate text-base font-semibold text-foreground">{appointment.doctorName}</p>
          <p className="truncate text-sm text-muted-foreground">{appointment.departmentName}</p>
        </div>
        <AppointmentStatusBadge status={appointment.status} />
      </div>

      <dl className="mt-4 grid grid-cols-2 gap-x-4 gap-y-3 sm:grid-cols-4">
        <Meta icon={CalendarDays} label="Date" value={appointment.appointmentDate} />
        <Meta icon={Clock} label="Time" value={appointment.timeSlot} />
        <Meta label="Token" value={appointment.tokenNumber} mono />
        <Meta
          icon={Stethoscope}
          label="Type"
          value={appointmentTypeLabels[appointment.appointmentType]}
        />
      </dl>

      {showQueueLink ? (
        <div className="mt-5">
          <Button asChild variant="outline" size="sm">
            <Link to="/patient/queue">View queue</Link>
          </Button>
        </div>
      ) : null}
    </Card>
  );
}

function Meta({
  icon: Icon,
  label,
  value,
  mono,
}: {
  icon?: typeof Clock;
  label: string;
  value: string;
  mono?: boolean;
}) {
  return (
    <div className="min-w-0">
      <dt className="flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
        {Icon ? <Icon className="size-3.5 shrink-0" aria-hidden /> : null}
        {label}
      </dt>
      <dd className={`mt-0.5 truncate text-sm font-semibold text-foreground ${mono ? "num" : ""}`}>{value}</dd>
    </div>
  );
}
