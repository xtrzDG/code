"use client";

import { useId, useState } from "react";
import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useMutation } from "@/api/useMutation";
import { useQuery } from "@/api/useQuery";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { Button, Card, Checkbox, ErrorState, InlineError } from "@/components/ui";
import { CopyButton } from "@/components/workspace/CopyButton";
import { useI18n } from "@/i18n/client";
import type { MessageKey } from "@/i18n/translate";
import type { OwnerDocument } from "./documentFields";
import { UploadButton } from "./UploadCard";

export function DocumentIntake({ id, saved }: { id: string; saved: (doc: OwnerDocument) => void }) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const path = { business_id: id };
  const strictHint = useId();
  const settings = useQuery(queryKeys.documents.settings(id), () => api.GET("/v1/businesses/{business_id}/documents/settings", { params: { path } }));
  const update = useMutation((strict: boolean) => api.PUT("/v1/businesses/{business_id}/documents/settings", { params: { path }, body: { strict } }));
  return <Card title={t("documents.add")}>
    <div className="grid gap-3">
      <UploadButton id={id} saved={saved} />
      {settings.error ? <ErrorState error={settings.error} onRetry={settings.reload} /> : null}
      {settings.data?.forwarding_email ? <div>
        <p className="text-sm text-ink-muted">{t("documents.forward")}</p>
        <div className="flex flex-wrap items-center gap-2"><a dir="ltr" className="inline-flex min-h-11 max-w-full items-center break-all font-medium text-accent underline"
          href={`mailto:${settings.data.forwarding_email}`}>{settings.data.forwarding_email}</a>
          <CopyButton value={settings.data.forwarding_email} label={t("documents.copyEmail")} variant="ghost" className="min-h-11" /></div>
      </div> : null}
      <details>
        <summary className="inline-flex min-h-11 cursor-pointer items-center rounded-md text-sm font-medium text-accent">{t("documents.autoSettings")}</summary>
        {settings.data ?
          <div className="space-y-2 pt-2">
            <Checkbox className="min-h-11 items-center" label={t("documents.strict")} checked={settings.data.strict} disabled={update.isPending}
              aria-describedby={strictHint}
              onChange={async (event) => { const result = await update.run(event.target.checked); if (result.ok) settings.setData(result.data); }} />
            <p id={strictHint} className="text-sm text-ink-muted">{t("documents.strictHint")}</p>
            {settings.data.strict && settings.data.strict_until ? <p className="text-sm text-ink-muted">
              {t("documents.strictUntil", { date: format.date(settings.data.strict_until) })}</p> : null}
            <InlineError error={update.error} />
          </div> : !settings.error ? <p role="status">{t("common.loading")}</p> : null}
      </details>
    </div>
  </Card>;
}

export function DocumentWeek({ id, onExceptions }: { id: string; onExceptions: () => void }) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const week = useQuery(queryKeys.documents.weekly(id), () => api.GET("/v1/businesses/{business_id}/documents/weekly", { params: { path: { business_id: id } } }));
  const data = week.data;
  if (week.error) return <ErrorState error={week.error} onRetry={week.reload} />;
  if (!data) return <p role="status">{t("common.loading")}</p>;
  return <div className="flex flex-wrap items-center gap-2"><p className="text-sm text-ink-muted">{t("documents.weekly", {
    processed: format.number(data.processed), verified: format.number(data.verified),
    questions: format.number(data.questions), unreadable: format.number(data.unreadable),
  })}{data.retryable ? <> · {t("documents.waiting", { count: format.number(data.retryable) })}</> : null}</p>
    {data.questions > 0 || data.unreadable > 0 || data.retryable ? <Button variant="ghost" className="min-h-11" onClick={onExceptions}>{t("documents.exceptions")}</Button> : null}
  </div>;
}

const historyFields: Readonly<Record<string, MessageKey>> = {
  amount_minor: "documents.amount", subtotal_minor: "documents.subtotal", tax_minor: "documents.tax",
  document_date: "documents.date", currency: "documents.currency", kind: "documents.kind", vendor: "documents.vendor",
  due_date: "documents.due", expiry_date: "documents.expiry", tax_id: "documents.taxId",
  include_in_spend: "documents.include", category: "documents.category",
};

export function DocumentHistory({ id, document }: { id: string; document: string }) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const [open, setOpen] = useState(false);
  const history = useQuery(queryKeys.documents.history(id, document), () => api.GET("/v1/businesses/{business_id}/documents/{document_id}/history",
    { params: { path: { business_id: id, document_id: document } } }), { enabled: open });
  return <details onToggle={(event) => setOpen(event.currentTarget.open)}>
    <summary className="inline-flex min-h-11 cursor-pointer items-center rounded-md font-medium text-accent">{t("documents.history")}</summary>
    {open && (history.error ? <ErrorState error={history.error} onRetry={history.reload} /> : !history.data ? <p role="status">{t("common.loading")}</p> :
      <ol className="space-y-2 border-s border-line ps-4">{history.data.items.map((item, index) =>
        <li key={`${item.at}-${index}`}><span>{t(`documents.events.${item.action}`)}</span>
          <span className="ms-2 text-xs text-ink-muted">{format.dateTime(item.at)}</span>
          <p className="text-xs text-ink-muted">{item.fields.flatMap((name) => historyFields[name] ? [t(historyFields[name])] : []).join(" · ")}</p>
        </li>)}</ol>)}
  </details>;
}
