import type { ReactNode } from "react";

import { Alert } from "@/components/ui";
import type { Translator } from "@/i18n/translate";

/**
 * The note at the top of a translated legal text, in the reader's
 * language: a courtesy translation, the English text binds and prevails;
 * `action` leads to the English text (a link on a public page, a switch in
 * a dialog).
 */
export function CourtesyTranslationNotice({ t, action }: { t: Translator["t"]; action: ReactNode }) {
  return (
    <div data-testid="legal-courtesy-translation">
      <Alert tone="warning" title={t("legalPages.document.translation.title")} action={action}>
        {t("legalPages.document.translation.text")}
      </Alert>
    </div>
  );
}
