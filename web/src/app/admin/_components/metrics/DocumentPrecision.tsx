"use client";

import { useState } from "react";
import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";
import { ErrorState } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { formatNumber } from "@/lib/format";

export function DocumentPrecision() {
  const { t, locale } = useI18n();
  const [open, setOpen] = useState(false);
  const metric = useQuery(queryKeys.documents.precision(), () => api.GET("/v1/admin/documents/precision"), { enabled: open });
  const data = metric.data;
  const percent = (value: number) => formatNumber(value, locale, { style: "percent", maximumFractionDigits: 2 });
  return <details className="rounded-2xl border border-line bg-surface px-5 py-3" onToggle={(event) => setOpen(event.currentTarget.open)}>
    <summary className="flex min-h-11 cursor-pointer items-center font-medium text-ink">{t("documents.precision")}</summary>
    {open && (metric.error ? <ErrorState error={metric.error} onRetry={metric.reload} /> : !data ? <p role="status">{t("common.loading")}</p> :
      <div className="space-y-2 text-sm text-ink-muted">
        {data.precision === null || data.audited_fields === 0 ? <p>{t("documents.noEvidence")}</p> : <p>{t("documents.measuredPrecision", {
          precision: percent(data.precision), correct: formatNumber(data.correct_fields, locale),
          audited: formatNumber(data.audited_fields, locale),
        })}</p>}
        <p>{t("documents.target", { target: percent(data.target), documents: formatNumber(data.accepted_documents, locale) })}</p>
      </div>)}
  </details>;
}
