import type { ReactNode } from "react";

import { CourtesyTranslationNotice } from "@/components/legal/CourtesyTranslationNotice";
import { Alert } from "@/components/ui";
import { MarkdownDocument } from "@/components/workspace/MarkdownDocument";
import type { Translator } from "@/i18n/translate";
import { languageName } from "@/lib/format";
import { dateTimeFormat } from "@/lib/intl/formatters";
import { BINDING_LEGAL_LANGUAGE, isCourtesyTranslation } from "@/lib/legalTranslation";

/** A version's day ("2026-10-05") in the page's language: "5 October 2026". */
function legalDay(day: string, locale: string): string {
  return dateTimeFormat(locale, { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }).format(
    new Date(`${day}T00:00:00Z`),
  );
}

/**
 * One legal text: a courtesy translation's note first (the English text
 * binds; `englishHref` is the same page in English), its title as the
 * page's heading, `operator` (who the reader contracts with: the Terms and
 * the Privacy Policy), a note when it is in another language or a newer
 * version is already published, then the text.
 */
export function LegalText({
  translator,
  title,
  text,
  language,
  upcomingVersion = null,
  lead = null,
  operator = null,
  englishHref,
}: {
  translator: Translator;
  title: string;
  text: string;
  language: string;
  upcomingVersion?: string | null;
  lead?: string | null;
  operator?: ReactNode;
  englishHref: string;
}) {
  const { t, locale } = translator;
  return (
    <article className="space-y-5" data-testid="legal-text">
      {isCourtesyTranslation(language) ? (
        <CourtesyTranslationNotice
          t={t}
          action={
            // A plain link, a full load: the root layout (the page's lang,
            // the dictionary) belongs to the language, and a client-side
            // move to /en/… would keep this page's.
            <a
              href={englishHref}
              hrefLang={BINDING_LEGAL_LANGUAGE}
              className="text-sm font-medium text-accent underline-offset-4 hover:underline focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-focus"
            >
              {t("legalPages.document.translation.englishLink")}
            </a>
          }
        />
      ) : null}
      <h1 className="text-3xl font-semibold tracking-tight text-balance text-ink" lang={language}>
        {title}
      </h1>
      {lead ? <p className="text-base text-pretty text-ink-muted">{lead}</p> : null}
      {operator}
      {language !== locale ? (
        <Alert tone="info">{t("legalPages.document.otherLanguage", { language: languageName(language, locale) })}</Alert>
      ) : null}
      {upcomingVersion ? (
        <Alert tone="info">{t("legalPages.document.upcoming", { date: legalDay(upcomingVersion, locale) })}</Alert>
      ) : null}
      <MarkdownDocument source={text} lang={language} hideTitle className="text-base" />
    </article>
  );
}
