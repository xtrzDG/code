import { useMemo, useRef, useState } from "react";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { Button, Input, Select } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { dateText } from "@/lib/dateInput";
import { fieldClass } from "./EntryForms";
import type { Row, Submit } from "./bookModel";
import { readCsv, type DateOrder, type DecimalMark, type Separator } from "./statementCsv";
import { classifiedRows, statementKinds, statementRowKey, columnKeys, guessColumns, previewRows, suggestLayout, type Columns } from "./statementRows";

export function StatementDialog({ month, currency, busy, submit }: { month: string; currency: string; busy: boolean; submit: Submit }) {
  const { t, locale } = useI18n();
  const format = useBusinessFormat();
  const [file, setFile] = useState("");
  const [page, setPage] = useState(0);
  const [choices, setChoices] = useState<Record<string, Row["kind"]>>({});
  const [failed, setFailed] = useState(false);
  const version = useRef(0);
  const [separator, setSeparator] = useState<Separator>(",");
  const [decimal, setDecimal] = useState<DecimalMark | "">(".");
  const [expanded, setExpanded] = useState(false);
  const [order, setOrder] = useState<DateOrder>("iso");
  const [split, setSplit] = useState(false);
  const [code, setCode] = useState(currency);
  const [overrides, setOverrides] = useState<Partial<Columns>>({});
  const table = useMemo(() => readCsv(file, separator) ?? [], [file, separator]);
  const columns = useMemo(() => ({ ...guessColumns(table[0] ?? []), ...overrides }), [table, overrides]);
  const preview = useMemo(() => decimal ? previewRows(table, columns, { month, currency: code, decimal, order, split })
    : { rows: [], error: "mapping" as const, repeated: 0 }, [table, columns, month, code, decimal, order, split]);
  const rows = useMemo(() => classifiedRows(preview.rows, choices), [preview.rows, choices]);
  const pageSize = 5;
  const currentPage = Math.min(page, Math.max(0, Math.ceil(rows.length / pageSize) - 1));
  const first = currentPage * pageSize;
  async function choose(selected?: File) {
    const active = ++version.current;
    setFile(""); setFailed(false); setOverrides({}); setPage(0); setChoices({});
    if (!selected) return;
    if (selected.size > 1024 * 1024 || !selected.size) { setFailed(true); return; }
    try {
      const text = new TextDecoder("utf-8", { fatal: true }).decode(await selected.arrayBuffer());
      if (active !== version.current) return;
      const choices: Separator[] = [",", ";", "\t"];
      const best = choices.sort((a, b) => (readCsv(text, b)?.[0]?.length ?? 0) - (readCsv(text, a)?.[0]?.length ?? 0))[0]!;
      const layout = suggestLayout(readCsv(text, best) ?? [], month, currency);
      setDecimal(layout.decimal); setSplit(layout.split); setExpanded(layout.expanded);
      setOrder("iso"); setCode(currency); setSeparator(best); setFile(text);
    } catch { if (active === version.current) setFailed(true); }
  }
  return <div className="space-y-4"><p className="text-sm text-ink-muted">{t("books.csvHint")}</p>
    <label className={fieldClass}>{t("books.file")}<Input className="min-h-11" type="file" accept=".csv,text/csv,text/plain" disabled={busy}
      onChange={(e) => void choose(e.target.files?.[0])} /></label>
    {failed && <p role="alert" className="text-sm text-danger">{t("books.csvInvalid")}</p>}
    {file && <>
      <details open={expanded} onToggle={(e) => setExpanded(e.currentTarget.open)} className="space-y-3">
        <summary className="min-h-11 cursor-pointer py-3 text-sm font-semibold">{t("books.columns")}</summary>
      <div className="grid gap-3 sm:grid-cols-2">
        <label className={fieldClass}>{t("books.separator")}<Select className="min-h-11" value={separator} onChange={(e) => { setSeparator(e.target.value as Separator); setOverrides({}); }}>
          <option value=",">{t("books.comma")}</option><option value=";">{t("books.semicolon")}</option><option value={"\t"}>{t("books.tab")}</option></Select></label>
        <label className={fieldClass}>{t("books.decimal")}<Select className="min-h-11" value={decimal} onChange={(e) => setDecimal(e.target.value as DecimalMark)}>
          {!decimal && <option value="" disabled>{t("books.decimal")}</option>}
          <option value=".">{t("books.point")} (.)</option><option value=",">{t("books.comma")} (,)</option></Select></label>
        <label className={fieldClass}>{t("books.dateFormat")}<Select className="min-h-11" value={order} onChange={(e) => setOrder(e.target.value as DateOrder)}>
          <option value="iso">2026-12-31</option><option value="dmy">31/12/2026</option><option value="mdy">12/31/2026</option></Select></label>
        <label className={fieldClass}>{t("books.amountMode")}<Select className="min-h-11" value={split ? "split" : "signed"} onChange={(e) => setSplit(e.target.value === "split")}>
          <option value="signed">{t("books.signed")}</option><option value="split">{t("books.split")}</option></Select></label>
      </div>
      <fieldset className="grid gap-3 border-t border-line pt-3 sm:grid-cols-2"><legend className="sr-only">{t("books.columns")}</legend>
        {columnKeys.filter((col) => split ? col !== "amount" : col !== "debit" && col !== "credit").map((key) =>
          <label key={key} className={fieldClass}>{t(key === "currency" ? "documents.currency" : `books.${key}`)}
            <Select className="min-h-11" value={columns[key]} onChange={(e) => setOverrides({ ...overrides, [key]: Number(e.target.value) })}>
              <option value={-1}>{key === "currency" || key === "reference" ? t("books.optional") : t("books.choose")}</option>
              {(table[0] ?? []).map((header, i) => <option key={i} value={i}>{i + 1} · {header}</option>)}</Select>
          </label>)}
        {columns.currency < 0 && <label className={fieldClass}>{t("books.fallbackCurrency")}<Input className="min-h-11" value={code}
          dir="ltr" maxLength={3} onChange={(e) => setCode(e.target.value.toUpperCase())} /></label>}
      </fieldset>
      </details>
      <section aria-label={t("books.preview")} className="space-y-2 rounded-xl border border-line bg-surface-muted p-3">
        <h3 className="font-semibold">{t("books.preview")}</h3><p className="text-sm">{t("books.rows", { count: Math.max(0, table.length - 1) })}</p>
        {rows.length > 0 && <p className="text-xs text-ink-muted">{t("books.reviewKinds")}</p>}
        {rows.slice(first, first + pageSize).map((row, i) => {
          const index = first + i;
          const original = preview.rows[index]!;
          return <div key={index} className="space-y-1 border-t border-line py-2 text-sm">
            <div className="flex flex-wrap justify-between gap-x-2"><span className="min-w-0 break-words"><bdi>{row.description}</bdi> · {dateText(row.date, locale)}</span>
              <bdi className="font-semibold tabular-nums">{row.currency} · {format.money((original.kind === "expense" ? -1 : 1) * row.amount_minor, row.currency)}</bdi></div>
            <label className={fieldClass}>{t("books.rowKind", { row: index + 2 })}
              <Select className="min-h-11" value={row.kind} onChange={(e) => setChoices({ ...choices, [statementRowKey(original, index)]: e.target.value as Row["kind"] })}>
                {statementKinds(original).map((kind) => <option key={kind} value={kind}>{t(`books.${kind}`)}</option>)}
              </Select></label>
          </div>;
        })}
        {rows.length > pageSize && <div className="flex flex-wrap items-center justify-between gap-2">
          <Button variant="ghost" className="min-h-11" disabled={currentPage === 0} onClick={() => setPage(currentPage - 1)}>{t("books.previousRows")}</Button>
          <span className="text-xs text-ink-muted">{first + 1}–{Math.min(first + pageSize, rows.length)} / {rows.length}</span>
          <Button variant="ghost" className="min-h-11" disabled={first + pageSize >= rows.length} onClick={() => setPage(currentPage + 1)}>{t("books.nextRows")}</Button>
        </div>}
        {preview.repeated > 0 && <p className="text-sm">{t("books.duplicatePreview", { count: preview.repeated })}</p>}
        {!decimal && <p role="alert" className="text-sm text-danger">{t("books.confirmDecimal")}</p>}
        {decimal && preview.error !== null && <p role="alert" className="text-sm text-danger">{preview.error === "mapping" ? t("books.csvInvalid") : t("books.badRow", { row: preview.error })}</p>}
      </section>
      <p className="text-xs leading-relaxed text-ink-muted">{t("books.referenceHint")}</p>
      <Button className="min-h-11" disabled={!decimal || preview.error !== null || !preview.rows.length} isLoading={busy}
        onClick={() => void submit({ action: "import", rows })}>{t("books.addRows")}</Button>
    </>}
  </div>;
}
