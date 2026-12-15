import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

export type Language = "en" | "ta";

/**
 * Lightweight localisation scaffold. Only the strings that patients read on
 * queue screens are translated today; the dictionary can be replaced with a
 * full i18n catalogue later without touching component code.
 */
const dictionary = {
  en: {
    "app.tagline": "Know when your turn is coming.",
    "queue.yourToken": "Your token",
    "queue.waitingTime": "Estimated wait",
    "queue.nextPatient": "Next patient",
    "queue.callToRoom": "Please come to Room 3",
    "queue.position": "Queue position",
    "queue.patientsAhead": "Patients ahead",
    "queue.nowServing": "Now serving",
    "queue.upNext": "Up next",
    "queue.speed": "Queue speed",
  },
  ta: {
    "app.tagline": "உங்கள் முறை எப்போது என்பதை அறியுங்கள்.",
    "queue.yourToken": "உங்கள் டோக்கன்",
    "queue.waitingTime": "காத்திருப்பு நேரம்",
    "queue.nextPatient": "அடுத்த நோயாளர்",
    "queue.callToRoom": "அறை எண் 3-க்கு வரவும்",
    "queue.position": "வரிசை நிலை",
    "queue.patientsAhead": "முன்னால் உள்ள நோயாளர்கள்",
    "queue.nowServing": "இப்போது சேவை",
    "queue.upNext": "அடுத்து",
    "queue.speed": "வரிசை வேகம்",
  },
} as const;

export type TranslationKey = keyof (typeof dictionary)["en"];

interface I18nContextValue {
  language: Language;
  setLanguage: (language: Language) => void;
  t: (key: TranslationKey) => string;
}

const I18nContext = createContext<I18nContextValue | null>(null);

const STORAGE_KEY = "smartline.language";

export function I18nProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>("en");

  useEffect(() => {
    const stored = window.localStorage.getItem(STORAGE_KEY);
    if (stored === "ta" || stored === "en") setLanguageState(stored);
  }, []);

  const setLanguage = useCallback((next: Language) => {
    setLanguageState(next);
    window.localStorage.setItem(STORAGE_KEY, next);
  }, []);

  const t = useCallback((key: TranslationKey) => dictionary[language][key] ?? dictionary.en[key], [language]);

  const value = useMemo(() => ({ language, setLanguage, t }), [language, setLanguage, t]);

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n() {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n must be used inside I18nProvider");
  return ctx;
}
