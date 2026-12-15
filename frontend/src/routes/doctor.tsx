import { createFileRoute } from "@tanstack/react-router";
import { DoctorLayout } from "@/layouts/DoctorLayout";

export const Route = createFileRoute("/doctor")({
  component: DoctorLayout,
});
