import { inMonth, isCurrency, maxAmount, type Row } from "./bookModel";
import { statementAmount, statementDate, type DecimalMark, type DateOrder } from "./statementCsv";

export const columnKeys = ["date", "description", "amount", "debit", "credit", "currency", "reference"] as const;
type Column = typeof columnKeys[number];
export type Columns = Record<Column, number>;
const aliases: Record<Column, readonly string[]> = {
  date: ["date", "fecha", "data", "дата"], description: ["description", "description de l’opération", "descripcion", "descrizione", "описание", "memo", "libelle"],
  amount: ["amount", "importe", "importo", "montant", "сумма"], debit: ["debit", "debito", "addebito", "расход"],
  credit: ["credit", "credito", "accredito", "приход"], currency: ["currency", "currency code", "valuta", "moneda", "devise", "валюта"],
  reference: ["reference", "referencia", "riferimento", "id", "идентификатор"],
};
export function guessColumns(headers: string[]): Columns {
  const names = headers.map((h) => h.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase());
  return Object.fromEntries(columnKeys.map((key) => [key, names.findIndex((name) => aliases[key].includes(name))])) as Columns;
}
export type Preview = { rows: Row[]; error: "mapping" | number | null; repeated: number };
export function previewRows(table: string[][], map: Columns, defaults: {
  currency: string; month: string; decimal: DecimalMark; order: DateOrder; split: boolean;
}): Preview {
  const result: Preview = { rows: [], error: null, repeated: 0 };
  const required: Column[] = defaults.split ? ["date", "description", "debit", "credit"] : ["date", "description", "amount"];
  const mapped = [...required, "currency", "reference" as const].map((key) => map[key as Column]).filter((index) => index >= 0);
  if (table.length < 2 || table.length > 501 || required.some((key) => map[key] < 0) || new Set(mapped).size !== mapped.length) {
    return { ...result, error: "mapping" };
  }
  const seen = new Set<string>();
  for (let i = 1; i < table.length; i++) {
    const record = table[i]!;
    const get = (col: Column) => record[map[col]]?.trim() ?? "";
    const day = statementDate(get("date"), defaults.order);
    const currency = (map.currency < 0 ? defaults.currency : get("currency")).toUpperCase();
    const description = get("description"), reference = get("reference");
    let amount = statementAmount(get("amount"), currency, defaults.decimal);
    if (defaults.split) {
      const debit = statementAmount(get("debit") || "0", currency, defaults.decimal);
      const credit = statementAmount(get("credit") || "0", currency, defaults.decimal);
      amount = debit !== null && credit !== null && debit >= 0 && credit >= 0 && (debit === 0 || credit === 0) ? credit - debit : null;
    }
    if (!day || !inMonth(day, defaults.month) || !description || description.length > 180 || reference.length > 180
      || record.length !== table[0]!.length || !isCurrency(currency) || amount === null || !amount || Math.abs(amount) > maxAmount) {
      return { ...result, error: i + 1 };
    }
    const row: Row = { date: day, amount_minor: Math.abs(amount), kind: amount < 0 ? "expense" : "income", description, currency,
      ...(reference ? { reference } : {}) };
    const fingerprint = JSON.stringify(row);
    if (seen.has(fingerprint)) result.repeated++;
    seen.add(fingerprint);
    result.rows.push(row);
  }
  return result;
}

/** The signed statement amount fixes the direction even if a column is remapped. */
export function statementKinds(row: Row): readonly Row["kind"][] {
  return row.kind === "expense" ? ["expense", "refund", "transfer_out"] : ["income", "reimbursement", "transfer_in"];
}
export function statementRowKey(row: Row, index: number) {
  return JSON.stringify([index, row.date, row.currency, row.kind, row.amount_minor, row.description, row.reference]);
}
export function classifiedRows(rows: readonly Row[], choices: Readonly<Record<string, Row["kind"]>>): Row[] {
  return rows.map((row, index) => {
    const picked = choices[statementRowKey(row, index)];
    return picked && statementKinds(row).includes(picked) ? { ...row, kind: picked } : row;
  });
}

/** Only hide the mapping after a full valid parse. Ambiguous scales require a decision. */
export function suggestLayout(table: string[][], month: string, currency: string) {
  const map = guessColumns(table[0] ?? []);
  const split = map.amount < 0 && map.debit >= 0 && map.credit >= 0;
  const parse = (decimal: DecimalMark) => previewRows(table, map, { month, currency, decimal, order: "iso", split });
  const dot = parse(".");
  const comma = parse(",");
  const ambiguous = !dot.error && !comma.error &&
    dot.rows.some((row, i) => row.amount_minor !== comma.rows[i]?.amount_minor);
  const decimal: DecimalMark | "" = ambiguous ? "" : dot.error && !comma.error ? "," : ".";
  return { split, decimal, expanded: ambiguous || map.currency < 0 || !!(dot.error && comma.error) };
}
