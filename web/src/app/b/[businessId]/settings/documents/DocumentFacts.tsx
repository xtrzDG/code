"use client";

import { useBusinessFormat } from "@/components/business/BusinessContext";
import { useI18n } from "@/i18n/client";
import type { MessageKey } from "@/i18n/translate";
import { dateText } from "@/lib/dateInput";
import type { OwnerDocument } from "./documentFields";

export function DocumentFacts({ doc }: { doc: OwnerDocument }) {
  const format = useBusinessFormat();
  const { t, locale } = useI18n();
  const f = doc.fields;
  function money(minor?: number | null) {
    return f.currency && minor != null ? format.money(minor, f.currency) : null;
  }
  function day(raw?: string | null) { return raw ? dateText(raw, locale) : null; }
  const rows: [MessageKey, string | null | undefined][] = [
    ["documents.kind", doc.kind === "unknown" ? null : t(`documents.${doc.kind}`)],
    ["documents.vendor", f.vendor], ["documents.date", day(f.document_date)],
    ["documents.amount", money(f.amount_minor)], ["documents.subtotal", money(f.subtotal_minor)],
    ["documents.tax", money(f.tax_minor)], ["documents.currency", f.currency],
    ["documents.taxId", f.tax_id], ["documents.category", f.category ? t(f.category === "other" ? "documents.otherExpense" : `documents.${f.category}`) : null],
    ["documents.due", day(f.due_date)], ["documents.expiry", day(f.expiry_date)],
  ];
  return <dl className="divide-y divide-line">{rows.filter(([, value]) => value != null && value !== "").map(([label, value]) =>
    <div key={label} className="grid grid-cols-2 gap-2 py-2 text-sm">
      <dt className="text-ink-muted">{t(label)}</dt><dd className="min-w-0 break-words text-end font-medium"><bdi>{value}</bdi></dd>
    </div>)}</dl>;
}
