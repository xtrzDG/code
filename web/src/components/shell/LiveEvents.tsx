"use client";

/**
 * The live cabinet of a business: one event stream per tab keeps every
 * shown list fresh (src/api/events.ts), the attention counts behind the
 * navigation badges and the tab title reload with each change, and a
 * customer who needs a person brings a toast (and, if the person turned it
 * on, a chime). The counts are counts only (no audit entry); without a
 * live stream they are polled once a minute instead.
 */

import { usePathname, useRouter } from "next/navigation";
import { createContext, useContext, useMemo, type ReactNode } from "react";

import { api } from "@/api/client";
import type { LiveStreamStatus } from "@/api/events";
import { conversationsIn, type LiveEvent } from "@/api/liveEvents";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";
import { useBusiness } from "@/components/business/BusinessContext";
import { useAutoReload } from "@/components/insights/useAutoReload";
import { useToast } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { attentionCountsFrom, waitingTotal, type AttentionCounts } from "@/lib/inboxBadges";
import { businessLocation, conversationPath, inboxPath, isConversationPath } from "@/lib/navigation";
import { canOpenPage } from "@/lib/sections";

import { playChime, useChimePreference, useChimeUnlock } from "./chime";
import { useDocumentTitleCount } from "./useDocumentTitleCount";
import { useLiveStream } from "./useLiveStream";
import { useMemberRole } from "./useMemberRole";

export interface LiveCabinet {
  counts: AttentionCounts | null;
  status: LiveStreamStatus;
  reconnect: () => void;
}

const LiveContext = createContext<LiveCabinet | null>(null);

const FALLBACK_POLL_MS = 60_000;

function skipReload(): void {}

function useLoadedAttentionCounts(businessId: string, enabled: boolean, isLive: boolean): AttentionCounts | null {
  const counts = useQuery(
    queryKeys.inbox.counts(businessId),
    () => api.GET("/v1/businesses/{business_id}/attention-counts", { params: { path: { business_id: businessId } } }),
    { enabled },
  );
  const poll = enabled && !isLive;
  useAutoReload(poll ? counts.reload : skipReload, { intervalMs: poll ? FALLBACK_POLL_MS : null });
  const data = counts.data;
  return useMemo<AttentionCounts | null>(() => (data ? attentionCountsFrom(data) : null), [data]);
}

export function LiveEventsProvider({ enabled, children }: { enabled: boolean; children: ReactNode }) {
  const { t } = useI18n();
  const toast = useToast();
  const router = useRouter();
  const { business } = useBusiness();
  const [isChimeOn] = useChimePreference();
  useChimeUnlock(isChimeOn);

  const pathname = usePathname();
  const onEvent = (event: LiveEvent) => {
    if (event.event !== "handoff.created") {
      return;
    }
    if (isChimeOn) {
      playChime();
    }
    if (businessLocation(pathname)?.page === "inbox" && !isConversationPath(pathname)) {
      // The inbox in front of the person counts it already.
      return;
    }
    const [conversationId] = conversationsIn(event);
    toast.show({
      tone: "info",
      title: t("live.needsPersonTitle"),
      durationMs: 10_000,
      action: {
        label: t("live.needsPersonOpen"),
        onAction: () => router.push(conversationId ? conversationPath(business.id, conversationId) : inboxPath(business.id, "needs_person")),
      },
    });
  };
  const { status, reconnect } = useLiveStream(business.id, enabled, onEvent);
  const counts = useLoadedAttentionCounts(business.id, enabled, status === "live");
  const role = useMemberRole();
  const waiting = waitingTotal(counts, canOpenPage("assistant/channels", role));
  useDocumentTitleCount(enabled ? waiting : 0);
  const value = useMemo<LiveCabinet>(() => ({ counts, status, reconnect }), [counts, status, reconnect]);
  return <LiveContext.Provider value={value}>{children}</LiveContext.Provider>;
}

/** The attention counts, or null while they load (and before the assistant exists). */
export function useAttentionCounts(): AttentionCounts | null {
  return useContext(LiveContext)?.counts ?? null;
}

/** The live stream's state; null outside a business (the admin pages). */
export function useLiveCabinet(): LiveCabinet | null {
  return useContext(LiveContext);
}
