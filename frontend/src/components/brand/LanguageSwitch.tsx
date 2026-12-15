import { useI18n } from "@/hooks/useI18n";
import { cn } from "@/lib/utils";

export function LanguageSwitch({ className }: { className?: string }) {
  const { language, setLanguage } = useI18n();

  return (
    <div
      className={cn("inline-flex rounded-lg border border-border bg-surface p-0.5", className)}
      role="group"
      aria-label="Language"
    >
      {(["en", "ta"] as const).map((code) => (
        <button
          key={code}
          type="button"
          onClick={() => setLanguage(code)}
          aria-pressed={language === code}
          className={cn(
            "rounded-md px-2.5 py-1 text-xs font-semibold transition-colors",
            language === code
              ? "bg-primary text-primary-foreground"
              : "text-muted-foreground hover:text-foreground",
            code === "ta" && "ta",
          )}
        >
          {code === "en" ? "EN" : "தமிழ்"}
        </button>
      ))}
    </div>
  );
}
