"use client";

import { useState } from "react";

import { api } from "@/api/client";
import { CATALOG_STALE_MS } from "@/api/catalog";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";
import { Alert, Button, ErrorState, LoadingRegion, Modal, SkeletonText } from "@/components/ui";
import { CourtesyTranslationSwitch } from "@/components/legal/CourtesyTranslationSwitch";
import { MarkdownDocument } from "@/components/workspace/MarkdownDocument";
import { useI18n } from "@/i18n/client";
import { languageName } from "@/lib/format";
import { BINDING_LEGAL_LANGUAGE } from "@/lib/legalTranslation";

/**
 * The agreement text in a dialog, in the interface language when it
 * exists. A translation is only for reading: it says so at the top, and the
 * owner can switch to the English text, which is the agreement accepted
 * (the acceptance names the version, whose English text binds).
 */
export function DpaReader({
  open,
  version,
  canConfirm,
  onClose,
  onConfirm,
}: {
  open: boolean;
  version: string;
  canConfirm: boolean;
  onClose: () => void;
  onConfirm: () => void;
}) {
  const { t, locale } = useI18n();
  const [readsEnglish, setReadsEnglish] = useState(false);
  const language = readsEnglish ? BINDING_LEGAL_LANGUAGE : locale;
  const document = useQuery(
    queryKeys.catalog.dpa(version, language),
    () => api.GET("/v1/legal/dpa/{version}", { params: { path: { version }, query: { language } } }),
    { enabled: open && version !== "", staleMs: CATALOG_STALE_MS },
  );
  const data = document.data;

  return (
    <Modal
      open={open}
      onClose={onClose}
      size="xl"
      title={data?.title ?? t("settings.dpa.title")}
      footer={
        <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <Button variant="secondary" onClick={onClose}>
            {t("common.close")}
          </Button>
          {canConfirm && data ? <Button onClick={onConfirm}>{t("settings.dpaReader.confirmRead")}</Button> : null}
        </div>
      }
    >
      {document.error && !data ? (
        <ErrorState error={document.error} onRetry={document.reload} className="py-6" />
      ) : !data ? (
        <LoadingRegion label={t("common.loading")} className="py-1"><SkeletonText lines={10} /></LoadingRegion>
      ) : (
        <div className="space-y-4">
          <CourtesyTranslationSwitch
            t={t}
            servedLanguage={data.language}
            readsEnglish={readsEnglish}
            onReadEnglish={setReadsEnglish}
          />
          {!readsEnglish && data.language !== locale ? (
            <Alert tone="info">{t("settings.dpaReader.otherLanguage", { language: languageName(data.language, locale) })}</Alert>
          ) : null}
          <MarkdownDocument source={data.text} lang={data.language} hideTitle />
        </div>
      )}
    </Modal>
  );
}
