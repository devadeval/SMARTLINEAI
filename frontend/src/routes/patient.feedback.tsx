import { createFileRoute } from "@tanstack/react-router";
import { Star } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui-kit/Button";
import { Card, CardBody } from "@/components/ui-kit/Card";
import { Field, Textarea } from "@/components/ui-kit/Field";
import { notificationService } from "@/services/notificationService";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/patient/feedback")({
  head: () => ({
    meta: [
      { title: "Feedback — SmartLine AI" },
      { name: "description", content: "Tell us how your OPD waiting experience was so hospitals can improve queue flow." },
      { property: "og:title", content: "Feedback — SmartLine AI" },
      { property: "og:description", content: "Rate your waiting experience in a few seconds." },
    ],
  }),
  component: FeedbackPage,
});

function FeedbackPage() {
  const [rating, setRating] = useState(0);
  const [comment, setComment] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [done, setDone] = useState(false);

  async function submit() {
    if (rating === 0) {
      toast.error("Please choose a rating first.");
      return;
    }
    setSubmitting(true);
    await notificationService.submitFeedback({ appointmentId: "APT-2418", rating, comment });
    setSubmitting(false);
    setDone(true);
    toast.success("Thank you for your feedback.");
  }

  return (
    <div className="mx-auto max-w-xl space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-foreground sm:text-3xl">Feedback</h1>
        <p className="mt-1 text-sm text-muted-foreground">Your last visit: Dr. Priyadharshini · 22/07/2026</p>
      </header>

      <Card>
        <CardBody className="space-y-6">
          <div>
            <p className="text-base font-medium text-foreground">How was your waiting experience?</p>
            <div className="mt-3 flex gap-2">
              {[1, 2, 3, 4, 5].map((value) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => setRating(value)}
                  aria-label={`${value} star${value > 1 ? "s" : ""}`}
                  aria-pressed={rating === value}
                  className={cn(
                    "grid size-12 place-items-center rounded-xl border transition-colors",
                    value <= rating ? "border-warning bg-warning-soft text-warning" : "border-border text-muted-foreground hover:bg-muted",
                  )}
                >
                  <Star className={cn("size-5", value <= rating && "fill-current")} aria-hidden />
                </button>
              ))}
            </div>
            {rating > 0 ? (
              <p className="mt-2 text-sm text-muted-foreground">You selected {rating} out of 5.</p>
            ) : null}
          </div>

          <Field label="Anything you'd like to add? (optional)">
            {(id) => (
              <Textarea
                id={id}
                rows={4}
                value={comment}
                onChange={(e) => setComment(e.target.value)}
                placeholder="For example: the queue moved faster than expected."
              />
            )}
          </Field>

          <Button size="lg" block onClick={submit} disabled={submitting || done}>
            {done ? "Feedback submitted" : submitting ? "Submitting…" : "Submit Feedback"}
          </Button>
        </CardBody>
      </Card>
    </div>
  );
}
