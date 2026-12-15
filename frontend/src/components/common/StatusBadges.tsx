import { Badge } from "@/components/ui-kit/Badge";
import type { AppointmentStatus, QueueSpeed, RiskLevel } from "@/types";
import { riskLabels, riskTone, speedLabels, speedTone, statusLabels, statusTone } from "@/utils/format";

export function AppointmentStatusBadge({ status }: { status: AppointmentStatus }) {
  return (
    <Badge tone={statusTone[status]} dot>
      {statusLabels[status]}
    </Badge>
  );
}

export function SpeedBadge({ speed }: { speed: QueueSpeed }) {
  return (
    <Badge tone={speedTone[speed]} dot>
      {speedLabels[speed]}
    </Badge>
  );
}

export function RiskBadge({ risk }: { risk: RiskLevel }) {
  return (
    <Badge tone={riskTone[risk]} dot>
      {riskLabels[risk]}
    </Badge>
  );
}
