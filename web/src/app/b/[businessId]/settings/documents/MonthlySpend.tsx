"use client";

import { useState } from "react";
import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { Button, Card, Checkbox, Field, InlineError, Input } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { todayInTimeZone } from "@/lib/specialDays";
import { exportDocuments } from "./downloads";

export function MonthlySpend({ id, timezone }: { id: string; timezone: string }) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const [month, setMonth] = useState(() => todayInTimeZone(new Date(), timezone).slice(0, 7));
  const [allMonths, setAllMonths] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<unknown>();
  const query = useQuery(queryKeys.documents.month(id, month), () => api.GET("/v1/businesses/{business_id}/documents/months/{month}",
    { params: { path: { business_id: id, month } } }), { enabled: Boolean(month) });
  async function download(kind: "csv" | "zip", period: string | null) {
    setError(null); setPending(true);
    try { await exportDocuments(id, kind, period); } catch (cause) { setError(cause); } finally { setPending(false); }
  }
  return <Card title={t("documents.spend")}>
    <div className="grid gap-4"><Field label={t("documents.month")}>{(a) => <Input {...a} type="month" value={month} onChange={(e) => setMonth(e.target.value)} />}</Field>
    <InlineError error={query.error ?? error} />
    {query.isLoading && <p role="status">{t("common.loading")}</p>}
    {query.data && <><dl className="divide-y divide-line">{query.data.spend.map((row) => <div className="flex justify-between gap-3 py-2" key={row.currency + row.category}>
      <dt>{t(row.category === "other" ? "documents.otherExpense" : row.category ? `documents.${row.category}` : "documents.unknown")}</dt>
      <dd dir="auto">{format.money(row.amount_minor, row.currency)} <bdi>{row.currency}</bdi></dd>
    </div>)}</dl>{query.data.spend.length === 0 && <p>{t("documents.noSpend")}</p>}
      <p className="text-sm text-ink-muted">{t("documents.counts", { included: format.number(query.data.included), excluded: format.number(query.data.excluded) })}</p></>}
    <Button variant="secondary" className="min-h-11 justify-self-start" disabled={!month || pending}
      onClick={() => download("zip", month)}>{t("documents.monthEnd")}</Button>
    <details>
      <summary className="inline-flex min-h-11 cursor-pointer items-center rounded-lg text-sm font-medium text-accent">{t("documents.otherExports")}</summary>
      <div className="grid gap-2 pt-2">
        <Checkbox className="min-h-11 items-center" checked={allMonths} onChange={(event) => setAllMonths(event.target.checked)} label={t("documents.allExports")} />
        <div className="flex flex-wrap gap-2">{(["csv", "zip"] as const).map((type) =>
          <Button key={type} className="min-h-11" disabled={(!month && !allMonths) || pending} variant="ghost"
            onClick={() => download(type, allMonths ? null : month)}>{t(`documents.${type}`)}</Button>)}</div>
      </div>
    </details></div>
  </Card>;
}
