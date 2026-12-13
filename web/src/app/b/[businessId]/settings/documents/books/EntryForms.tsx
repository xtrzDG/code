import { api } from "@/api/client";
import { useQuery } from "@/api/useQuery";
import { useState } from "react";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { Button, DateField, Field, Input, Select } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { dateText } from "@/lib/dateInput";
import { minorToMajor } from "@/lib/format";
import { categories, enteredMinor, inMonth, isCurrency, kinds, maxAmount, maxBalance, possibleMatches, previousMonth, type Entry, type Row, type Source, type Submit, type Total } from "./bookModel";

export const fieldClass = "grid min-w-0 gap-1 text-sm font-medium";
const inputClass = "min-h-11 w-full";

export function EntryForm({ month, today, currency, source, busy, submit }: {
  month: string; today: string; currency: string; source?: Source; busy: boolean; submit: Submit;
}) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const [kind, setKind] = useState<Row["kind"]>(source ? "expense" : "income");
  const [day, setDay] = useState(!source && inMonth(today, month) ? today : "");
  const [description, setDescription] = useState(source?.vendor ?? "");
  const [code, setCode] = useState(source?.currency ?? currency);
  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState<Row["category"]>(source?.category ?? null);
  const minor = source?.amount_minor ?? enteredMinor(amount, code);
  const valid = isCurrency(code) && inMonth(day, month) && day <= today && !!description.trim() && minor !== null && minor > 0 && minor <= maxAmount;
  return <form className="space-y-4" onSubmit={(event) => {
    event.preventDefault();
    if (valid && minor !== null) void submit({ action: "add", rows: [{
      date: day, kind, currency: code, amount_minor: minor, description: description.trim(), category, document_id: source?.document_id,
    }] });
  }}>
    {source ? <p className="text-xl font-semibold tabular-nums">{format.money(source.amount_minor, source.currency)}</p> :
      <label className={fieldClass}>{t("books.kind")}<Select className={inputClass} value={kind} onChange={(e) => setKind(e.target.value as Row["kind"])}>
        {kinds.map((k) => <option key={k} value={k}>{t(`books.${k}`)}</option>)}</Select></label>}
    {(kind === "transfer_in" || kind === "transfer_out") && <p className="text-sm text-ink-muted">{t("books.transferHint")}</p>}
    {source && <p className="text-sm text-ink-muted">{t("books.paymentDateHint")}</p>}
    <Field label={t("books.date")}>{(attrs) => <DateField {...attrs} required value={day} today={today}
      min={month + "-01"} max={today} onChange={setDay} />}</Field>
    {!source && <div className="grid grid-cols-[minmax(0,2fr)_minmax(0,1fr)] gap-3">
      <label className={fieldClass}>{t("books.amount")}<Input className={inputClass} inputMode="decimal" required value={amount} onChange={(e) => setAmount(e.target.value)} /></label>
      <label className={fieldClass}>{t("documents.currency")}<Input className={inputClass} dir="ltr" maxLength={3} value={code} onChange={(e) => setCode(e.target.value.toUpperCase())} /></label>
    </div>}
    <label className={fieldClass}>{t("books.description")}<Input className={inputClass} required maxLength={180} value={description} onChange={(e) => setDescription(e.target.value)} /></label>
    <label className={fieldClass}>{t("documents.category")}<Select className={inputClass} value={category ?? ""} onChange={(e) => setCategory((e.target.value || null) as Row["category"])}>
      <option value="">{t("books.optional")}</option>
      {categories.map((cat) => <option key={cat} value={cat}>{t(cat === "other" ? "documents.otherExpense" : `documents.${cat}`)}</option>)}
    </Select></label>
    <Button type="submit" className="min-h-11" disabled={!valid} isLoading={busy}>{t(source ? "books.record" : "books.save")}</Button>
  </form>;
}

export function BalanceForm({ id, month, currency, totals, busy, submit }: { id: string; month: string; currency: string; totals: Total[]; busy: boolean; submit: Submit }) {
  const { t } = useI18n();
  const [code, setCode] = useState(currency);
  const current = totals.find((row) => row.currency === code);
  const priorMonth = previousMonth(month);
  const previous = useQuery(["documents", id, "books", priorMonth], () => api.GET("/v1/businesses/{business_id}/documents/books/{month}",
    { params: { path: { business_id: id, month: priorMonth } } }));
  const prior = previous.data?.closed && !previous.data.stale
    ? previous.data.totals.find((total) => total.currency === code)?.closing_minor : null;
  return <div className="space-y-4"><p className="text-sm text-ink-muted">{t("books.bankHint")}</p>
    <label className={fieldClass}>{t("documents.currency")}<Input className={inputClass} dir="ltr" value={code}
      maxLength={3} onChange={(e) => setCode(e.target.value.toUpperCase())} /></label>
    <BalanceInputs key={code} code={code} current={current} prior={prior} priorMonth={priorMonth} busy={busy} submit={submit} /></div>;
}

function BalanceInputs({ code, current, prior, priorMonth, busy, submit }: { code: string; current?: Total; prior?: number | null; priorMonth: string; busy: boolean; submit: Submit }) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const initial = (n?: number | null) => n == null ? "" : String(minorToMajor(n, code));
  const [opening, setOpening] = useState(initial(current?.opening_minor));
  const [closing, setClosing] = useState(initial(current?.closing_minor));
  const start = enteredMinor(opening, code), end = enteredMinor(closing, code);
  const valid = isCurrency(code) && start !== null && end !== null && Math.abs(start) <= maxBalance && Math.abs(end) <= maxBalance;
  return <form className="space-y-4" onSubmit={(e) => {
    e.preventDefault();
    if (valid && start !== null && end !== null) void submit({ action: "balance", currency: code, opening_minor: start, closing_minor: end });
  }}>
    <label className={fieldClass}>{t("books.opening")}<Input className={inputClass} required inputMode="decimal" value={opening} onChange={(e) => setOpening(e.target.value)} /></label>
    {!opening && prior != null && <Button variant="ghost" type="button" className="min-h-11" onClick={() => setOpening(initial(prior))}>
      {t("books.fromLastMonth", { month: priorMonth, amount: format.money(prior, code) })}</Button>}
    <label className={fieldClass}>{t("books.ending")}<Input className={inputClass} required inputMode="decimal" value={closing} onChange={(e) => setClosing(e.target.value)} /></label>
    <Button type="submit" className="min-h-11" disabled={!valid} isLoading={busy}>{t("books.save")}</Button>
  </form>;
}

export function MatchForm({ source, entries, busy, submit }: { source: Source; entries: Entry[]; busy: boolean; submit: Submit }) {
  const { t, locale } = useI18n();
  const format = useBusinessFormat();
  const [selected, setSelected] = useState("");
  const available = possibleMatches(source, entries);
  return <div className="space-y-4"><p className="font-medium"><bdi>{source.vendor}</bdi> · {format.money(source.amount_minor, source.currency)}</p>
    {available.length === 0 ? <p className="text-sm text-ink-muted">{t("books.noMatch")}</p> : <>
      <label className={fieldClass}>{t("books.entries")}<Select className={inputClass} value={selected} onChange={(e) => setSelected(e.target.value)}>
        <option value="">—</option>{available.map((entry) => <option key={entry.id} value={entry.id}>{dateText(entry.date, locale)} · {entry.description}</option>)}</Select></label>
      <Button className="min-h-11" disabled={!selected} isLoading={busy} onClick={() => void submit({ action: "match", document_id: source.document_id, entry_id: selected })}>{t("books.match")}</Button>
    </>}
  </div>;
}
