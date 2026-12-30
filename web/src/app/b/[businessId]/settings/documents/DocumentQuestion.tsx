"use client";

import Image from "next/image";
import { useEffect, useState } from "react";
import { api } from "@/api/client";
import { unwrap } from "@/api/result";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { Button, InlineError } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { dateText } from "@/lib/dateInput";
import { currencyFractionDigits, majorToMinor } from "@/lib/format";
import type { OwnerDocument } from "./documentFields";
import { downloadOriginal } from "./downloads";

type Question = NonNullable<OwnerDocument["question"]>;

const labels = {
  total: "documents.amount", subtotal: "documents.subtotal", tax: "documents.tax", currency: "documents.currency", document_date: "documents.date",
  due_date: "documents.due", expiry_date: "documents.expiry", duplicate: "documents.duplicateQuestion",
} as const;

/** The backend returns a rasterized field crop scoped to this document and choice. */
function ChoiceCrop({ business, document, choice }: { business: string; document: string; choice: string }) {
  const { t } = useI18n();
  const [source, setSource] = useState("");
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const abort = new AbortController();
    let url: string | undefined;
    void unwrap<Blob>(api.GET("/v1/businesses/{business_id}/documents/{document_id}/crop", {
      params: { path: { business_id: business, document_id: document }, query: { choice } },
      signal: abort.signal, parseAs: "blob",
    })).then((blob) => {
      if (abort.signal.aborted) return;
      if (blob.type !== "image/png") { setFailed(true); return; }
      url = URL.createObjectURL(blob);
      setSource(url);
    }).catch(() => { if (!abort.signal.aborted) setFailed(true); });
    return () => { abort.abort(); if (url) URL.revokeObjectURL(url); };
  }, [business, document, choice]);
  if (failed) return <p className="text-xs text-ink-muted">{t("documents.cropMissing")}</p>;
  if (!source) return <p role="status" className="text-xs text-ink-muted">{t("common.loading")}</p>;
  return <Image src={source} width={320} height={120} alt={t("documents.crop")} unoptimized
    className="max-h-36 w-full rounded-lg bg-surface-muted object-contain" />;
}

export function DocumentQuestion({ id, doc, saved, stale }: {
  id: string; doc: OwnerDocument; saved: (doc: OwnerDocument) => void; stale: () => void;
}) {
  const { t, locale } = useI18n();
  const format = useBusinessFormat();
  const [saving, setSaving] = useState<string | null>(null);
  const [error, setError] = useState<unknown>();
  const question = doc.question;
  if (!question) return null;

  function optionText(field: Question["field"], value: string) {
    if (field === "duplicate") return t(value === "same_document" ? "documents.sameDocument" : "documents.separateDocuments");
    if (["total", "subtotal", "tax"].includes(field) && doc.fields.currency && /^\d+(?:\.\d+)?$/.test(value)) {
      const minor = majorToMinor(Number(value), doc.fields.currency);
      const fraction = value.split(".")[1] ?? "";
      if (fraction.length > currencyFractionDigits(doc.fields.currency)) return value;
      if (Number.isSafeInteger(minor)) return format.money(minor, doc.fields.currency);
    }
    if (["document_date", "due_date", "expiry_date"].includes(field) && /^\d{4}-\d{2}-\d{2}$/.test(value)) return dateText(value, locale);
    return value;
  }

  async function showOriginal(key: string) {
    setError(null);
    try { await downloadOriginal(id, key); } catch (cause) { setError(cause); }
  }

  async function answer(choice: string) {
    if (saving !== null) return;
    setSaving(choice);
    setError(null);
    try {
      const updated = await unwrap(api.POST("/v1/businesses/{business_id}/documents/{document_id}/answer", {
        params: { path: { business_id: id, document_id: doc.id } }, body: { choice, expected_updated_at: doc.updated_at },
      }));
      saved(updated);
    } catch (cause) {
      setError(cause);
      stale();
    } finally {
      setSaving(null);
    }
  }
  return <div className="space-y-3">
    <p className="font-medium text-ink">{question.field === "duplicate" ? t("documents.duplicateQuestion")
      : t("documents.which", { field: t(labels[question.field]) })}</p>
    <div className="flex flex-wrap gap-3">{question.options.map((option) =>
      <div key={option.key} className="grid min-w-32 max-w-full flex-1 content-end gap-2">
        {question.has_crop ? <ChoiceCrop business={id} document={doc.id} choice={option.key} /> : null}
        <Button variant="secondary" className="min-h-11" isLoading={saving === option.key} disabled={saving !== null}
          onClick={() => void answer(option.key)}><bdi>{optionText(question.field, option.value)}</bdi></Button>
      </div>)}</div>
    {(!question.has_crop || question.field === "duplicate") ? <div className="flex flex-wrap gap-2">
      <Button variant="ghost" className="min-h-11" onClick={() => void showOriginal(doc.id)}>{t("documents.original")}</Button>
      {question.field === "duplicate" && doc.duplicate_of ? <Button variant="ghost" className="min-h-11"
        onClick={() => void showOriginal(doc.duplicate_of!)}>{t("documents.previousOriginal")}</Button> : null}
    </div> : null}
    <InlineError error={error} />
  </div>;
}
