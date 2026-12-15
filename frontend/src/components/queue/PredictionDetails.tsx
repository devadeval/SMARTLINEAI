import { ChevronDown } from "lucide-react";
import { useState } from "react";
import type { Prediction } from "@/types";

/**
 * Prediction transparency. Primarily useful for administrators and demos —
 * patients never need to read model internals to use SmartLine AI.
 */
export function PredictionDetails({ prediction }: { prediction: Prediction }) {
  const [open, setOpen] = useState(false);

  const rows = [
    { label: "XGBoost", value: `${prediction.xgboostPrediction} min` },
    { label: "Prophet", value: `${prediction.prophetPrediction} min` },
    { label: "LSTM", value: `${prediction.lstmPrediction} min` },
    {
      label: "Context adjustment",
      value: `${prediction.contextAdjustment >= 0 ? "+" : ""}${prediction.contextAdjustment} min`,
    },
  ];

  return (
    <div className="rounded-xl border border-border bg-surface">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left text-sm font-medium text-foreground"
      >
        AI Model Insights
        <ChevronDown
          className={`size-4 shrink-0 text-muted-foreground transition-transform ${open ? "rotate-180" : ""}`}
          aria-hidden
        />
      </button>

      {open ? (
        <div className="border-t border-border px-4 py-4">
          <div className="mb-3 rounded-lg bg-primary/10 p-2.5 text-xs text-primary font-medium">
            Adaptive multi-model prediction · Model signals are combined with operational context.
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-lg bg-muted px-3 py-2">
              <p className="text-xs text-muted-foreground">Final prediction</p>
              <p className="num text-lg font-bold text-foreground">{prediction.finalPrediction} min</p>
            </div>
            <div className="rounded-lg bg-muted px-3 py-2">
              <p className="text-xs text-muted-foreground">Confidence</p>
              <p className="num text-lg font-bold text-foreground">
                {Math.round(prediction.confidenceScore * 100)}%
              </p>
            </div>
          </div>

          <p className="mt-4 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
            Scenario detected
          </p>
          <p className="text-sm font-medium text-foreground">{prediction.scenarioDetected}</p>

          <p className="mt-4 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
            Model Signals Breakdown
          </p>

          <dl className="mt-2 divide-y divide-border">
            {rows.map((row) => (
              <div key={row.label} className="flex items-center justify-between py-2 text-sm">
                <dt className="text-muted-foreground">{row.label}</dt>
                <dd className="num font-semibold text-foreground">{row.value}</dd>
              </div>
            ))}
            <div className="flex items-center justify-between py-2 text-sm">
              <dt className="font-bold text-foreground">Final Ensemble</dt>
              <dd className="num font-bold text-primary">{prediction.finalPrediction} min</dd>
            </div>
          </dl>
        </div>
      ) : null}
    </div>
  );
}
