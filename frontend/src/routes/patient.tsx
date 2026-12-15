import { createFileRoute } from "@tanstack/react-router";
import { PatientLayout } from "@/layouts/PatientLayout";

export const Route = createFileRoute("/patient")({
  component: PatientLayout,
});
