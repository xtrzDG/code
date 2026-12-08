import { notFound } from "next/navigation";

import { OperatorCard } from "@/components/legal/OperatorNotice";
import { getI18n } from "@/i18n/server";
import { isCabinetLanguage } from "@/i18n/config";
import type { Translator } from "@/i18n/translate";
import { legalPath } from "@/lib/publicSite/paths";

import { ContactDetails } from "./ContactDetails";
import { loadDpaText, loadLegalOverview, loadLegalText, loadSupportContacts, type LegalTextKind } from "./legalData";
import { LegalShell } from "./LegalShell";
import { LegalText } from "./LegalText";

/** The documents that name the service's operator above their text: whom the reader contracts with. */
const OPERATOR_FIRST: ReadonlySet<LegalTextKind> = new Set<LegalTextKind>(["terms", "privacy"]);

function Unavailable({ t }: { t: Translator["t"] }) {
  return (
    <p className="rounded-2xl border border-line bg-surface p-6 text-sm text-ink-muted" role="status">
      {t("legalPages.unavailable")}
    </p>
  );
}

/**
 * "/ru/terms", "/es/privacy", "/en/security": the text in force, from GET
 * /v1/legal/{kind}, in the page's language when a translation of that
 * version exists (with the courtesy translation's note), else in English.
 */
export async function LegalDocumentScreen({ locale, kind }: { locale: string; kind: LegalTextKind }) {
  if (!isCabinetLanguage(locale)) {
    notFound();
  }
  const [translator, overview, document] = await Promise.all([getI18n(), loadLegalOverview(), loadLegalText(kind, locale)]);
  const isDraft = (overview?.is_draft ?? true) || (document?.is_draft ?? false);
  return (
    <LegalShell t={translator.t} locale={locale} page={kind} isDraft={isDraft}>
      {document ? (
        <LegalText
          translator={translator}
          title={document.title}
          text={document.text}
          language={document.language}
          upcomingVersion={document.upcoming_version ?? null}
          operator={OPERATOR_FIRST.has(kind) ? <OperatorCard t={translator.t} /> : null}
          englishHref={legalPath("en", kind)}
        />
      ) : (
        <Unavailable t={translator.t} />
      )}
    </LegalShell>
  );
}

/** "/ru/dpa": the data processing agreement in force (DPA_DOCUMENT_VERSION). */
export async function DpaScreen({ locale }: { locale: string }) {
  if (!isCabinetLanguage(locale)) {
    notFound();
  }
  const [translator, overview] = await Promise.all([getI18n(), loadLegalOverview()]);
  const dpa = overview ? await loadDpaText(overview.dpa_version, locale) : null;
  return (
    <LegalShell t={translator.t} locale={locale} page="dpa" isDraft={overview?.is_draft ?? true}>
      {dpa ? (
        <LegalText
          translator={translator}
          title={dpa.title}
          text={dpa.text}
          language={dpa.language}
          lead={translator.t("legalPages.dpaLead")}
          englishHref={legalPath("en", "dpa")}
        />
      ) : (
        <Unavailable t={translator.t} />
      )}
    </LegalShell>
  );
}

/** "/ru/contact": who provides the service and how to reach a person. */
export async function ContactScreen({ locale }: { locale: string }) {
  if (!isCabinetLanguage(locale)) {
    notFound();
  }
  const [translator, overview, contacts] = await Promise.all([getI18n(), loadLegalOverview(), loadSupportContacts()]);
  return (
    <LegalShell t={translator.t} locale={locale} page="contact" isDraft={overview?.is_draft ?? true}>
      <ContactDetails translator={translator} operator={overview?.operator ?? null} contacts={contacts} />
    </LegalShell>
  );
}
