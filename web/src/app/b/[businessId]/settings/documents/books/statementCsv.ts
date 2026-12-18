import { isIsoDate } from "@/lib/dateInput";
import { currencyFractionDigits } from "@/lib/format";

export type Separator = "," | ";" | "\t";
export type DecimalMark = "," | ".";
export type DateOrder = "iso" | "dmy" | "mdy";

export function readCsv(text: string, separator: Separator): string[][] | null {
  const rows: string[][] = [];
  let row: string[] = [];
  let cell = "";
  let quoted = false;
  let endQuote = false;
  const source = text.replace(/^\uFEFF/, "");
  function finishRow() {
    row.push(cell.trim());
    if (row.some(Boolean)) rows.push(row);
    row = [];
    cell = "";
  }
  for (let i = 0; i < source.length; i++) {
    const ch = source[i];
    if (quoted) {
      if (ch !== '"') cell += ch;
      else if (source[i + 1] === '"') { cell += '"'; i++; }
      else { quoted = false; endQuote = true; }
    } else if (ch === separator) {
      row.push(cell.trim()); cell = ""; endQuote = false;
    } else if (ch === "\n" || ch === "\r") {
      if (ch === "\r" && source[i + 1] === "\n") i++;
      finishRow(); endQuote = false;
    } else if (endQuote) {
      if (ch !== " ") return null;
    } else if (ch === '"') {
      if (cell !== "") return null;
      quoted = true;
    } else cell += ch;
  }
  if (quoted) return null;
  finishRow();
  return rows;
}

export function statementDate(raw: string, order: DateOrder): string | null {
  if (isIsoDate(raw)) return raw;
  if (order === "iso") return null;
  const parts = /^(\d{1,2})([-/.])(\d{1,2})\2(\d{4})$/.exec(raw);
  if (!parts) return null;
  const [day, month] = order === "dmy" ? [parts[1]!, parts[3]!] : [parts[3]!, parts[1]!];
  const iso = `${parts[4]}-${month.padStart(2, "0")}-${day.padStart(2, "0")}`;
  return isIsoDate(iso) ? iso : null;
}

/** Integer arithmetic preserves the currency's smallest unit, including JPY and KWD. */
export function statementAmount(raw: string, currency: string, mark: DecimalMark): number | null {
  if (!/^[A-Z]{3}$/.test(currency)) return null;
  const text = raw.trim();
  const sign = text.startsWith("-") ? -1 : 1;
  const [whole, fraction = "", extra] = text.replace(/^[+-]/, "").split(mark);
  if (extra !== undefined || !whole) return null;
  const other = mark === "." ? "," : ".";
  const grouping = whole.includes(other) ? other : /[ \u00a0\u202f]/.test(whole) ? " " : null;
  const groups = grouping === " " ? whole.split(/[ \u00a0\u202f]/) : grouping ? whole.split(grouping) : [whole];
  if (!groups.every((group, index) => index === 0 ? /^\d+$/.test(group) && (groups.length === 1 || group.length <= 3) : /^\d{3}$/.test(group))) return null;
  const digits = currencyFractionDigits(currency);
  if (!/^\d*$/.test(fraction) || fraction.length > digits || text.endsWith(mark)) return null;
  const value = Number(groups.join("") + fraction.padEnd(digits, "0")) * sign;
  return Number.isSafeInteger(value) ? value : null;
}
