import { Button } from "@/components/ui";
import type { Translator } from "@/i18n/translate";
import { isCourtesyTranslation } from "@/lib/legalTranslation";

import { CourtesyTranslationNotice } from "./CourtesyTranslationNotice";

/**
 * Above a legal text in a dialog (the sign-in page's documents, the
 * cabinet's DPA): over a translation, the note that the English text binds
 * with a switch to it; over the English text the reader switched to, the
 * way back to the translation. Nothing over an English text read as such.
 */
export function CourtesyTranslationSwitch({
  t,
  servedLanguage,
  readsEnglish,
  onReadEnglish,
}: {
  t: Translator["t"];
  servedLanguage: string;
  readsEnglish: boolean;
  onReadEnglish: (readsEnglish: boolean) => void;
}) {
  if (isCourtesyTranslation(servedLanguage)) {
    return (
      <CourtesyTranslationNotice
        t={t}
        action={
          <Button size="sm" variant="secondary" onClick={() => onReadEnglish(true)}>
            {t("legalPages.document.translation.showEnglish")}
          </Button>
        }
      />
    );
  }
  return readsEnglish ? (
    <Button size="sm" variant="ghost" onClick={() => onReadEnglish(false)}>
      {t("legalPages.document.translation.showTranslation")}
    </Button>
  ) : null;
}
