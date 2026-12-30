import type { RequestBody, Schema } from "@/api/types";
import { CURRENCY_MINOR_DIGITS } from "@/lib/currencyDigits.generated";
import { isIsoDate } from "@/lib/dateInput";
import { statementAmount } from "./statementCsv";

export type Book = Schema<"BookView">;
export type Entry = Schema<"BookEntry">;
export type Source = Schema<"BookSource">;
export type Total = Schema<"BookTotal">;
type Body = RequestBody<"/v1/businesses/{business_id}/documents/books/{month}", "post">;
export type Row = NonNullable<Body["rows"]>[number];
export type Command = Omit<Body, "expected_revision">;
export type Submit = (command: Command) => Promise<boolean>;
export const kinds = ["income", "expense", "refund", "reimbursement", "transfer_in", "transfer_out"] as const;
export const categories = ["supplies", "rent", "utilities", "transport", "services", "fees", "other"] as const;
export const maxAmount = 999_999_999_999;
export const maxBalance = 999_999_999_999_999;

export const isCurrency = (value: string) => Object.hasOwn(CURRENCY_MINOR_DIGITS, value) && value !== "XXX" && value !== "XTS";
export const inMonth = (value: string, month: string) => isIsoDate(value) && value.slice(0, 7) === month;
export const outgoing = (kind: Entry["kind"]) => kind === "expense" || kind === "refund" || kind === "transfer_out";
export function enteredMinor(text: string, currency: string) {
  return statementAmount(text, currency, text.includes(",") ? "," : ".");
}
export function possibleMatches(doc: Source, entries: Entry[]): Entry[] {
  return entries.filter((e) => !e.voided && !e.document_id && e.kind === "expense"
    && e.currency === doc.currency && e.amount_minor === doc.amount_minor);
}

export function expenseBreakdown(entries: readonly Entry[]) {
  type Category = NonNullable<Entry["category"]> | "uncategorized";
  const totals = new Map<string, Map<Category, number>>();
  for (const entry of entries) {
    if (entry.voided || (entry.kind !== "expense" && entry.kind !== "reimbursement")) continue;
    const amounts = totals.get(entry.currency) ?? new Map<Category, number>();
    const category = entry.category ?? "uncategorized";
    amounts.set(category, (amounts.get(category) ?? 0) + (entry.kind === "expense" ? 1 : -1) * entry.amount_minor);
    totals.set(entry.currency, amounts);
  }
  return [...totals].map(([currency, amounts]) => [currency, [...amounts].sort((a, b) => b[1] - a[1])] as const);
}


export function previousMonth(month: string): string {
  const [year, number] = month.split("-").map(Number);
  return number === 1 ? `${year! - 1}-12` : `${year}-${String(number! - 1).padStart(2, "0")}`;
}
