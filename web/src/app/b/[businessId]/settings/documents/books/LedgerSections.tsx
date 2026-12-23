import { useState } from "react";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { Badge, Button, Card } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { dateText } from "@/lib/dateInput";
import type { BookDialog } from "./CashBooks";
import { expenseBreakdown, outgoing, type Book, type Submit, type Total } from "./bookModel";

export function MoneySummary({ totals, money }: { totals: Total[]; money: (value: number, currency: string) => string }) {
  const { t } = useI18n();
  if (!totals.length) return <p className="rounded-xl border border-dashed border-line p-5 text-sm text-ink-muted">{t("books.empty")}</p>;
  return <div className="space-y-3">{totals.map((total) => {
    const cash = total.opening_minor == null ? null : total.opening_minor + total.movement_minor;
    return <section key={total.currency} aria-label={total.currency} className="overflow-hidden rounded-2xl border border-line bg-surface shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-x-3 border-b border-line bg-surface-muted px-4 py-3">
        <h2 className="text-sm font-semibold tracking-wide"><bdi>{total.currency}</bdi></h2>
        {total.unpaid_minor > 0 && <span className="text-xs text-ink-muted">{t("books.outstanding")} · <bdi>{money(total.unpaid_minor, total.currency)}</bdi></span>}
      </div>
      <dl className="grid grid-cols-2 gap-x-4 gap-y-4 p-4 md:grid-cols-4">
        {([["received", total.income_minor], ["paid", total.expense_minor], ["net", total.net_minor], ["balance", cash]] as const).map(([label, value]) =>
          <div key={label} className="min-w-0"><dt className="text-xs font-medium text-ink-muted">{t(`books.${label}`)}</dt>
            <dd className={`mt-1 break-words text-lg font-semibold tabular-nums ${label === "net" ? "text-accent-ink" : "text-ink"}`}>
              <bdi>{value === null ? "—" : money(value, total.currency)}</bdi>
            </dd></div>)}
      </dl>
    </section>;
  })}</div>;
}

const eventLabels = {
  add: "books.add", import: "books.importCsv", void: "books.void", restore: "books.restore",
  match: "books.match", unmatch: "books.unmatch", close: "books.close", reopen: "books.reopen", balance: "books.balances", erase_link: "books.erased",
} as const;

export function LedgerSections({ data, busy, open, submit, download }: {
  data: Book; busy: boolean; open: (dialog: BookDialog) => void; submit: Submit; download: () => Promise<void>;
}) {
  const { t, locale } = useI18n();
  const format = useBusinessFormat();
  const [shown, setShown] = useState(20);
  const [shownDocs, setShownDocs] = useState(20);
  const entries = data.entries ?? [], docs = data.documents ?? [], totals = data.totals ?? [];
  const pending = docs.filter((d) => !d.entry_id);
  const ordered = [...pending, ...docs.filter((d) => d.entry_id)];
  const currencies = new Set(entries.filter((e) => !e.voided).map((e) => e.currency));
  const balanced = totals.length > 0 && totals.every((total) => total.difference_minor === 0
    || (total.difference_minor == null && !currencies.has(total.currency)));
  const linkedEntries = new Map(entries.filter((entry) => !entry.voided && entry.document_id)
    .map((entry) => [entry.document_id, entry.id]));
  return <>
    <Card aria-label={t("books.sources")} title={t("books.sources")} description={t("books.sourcesHint")}>
      {!docs.length ? <p className="text-sm text-ink-muted">{t("books.noSources")}</p> :
        <ul className="divide-y divide-line">{ordered.slice(0, shownDocs).map((doc) => {
          const entryId = doc.entry_id ?? linkedEntries.get(doc.document_id);
          return <li key={doc.document_id} className="py-3 first:pt-0 last:pb-0">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div className="min-w-0"><p className="break-words font-medium"><bdi>{doc.vendor || t("books.document")}</bdi></p>
              <p className="text-xs text-ink-muted">{dateText(doc.date, locale)}{doc.due_date && <> · {t("documents.due")} {dateText(doc.due_date, locale)}</>}</p></div>
            <bdi className="font-semibold tabular-nums">{format.money(doc.amount_minor, doc.currency)}</bdi>
          </div>
          <div className="mt-1 flex flex-wrap items-center gap-2">
            {doc.overdue && !doc.entry_id && <Badge tone="warning">{t("books.overdue")}</Badge>}
            {doc.entry_id && <Badge tone="success">{t("books.matched")}</Badge>}
            {!data.closed && (entryId
              ? <Button variant="ghost" className="min-h-11" disabled={busy} onClick={() => void submit({ action: "unmatch", entry_id: entryId })}>{t("books.unmatch")}</Button>
              : <><Button variant="secondary" className="min-h-11" disabled={busy} onClick={() => open({ type: "record", doc })}>{t("books.record")}</Button>
                <Button variant="ghost" className="min-h-11" disabled={busy} onClick={() => open({ type: "match", doc })}>{t("books.match")}</Button></>)}
          </div>
        </li>; })}</ul>}
      {ordered.length > shownDocs && <Button variant="ghost" className="min-h-11" onClick={() => setShownDocs(shownDocs + 20)}>{t("documents.next")}</Button>}
    </Card>
    {entries.length > 0 && <Card aria-label={t("books.entries")} title={t("books.entries")}>
      <ul className="divide-y divide-line">{entries.slice(0, shown).map((entry) => <li key={entry.id} className="py-3">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="min-w-0"><p className="break-words font-semibold"><bdi>{entry.description}</bdi></p>
            <p className="mt-1 text-xs text-ink-muted">{dateText(entry.date, locale)} · {t(`books.${entry.kind}`)} · {t(entry.source === "statement" ? "books.bank" : `books.${entry.source}`)}</p>
            {entry.category && <p className="text-xs text-ink-muted">{t(entry.category === "other" ? "documents.otherExpense" : `documents.${entry.category}`)}</p>}
          </div>
          <bdi className="font-semibold tabular-nums">{format.money((outgoing(entry.kind) ? -1 : 1) * entry.amount_minor, entry.currency)}</bdi>
        </div>
        {entry.voided && <Badge tone="neutral">{t("books.voided")}</Badge>}
        {!data.closed && <details><summary className="inline-flex min-h-11 cursor-pointer items-center text-sm font-medium text-accent-ink">{t("documents.more")}</summary>
          <div className="flex flex-wrap gap-2">
            <Button variant="ghost" className="min-h-11" disabled={busy} onClick={() => void submit({ action: entry.voided ? "restore" : "void", entry_id: entry.id })}>{t(entry.voided ? "books.restore" : "books.void")}</Button>
            {!entry.voided && entry.document_id && <Button variant="ghost" className="min-h-11" disabled={busy}
              onClick={() => void submit({ action: "unmatch", entry_id: entry.id })}>{t("books.unmatch")}</Button>}
          </div></details>}
      </li>)}</ul>
      {entries.length > shown && <Button className="min-h-11" variant="ghost" onClick={() => setShown(shown + 20)}>{t("books.moreEntries")}</Button>}
    </Card>}
    {entries.some((e) => !e.voided && (e.kind === "expense" || e.kind === "reimbursement")) && <details className="rounded-2xl border border-line bg-surface px-4">
      <summary className="min-h-11 cursor-pointer py-3 font-semibold">{t("books.spending")}</summary>
      {expenseBreakdown(entries).map(([currency, amounts]) => <section key={currency} aria-label={currency} className="mb-3 border-t border-line pt-2">
        <h3 className="text-sm font-semibold"><bdi>{currency}</bdi></h3><dl>{amounts.map(([category, amount]) => <div key={category} className="flex flex-wrap justify-between gap-x-3 py-1 text-sm">
          <dt className="text-ink-muted">{t(category === "uncategorized" ? "books.uncategorized" : category === "other" ? "documents.otherExpense" : `documents.${category}`)}</dt>
          <dd className="tabular-nums"><bdi>{format.money(amount, currency)}</bdi></dd></div>)}</dl>
      </section>)}</details>}
    <Card aria-label={t("books.monthEnd")} title={t("books.monthEnd")} description={t("books.closeHint")}>
      {totals.length > 0 && <dl className="mb-3 space-y-3">{totals.map((total) => <div key={total.currency} className="space-y-1 border-s-2 border-line ps-3 text-sm">
        <dt className="font-semibold"><bdi>{total.currency}</bdi></dt>
        {([["opening", total.opening_minor], ["ending", total.closing_minor], ["difference", total.difference_minor]] as const).map(([key, value]) =>
          <dd key={key} className="flex flex-wrap justify-between gap-x-3"><span className="text-ink-muted">{t(`books.${key}`)}</span><bdi className="tabular-nums">{value == null ? "—" : format.money(value, total.currency)}</bdi></dd>)}
      </div>)}</dl>}
      <div className="flex flex-wrap gap-2">
        {!data.closed && <Button variant="secondary" className="min-h-11" disabled={busy} onClick={() => open({ type: "balance" })}>{t("books.balances")}</Button>}
        <Button variant="secondary" className="min-h-11" disabled={busy || (!data.closed && (!balanced || data.stale))}
          onClick={() => open({ type: data.closed ? "reopen" : "close" })}>{t(data.closed ? "books.reopen" : "books.close")}</Button>
        {(!data.closed || data.stale) && <Button variant="ghost" className="min-h-11" disabled={busy || data.stale} onClick={() => void download()}>{t("books.download")}</Button>}
      </div>
      <details className="mt-2 border-t border-line"><summary className="flex min-h-11 cursor-pointer items-center text-sm font-semibold">{t("books.history")}</summary>
        {!data.history?.length ? <p className="text-sm text-ink-muted">{t("books.none")}</p> : <ol className="divide-y divide-line">{[...data.history].reverse().map((event) =>
          <li key={event.revision} className="flex flex-wrap justify-between gap-x-3 py-2 text-sm">
            <span>{Object.hasOwn(eventLabels, event.action) ? t(eventLabels[event.action as keyof typeof eventLabels]) : t("books.revision", { revision: event.revision })} · {event.count}</span>
            <time className="text-ink-muted">{format.dateTime(event.at)}</time>
          </li>)}</ol>}
      </details>
    </Card>
  </>;
}
