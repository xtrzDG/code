"use client";

import { useState, type FormEvent } from "react";
import { api } from "@/api/client";
import { isApiError } from "@/api/errors";
import { unwrap } from "@/api/result";
import { Button, Checkbox, ConfirmDialog, DateField, Field, InlineError, Input, Select } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { categories, kinds, createDraft, reviewFields, type Draft, type OwnerDocument } from "./documentFields";
import { downloadOriginal } from "./downloads";
import { DocumentFacts } from "./DocumentFacts";

export function ReviewCard({ id, doc, saved, removed }: { id: string; doc: OwnerDocument; saved: (doc: OwnerDocument) => void; removed: () => void }) {
  const { t } = useI18n();
  const [draft, setDraft] = useState(() => createDraft(doc));
  const [error, setError] = useState<unknown>();
  const [invalid, setInvalid] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [pending, setPending] = useState(false);
  const path = { business_id: id, document_id: doc.id };
  function change<K extends keyof Draft>(key: K, value: Draft[K]) { setDraft((before) => ({ ...before, [key]: value })); setInvalid(false); }
  async function action(fn: () => Promise<void>) {
    setPending(true); setError(null);
    try { await fn(); } catch (cause) { setError(cause); } finally { setPending(false); }
  }
  async function review(event: FormEvent) {
    event.preventDefault();
    const fields = reviewFields(draft);
    if (!fields) { setInvalid(true); return; }
    await action(async () => {
      const updated = await unwrap(api.PUT("/v1/businesses/{business_id}/documents/{document_id}", { params: { path }, body: {
        fields, kind: draft.kind, include_in_spend: draft.include, expected_updated_at: doc.updated_at,
      }}));
      saved(updated);
    });
  }
  return <div className="space-y-3">
    <p className="text-sm text-ink-muted">{t(`documents.states.${doc.state}`)}</p>
    <DocumentFacts doc={doc} />
    <Button variant="secondary" className="min-h-11" disabled={pending} onClick={() => void action(() => downloadOriginal(id, doc.id))}>{t("documents.original")}</Button>
    <details>
      <summary className="inline-flex min-h-11 cursor-pointer items-center rounded-md font-medium text-accent">{t("documents.review")}</summary>
    <form className="grid gap-4" onSubmit={review}>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label={t("documents.kind")}>{(a) => <Select {...a} value={draft.kind} onChange={(e) => change("kind", e.target.value as Draft["kind"])}>
          {kinds.map((kind) => <option key={kind} value={kind}>{t(kind === "unknown" ? "documents.unknownType" : `documents.${kind}`)}</option>)}</Select>}</Field>
        <Field label={t("documents.vendor")}>{(a) => <Input {...a} value={draft.vendor} maxLength={160} onChange={(e) => change("vendor", e.target.value)} />}</Field>
        <Field label={t("documents.category")}>{(a) => <Select {...a} value={draft.category} onChange={(e) => change("category", e.target.value)}>
          <option value="">{t("documents.unknown")}</option>{categories.map((key) => <option value={key} key={key}>{t(key === "other" ? "documents.otherExpense" : `documents.${key}`)}</option>)}</Select>}</Field>
        {(["amount", "subtotal", "tax"] as const).map((key) =>
          <Field key={key} label={t(`documents.${key}`)}>{(a) => <Input {...a} value={draft[key]} inputMode="decimal" dir="ltr"
            onChange={(e) => change(key, e.target.value)} />}</Field>)}
        <Field label={t("documents.taxId")}>{(a) => <Input {...a} value={draft.taxId} dir="ltr" onChange={(e) => change("taxId", e.target.value)} />}</Field>
        <Field label={t("documents.currency")}>{(a) => <Input {...a} value={draft.currency} dir="ltr" maxLength={3} onChange={(e) => change("currency", e.target.value.toUpperCase())} />}</Field>
        {(["date", "due", "expiry"] as const).map((key) =>
          <Field key={key} label={t(`documents.${key}`)}>{(a) => <DateField {...a} value={draft[key]} onChange={(value) => change(key, value)} clearable />}</Field>)}
      </div>
      <Checkbox className="min-h-11 items-center" label={t("documents.include")} checked={draft.include} onChange={(e) => change("include", e.target.checked)} />
      {invalid && <p role="alert" className="text-danger">{t("documents.badAmount")}</p>}
      <div><Button type="submit" className="min-h-11" isLoading={pending}>{t("documents.confirm")}</Button></div>
    </form>
    </details>
    <InlineError error={error} />
    {isApiError(error) && error.status === 409 ? <Button variant="secondary" className="min-h-11" onClick={removed}>{t("documents.reloadList")}</Button> : null}
    <Button variant="danger-ghost" className="min-h-11" disabled={pending} onClick={() => setDeleting(true)}>{t("documents.remove")}</Button>
    <ConfirmDialog open={deleting} onClose={() => setDeleting(false)} isPending={pending} title={t("documents.remove")}
      description={t("documents.confirmRemove")} confirmLabel={t("documents.remove")} onConfirm={() => action(async () => {
        await unwrap(api.DELETE("/v1/businesses/{business_id}/documents/{document_id}", { params: { path } })); setDeleting(false); removed();
      })} />
  </div>;
}
