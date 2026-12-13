"use client";

import Link from "next/link";
import { businessPath } from "@/lib/navigation";
import { CashBooks } from "./books/CashBooks";
import { useEffect, useRef, useState } from "react";
import { api } from "@/api/client";
import { useDocumentsAvailability } from "@/api/documents";
import { invalidate } from "@/api/queryCache";
import { queryKeys } from "@/api/queryKeys";
import { unwrap } from "@/api/result";
import { useQuery } from "@/api/useQuery";
import { useBusiness, useBusinessFormat } from "@/components/business/BusinessContext";
import { Badge, Button, Card, ErrorState, InlineError, Modal } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { dateText } from "@/lib/dateInput";
import { DocumentHistory, DocumentIntake, DocumentWeek } from "./DocumentIntake";
import { DocumentQuestion } from "./DocumentQuestion";
import { MonthlySpend } from "./MonthlySpend";
import { ReviewCard } from "./ReviewCard";
import { UploadButton } from "./UploadCard";
import type { OwnerDocument } from "./documentFields";

export function DocumentsScreen({ showBooks = false }: { showBooks?: boolean }) {
  const { t } = useI18n();
  return <div className="space-y-5">
    <h1 className="text-2xl font-semibold tracking-tight text-ink">{t("books.accountant")}</h1>
    <AccountantContent showBooks={showBooks} />
  </div>;
}

function AccountantContent({ showBooks }: { showBooks: boolean }) {
  const { business, isOwner, isPlatformAdmin } = useBusiness();
  const { t } = useI18n();
  const permitted = isOwner || isPlatformAdmin;
  const availability = useDocumentsAvailability(business.id, permitted);
  if (!permitted) return <p>{t("documents.unavailable")}</p>;
  if (availability.isLoading) return <p role="status">{t("common.loading")}</p>;
  if (availability.error) return <ErrorState error={availability.error} onRetry={availability.reload} />;
  if (!availability.data?.enabled) return <p>{t("documents.unavailable")}</p>;
  const base = businessPath(business.id, "settings/documents");
  return <>
    <nav aria-label={t("books.workspace")} className="flex w-fit max-w-full flex-wrap gap-1 rounded-xl border border-line bg-surface-muted p-1">
      {([[true, base + "?view=books", t("books.title")], [false, base, t("documents.title")]] as const).map(([books, href, label]) =>
        <Link key={href} href={href} aria-current={showBooks === books ? "page" : undefined}
          className={`inline-flex min-h-11 items-center rounded-lg px-4 text-sm font-semibold focus-visible:outline-focus ${showBooks === books ? "bg-surface text-ink shadow-sm" : "text-ink-muted"}`}>{label}</Link>)}
    </nav>
    {showBooks ? <CashBooks key={business.id} /> : <DocumentWorkspace key={business.id} id={business.id} timezone={business.timezone} />}
  </>;
}

const needsOwner = (doc: OwnerDocument) => doc.state === "needs_one_answer" || doc.state === "unreadable" || doc.state === "extraction_unavailable";

function DocumentWorkspace({ id, timezone }: { id: string; timezone: string }) {
  const { t } = useI18n();
  const [announcement, setAnnouncement] = useState<Pick<OwnerDocument, "id" | "updated_at" | "state"> | null>(null);
  const [stack, setStack] = useState<(string | null)[]>([null]);
  const [opened, setOpened] = useState<OwnerDocument | null>(null);
  const cursor = stack.at(-1) ?? null;
  const docs = useQuery(queryKeys.documents.list(id, cursor), () => api.GET("/v1/businesses/{business_id}/documents",
    { params: { path: { business_id: id }, query: { limit: "25", cursor: cursor ?? undefined } } }));
  const rows = docs.data?.items ?? [];
  const focusExceptions = useRef(false);
  useEffect(() => {
    if (focusExceptions.current && cursor === null && !docs.isFetching) {
      document.getElementById("document-exceptions")?.focus();
      focusExceptions.current = false;
    }
  }, [cursor, docs.isFetching]);

  function refresh() {
    invalidate(queryKeys.documents.lists(id));
    invalidate(queryKeys.documents.weekly(id));
    invalidate(queryKeys.documents.months(id));
  }
  function saved(doc: OwnerDocument) {
    setStack([null]);
    if (cursor === null) docs.setData((page) => page && { ...page, items: [doc, ...page.items.filter((row) => row.id !== doc.id)] });
    // A background answer can finish after the owner opens a different original.
    setOpened((current) => current?.id === doc.id ? null : current);
    invalidate(queryKeys.documents.history(id, doc.id), { refetchActive: false });
    refresh();
    setAnnouncement({ id: doc.id, updated_at: doc.updated_at, state: doc.state });
  }
  function removed() {
    if (!opened) return;
    setAnnouncement((current) => current?.id === opened.id ? null : current);
    invalidate(queryKeys.documents.history(id, opened.id), { refetchActive: false });
    setOpened((current) => current?.id === opened.id ? null : current);
    refresh();
  }
  const row = (doc: OwnerDocument) => <DocumentRow key={doc.id + doc.updated_at} id={id} doc={doc} saved={saved}
    details={() => setOpened(doc)} refresh={refresh} />;
  const exceptions = rows.filter(needsOwner);
  const filed = rows.filter((doc) => !needsOwner(doc));
  return <div className="grid gap-5">
    <p role="status" aria-live="polite" aria-atomic="true" className="sr-only">
      {announcement && <span key={announcement.id + announcement.updated_at}>{t(`documents.states.${announcement.state}`)}</span>}
    </p>
    <DocumentWeek id={id} onExceptions={() => {
      if (cursor === null) document.getElementById("document-exceptions")?.focus();
      else { focusExceptions.current = true; setStack([null]); }
    }} />
    <div id="document-exceptions" tabIndex={-1}>
    {exceptions.length > 0 ? <Card title={t("documents.exceptions")}><ul className="divide-y divide-line">{exceptions.map(row)}</ul></Card> : null}
    </div>
    <DocumentIntake id={id} saved={saved} />
    {docs.error ? <ErrorState error={docs.error} onRetry={docs.reload} /> : null}
    {docs.isLoading && !docs.data ? <p role="status">{t("common.loading")}</p> : null}
    {(filed.length > 0 || docs.data && rows.length === 0) ? <Card title={t("documents.list")}>
      {filed.length === 0 ? <p className="text-ink-muted">{t("documents.empty")}</p> : <ul className="divide-y divide-line">{filed.map(row)}</ul>}
    </Card> : null}
    {(stack.length > 1 || docs.data?.next_cursor) ? <div className="flex flex-wrap gap-2">
      {stack.length > 1 && <Button variant="ghost" className="min-h-11" onClick={() => setStack((s) => s.slice(0, -1))}>{t("documents.previous")}</Button>}
      {docs.data?.next_cursor && <Button variant="ghost" className="min-h-11" onClick={() => setStack([...stack, docs.data!.next_cursor])}>{t("documents.next")}</Button>}
    </div> : null}
    <MonthlySpend id={id} timezone={timezone} />
    <p className="text-xs text-ink-muted">{t("documents.notice")}</p>
    <Modal open={opened !== null} onClose={() => setOpened(null)} title={t("documents.more")}>
      {opened && <div className="space-y-4">
        <ReviewCard key={opened.id + opened.updated_at} id={id} doc={opened} saved={saved} removed={removed} />
        <DocumentHistory id={id} document={opened.id} />
      </div>}
    </Modal>
  </div>;
}

function DocumentRow({ id, doc, details, saved, refresh }: {
  id: string; doc: OwnerDocument; details: () => void; saved: (doc: OwnerDocument) => void; refresh: () => void;
}) {
  const { t, locale } = useI18n();
  const format = useBusinessFormat();
  const [action, setAction] = useState<"undo" | "retry" | null>(null);
  const [error, setError] = useState<unknown>();
  async function apply(operation: "undo" | "retry") {
    if (action) return;
    setAction(operation);
    setError(null);
    try {
      saved(await unwrap(api.POST(`/v1/businesses/{business_id}/documents/{document_id}/${operation}`, {
        params: { path: { business_id: id, document_id: doc.id } }, body: { expected_updated_at: doc.updated_at },
      })));
    } catch (cause) { setError(cause); refresh(); }
    finally { setAction(null); }
  }
  const busy = action !== null || doc.state === "uploading" || doc.state === "deleting";
  return <li className="space-y-3 py-3">
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
      <span className="min-w-0 break-words font-medium"><bdi>{doc.fields.vendor ?? t(doc.kind === "unknown" ? "documents.unknownType" : `documents.${doc.kind}`)}</bdi></span>
      {doc.fields.amount_minor != null && doc.fields.currency ? <bdi>{format.money(doc.fields.amount_minor, doc.fields.currency)}</bdi> : null}
      {doc.fields.document_date ? <span className="text-sm text-ink-muted">{dateText(doc.fields.document_date, locale)}</span> : null}
      <Badge tone={needsOwner(doc) ? "warning" : doc.state === "auto_accepted" || doc.state === "reviewed" ? "success" : "neutral"}>{t(`documents.states.${doc.state}`)}</Badge>
    </div>
    {doc.state === "needs_one_answer" ? <DocumentQuestion id={id} doc={doc} saved={saved} stale={refresh} /> : null}
    {doc.state === "extraction_unavailable" ? <div className="space-y-2">
      <p className="text-sm text-ink-muted">{t("documents.serviceUnavailable")}</p>
      {doc.can_retry ? <Button variant="secondary" className="min-h-11" isLoading={action === "retry"}
        onClick={() => void apply("retry")}>{t("documents.retry")}</Button> : null}
    </div> : null}
    {doc.state === "unreadable" ? <div className="space-y-2">
      <p className="text-sm text-ink-muted">{t("documents.failed")}</p>
      <UploadButton id={id} replaces={doc.id} saved={saved} />
    </div> : null}
    <div className="flex flex-wrap gap-2">
      <Button variant="ghost" className="min-h-11" disabled={busy} onClick={details}>{t("documents.more")}</Button>
      {doc.can_undo ? <Button variant="secondary" className="min-h-11" isLoading={action === "undo"} onClick={() => void apply("undo")}>{t("documents.undo")}</Button> : null}
    </div>
    <InlineError error={error} />
  </li>;
}
