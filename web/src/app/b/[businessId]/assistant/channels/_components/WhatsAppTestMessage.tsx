"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";
import { ErrorState } from "@/components/ui";
import { useI18n } from "@/i18n/client";

import { usableLinks } from "../_lib/share";

/** Focus follows a successful sign-in by this owner, once. Visiting an already connected channel leaves focus in place. */
export function useWhatsAppTestFocus() {
  const [requested, setRequested] = useState(false);
  const onShown = useCallback(() => setRequested(false), []);
  return { request: () => setRequested(true), onShown: requested ? onShown : undefined };
}

/** Open the connected account by its public number, never by its Graph account ID. */
export function WhatsAppTestMessage({ businessId, onShown }: { businessId: string; onShown?: () => void }) {
  const { t } = useI18n();
  const section = useRef<HTMLDivElement>(null);
  const links = useQuery(queryKeys.channels.share(businessId, ""), () =>
    api.GET("/v1/businesses/{business_id}/share-links", { params: { path: { business_id: businessId } } }),
  );
  const link = usableLinks(links.data).find((item) => item.kind === "whatsapp");
  const ready = !links.isFetching && Boolean(links.data || links.error);
  useEffect(() => {
    if (!onShown || !ready) return;
    // Closing a native dialog restores focus to its opener. Move focus after that restoration.
    const frame = requestAnimationFrame(() => {
      const target = section.current?.querySelector<HTMLElement>("a, button") ?? section.current;
      if (target && !document.querySelector("dialog[open]")) {
        target.scrollIntoView({ block: "center" });
        target.focus({ preventScroll: true });
      }
      onShown();
    });
    return () => cancelAnimationFrame(frame);
  }, [ready, onShown]);
  return (
    <div ref={section} tabIndex={-1} className="mt-3 text-sm">
      {links.error && !links.data ? <ErrorState error={links.error} onRetry={links.reload} /> :
        !links.data ? <p role="status" className="text-ink-muted">{t("common.loading")}</p> :
        !link ? <p className="text-ink-muted">{t("metaConnect.testMissingNumber")}</p> : <>
          <a href={link.url} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center rounded px-2 font-semibold text-accent underline focus-visible:outline-2 focus-visible:outline-focus">
            {t("metaConnect.testMessage")}
          </a>
          <p className="text-ink-muted">{t("metaConnect.testHint")}</p>
        </>}
    </div>
  );
}
