import type { components } from "@/api/schema";
import { currencyFractionDigits, decimalInputValue, majorToMinor, minorToMajor, moneyInputProblem, parseDecimalInput } from "@/lib/format";
import { CURRENCY_MINOR_DIGITS } from "@/lib/currencyDigits.generated";

export type OwnerDocument = components["schemas"]["AccountingDocumentView"];
type Fields = components["schemas"]["AccountingFields"];
type Kind = OwnerDocument["kind"];
type MediaType = OwnerDocument["media_type"];
type Category = NonNullable<Fields["category"]>;
export const kinds = ["receipt", "invoice", "contract", "permit", "unknown"] as const satisfies readonly Kind[];
export const categories = ["supplies", "rent", "utilities", "transport", "services", "fees", "other"] as const satisfies readonly Category[];
const mediaTypes: ReadonlySet<string> = new Set(["image/jpeg", "image/png", "image/webp", "application/pdf"]);

export function supportedOriginal(file: Pick<File, "type" | "size">): file is File & { type: MediaType } {
  return file.size > 0 && file.size <= 5 * 1024 * 1024 && mediaTypes.has(file.type);
}

export function createDraft(doc: OwnerDocument) {
  const f = doc.fields;
  const money = (minor?: number | null) => minor == null || !f.currency ? "" : decimalInputValue(minorToMajor(minor, f.currency), currencyFractionDigits(f.currency));
  return { kind: doc.kind, date: f.document_date ?? "", due: f.due_date ?? "", expiry: f.expiry_date ?? "", vendor: f.vendor ?? "",
    currency: f.currency ?? "", category: f.category ?? "", include: doc.include_in_spend, amount: money(f.amount_minor),
    subtotal: money(f.subtotal_minor), tax: money(f.tax_minor), taxId: f.tax_id ?? "" };
}
export type Draft = ReturnType<typeof createDraft>;

export function reviewFields(draft: Draft): Fields | null {
  const currency = draft.currency.trim().toUpperCase() || null;
  if (currency && !Object.hasOwn(CURRENCY_MINOR_DIGITS, currency)) return null;
  function minor(input: string): number | null {
    if (!input.trim()) return null;
    if (!currency || moneyInputProblem(input, currency)) return NaN;
    const major = parseDecimalInput(input, currency);
    return major === null ? NaN : majorToMinor(major, currency);
  }
  const amount = minor(draft.amount), subtotal = minor(draft.subtotal), tax = minor(draft.tax);
  if ([amount, subtotal, tax].some((value) => value !== null && !Number.isSafeInteger(value))) return null;
  if (draft.include && (amount === null || !currency || !draft.date)) return null;
  return {
    document_date: draft.date || null, amount_minor: amount, subtotal_minor: subtotal, tax_minor: tax, tax_id: draft.taxId.trim() || null,
    currency, vendor: draft.vendor.trim() || null, category: categories.find((item) => item === draft.category) ?? null,
    due_date: draft.due || null, expiry_date: draft.expiry || null,
  };
}

export function base64Of(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(reader.error);
    reader.onload = () => resolve(String(reader.result).split(",", 2)[1] ?? "");
    reader.readAsDataURL(file);
  });
}
