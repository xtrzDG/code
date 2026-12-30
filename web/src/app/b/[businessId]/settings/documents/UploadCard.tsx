"use client";

import { useId, useRef, useState } from "react";
import { api } from "@/api/client";
import { unwrap } from "@/api/result";
import { Button, InlineError } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { base64Of, supportedOriginal, type OwnerDocument } from "./documentFields";

export function UploadButton({ id, replaces, saved }: { id: string; replaces?: string; saved: (doc: OwnerDocument) => void }) {
  const { t } = useI18n();
  const hint = useId();
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState<unknown>();
  const [invalid, setInvalid] = useState(false);

  async function upload(file: File | undefined) {
    if (!file || busy) return;
    setFailed(null);
    if (!supportedOriginal(file)) { setInvalid(true); return; }
    setBusy(true);
    setInvalid(false);
    try {
      const document = await unwrap(api.POST("/v1/businesses/{business_id}/documents", {
        params: { path: { business_id: id } },
        body: { replaces_document_id: replaces, media_type: file.type, data_base64: await base64Of(file) },
      }));
      saved(document);
    } catch (cause) {
      setFailed(cause);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="space-y-2">
      <input ref={input} type="file" className="hidden" aria-label={t("documents.file")} accept="image/jpeg,image/png,image/webp,application/pdf"
        onChange={(event) => { const file = event.target.files?.[0]; event.target.value = ""; void upload(file); }} />
      <Button className="min-h-11" variant={replaces ? "secondary" : "primary"} aria-describedby={hint}
        isLoading={busy} loadingText={t("documents.processing")} onClick={() => input.current?.click()}>
        {replaces ? t("documents.betterPhoto") : t("documents.upload")}
      </Button>
      <p id={hint} className="text-xs text-ink-muted">{t("documents.limit")}</p>
      {invalid ? <p role="alert" className="text-sm text-danger">{t("documents.invalid")}</p> : null}
      <InlineError error={failed} />
    </div>
  );
}
