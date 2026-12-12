"use client";

import { useRef, useState } from "react";
import { api } from "@/api/client";
import { toApiError } from "@/api/errors";
import { unwrap } from "@/api/result";
import { useQuery } from "@/api/useQuery";
import { useBusiness, useBusinessFormat } from "@/components/business/BusinessContext";
import { Badge, Button, ErrorState, InlineError, Input, Modal } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { todayInTimeZone } from "@/lib/specialDays";
import { saveFile } from "../../billing/_lib/billingDetails";
import { BalanceForm, EntryForm, MatchForm } from "./EntryForms";
import { LedgerSections, MoneySummary } from "./LedgerSections";
import { StatementDialog } from "./StatementDialog";
import type { Command, Source, Submit } from "./bookModel";

const path = "/v1/businesses/{business_id}/documents/books/{month}" as const;
type Dialog = { type: "add" | "import" | "balance" | "close" | "reopen" }
  | { type: "record" | "match"; doc: Source };

export function CashBooks() {
  const { business } = useBusiness();
  const { t } = useI18n();
  const today = todayInTimeZone(new Date(), business.timezone);
  const [month, setMonth] = useState(today.slice(0, 7));
  return <section className="space-y-5" aria-labelledby="cash-book-title">
    <header className="flex flex-wrap items-end justify-between gap-3">
      <div className="min-w-0"><h1 id="cash-book-title" className="text-3xl font-semibold tracking-tight">{t("books.title")}</h1>
        <p className="mt-1 max-w-prose text-sm text-ink-muted">{t("books.subtitle")}</p></div>
      <label className="grid min-w-0 gap-1 text-sm font-medium">{t("books.period")}
        <Input type="month" className="min-h-11" value={month} onChange={(e) => setMonth(e.target.value)} /></label>
    </header>
    {/^[0-9]{4}-(0[1-9]|1[0-2])$/.test(month) &&
      <BookPeriod key={business.id + month} id={business.id} currency={business.currency_code} month={month} today={today} />}
    <p className="text-xs leading-relaxed text-ink-muted">{t("documents.notice")} {t("books.sourceRetention")}</p>
  </section>;
}

function BookPeriod({ id, month, currency, today }: { id: string; month: string; currency: string; today: string }) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const params = { path: { business_id: id, month } };
  const book = useQuery(["documents", id, "books", month], () => api.GET(path, { params }));
  const [dialog, setDialog] = useState<Dialog | null>(null);
  const [busy, setBusy] = useState(false);
  const lock = useRef(false);
  const [error, setError] = useState<unknown>();
  const [conflict, setConflict] = useState(false);
  const [skipped, setSkipped] = useState<number | null>(null);
  const data = book.data;
  const open = (next: Dialog) => { setError(undefined); setConflict(false); setDialog(next); };
  const closeDialog = () => { if (!lock.current) setDialog(null); };
  const submit: Submit = async (command: Command) => {
    if (!data || lock.current) return false;
    lock.current = true; setBusy(true); setError(undefined); setConflict(false); setSkipped(null);
    try {
      const updated = await unwrap(api.POST(path, { params, body: { ...command, expected_revision: data.revision } }));
      book.setData(updated);
      setSkipped(command.action === "import" ? updated.skipped_duplicates : null);
      setDialog(null);
      return true;
    } catch (caught) {
      if (toApiError(caught).status === 409) { setConflict(true); book.reload(); }
      setError(caught); return false;
    } finally { lock.current = false; setBusy(false); }
  };

  async function download() {
    if (lock.current) return;
    lock.current = true; setBusy(true); setError(undefined); setConflict(false);
    try {
      const file = await unwrap<Blob>(api.GET("/v1/businesses/{business_id}/documents/books/{month}/export", { params, parseAs: "blob" }));
      saveFile(file, `cash-book-${month}.zip`);
    } catch (caught) { setError(caught); }
    finally { lock.current = false; setBusy(false); }
  }

  if (book.error) return <ErrorState error={book.error} onRetry={book.reload} />;
  if (!data) return <p role="status">{t("common.loading")}</p>;
  const errorNotice = conflict ? <p role="alert" className="text-sm text-danger">{t(dialog?.type === "import" ? "books.importConflict" : dialog?.type === "close" ? "books.closeHint" : "books.changed")}</p> : <InlineError error={error} />;
  return <>
    <div className="flex flex-wrap items-center justify-between gap-3">
      <Badge tone={data.closed ? "neutral" : "success"}>{t(data.closed ? "books.closed" : "books.open")}</Badge>
      {data.closed && !data.stale && <Button className="min-h-11" isLoading={busy} onClick={() => void download()}>{t("books.download")}</Button>}
      {!data.closed && <div className="flex flex-wrap gap-2"><Button className="min-h-11" onClick={() => open({ type: "add" })}>{t("books.add")}</Button>
        <Button className="min-h-11" variant="secondary" onClick={() => open({ type: "import" })}>{t("books.importCsv")}</Button></div>}
    </div>
    {data.purge_after != null && <p className="rounded-xl border border-line bg-surface-muted p-3 text-sm text-ink">
      {t("books.expires", { date: format.dateTime(data.purge_after) })}</p>}
    {data.stale && <p role="alert" className="rounded-xl border border-line bg-surface-muted p-4 text-sm">{t("books.stale")}</p>}
    {skipped !== null && <p role="status">{t("books.duplicates", { count: skipped })}</p>}
    {!dialog && errorNotice}
    <MoneySummary totals={data.totals ?? []} money={format.money} />
    <LedgerSections data={data} busy={busy} open={open} submit={submit} download={download} />
    {dialog && <Modal open onClose={closeDialog} title={t(dialog.type === "record" ? "books.record" : dialog.type === "import" ? "books.importCsv" : dialog.type === "balance" ? "books.balances" : `books.${dialog.type}`)}>
      {errorNotice}
      {(dialog.type === "add" || dialog.type === "record") && <EntryForm month={month} today={today} currency={currency} source={dialog.type === "record" ? dialog.doc : undefined} busy={busy} submit={submit} />}
      {dialog.type === "import" && <StatementDialog month={month} currency={currency} busy={busy} submit={submit} />}
      {dialog.type === "balance" && <BalanceForm id={id} month={month} currency={currency} totals={data.totals ?? []} busy={busy} submit={submit} />}
      {dialog.type === "match" && <MatchForm source={dialog.doc} entries={data.entries ?? []} busy={busy} submit={submit} />}
      {(dialog.type === "close" || dialog.type === "reopen") && <div className="space-y-4"><p className="text-sm">{t("books.closeHint")}</p>
        <Button className="min-h-11" isLoading={busy} onClick={() => void submit({ action: dialog.type === "close" ? "close" : "reopen" })}>{t(dialog.type === "close" ? "books.close" : "books.reopen")}</Button></div>}
    </Modal>}
  </>;
}
export type { Dialog as BookDialog };
