"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { usePlans } from "@/api/catalog";
import { api } from "@/api/client";
import type { ApiError, ErrorMessageOverrides } from "@/api/errors";
import { queryKeys } from "@/api/queryKeys";
import { sectionQueries } from "@/api/sectionQueries";
import { useMutation } from "@/api/useMutation";
import { useQuery } from "@/api/useQuery";
import { useBusiness } from "@/components/business/BusinessContext";
import { Alert, Card, ConfirmDialog, ErrorState, LoadingRegion, PageHeader, useToast } from "@/components/ui";
import { OwnerOnlyNote } from "@/components/workspace/OwnerOnly";
import { LiveStatus } from "@/components/shell/LiveStatus";
import { useI18n } from "@/i18n/client";
import { COMPACT_SCREEN_QUERY, useMediaQuery } from "@/lib/useMediaQuery";

import { CalendarReturnAlert } from "./_components/CalendarReturnAlert";
import { CallForwardingCard } from "./_components/CallForwardingCard";
import { ChannelCard } from "./_components/ChannelCard";
import { ChannelPagesNav } from "./_components/ChannelPagesNav";
import { ChannelsSkeleton } from "./_components/ChannelsSkeleton";
import { CHANNEL_NAMES } from "./_components/channelMeta";
import { ConnectChannelModal } from "./_components/ConnectChannelModal";
import { GoogleCalendarCard } from "./_components/GoogleCalendarCard";
import { DisconnectPhoneNote } from "./_components/phoneLine/DisconnectPhoneNote";
import { PhoneNumberPanel } from "./_components/phoneLine/PhoneNumberPanel";
import { ShareSection } from "./_components/ShareSection";
import { STAFF_TEMPLATES_ID, StaffTemplatesEditor } from "./_components/StaffTemplatesEditor";
import { StaffTelegramCard } from "./_components/StaffTelegramCard";
import { useWhatsAppTestFocus } from "./_components/WhatsAppTestMessage";
import { WebChatSection } from "./_components/WebChatSection";
import {
  channelPathName,
  CONNECTABLE_CHANNELS,
  findChannel,
  isChannelInPlan,
  isChannelOn,
  markChannelDisabled,
  upsertChannel,
  type ConnectableChannel,
} from "./_lib/channels";
import { reopenForWhatsApp } from "./_lib/metaSignIn";
import type { ChannelFix } from "./_lib/channelHealth";
import { channelSubpagePath, subpageOfAnchor } from "./_lib/channelPages";
import type { ConnectChannelBody } from "./_lib/connectForm";
import { staffTemplatesKey } from "./_lib/staffTemplates";
import { withoutCalendarReturn, type CalendarReturn } from "./_lib/calendarReturn";

const CONNECT_ERRORS: ErrorMessageOverrides = {
  conflict: "channels.errors.accountTaken",
  external_service_error: "channels.errors.provider",
};

/** Customer channels, calendar and staff notifications. On a phone, anchored sections have their own pages. */
export function ChannelsScreen({ calendarReturn: initialCalendarReturn }: { calendarReturn: CalendarReturn | null }) {
  const { t } = useI18n();
  const [calendarReturn, setCalendarReturn] = useState(initialCalendarReturn);
  useEffect(() => {
    if (initialCalendarReturn === null) {
      return;
    }
    // A reload or a shared link must not show the notice again. A null state
    // keeps Next's router in sync with the new address.
    const query = withoutCalendarReturn(window.location.search);
    window.history.replaceState(null, "", `${window.location.pathname}${query ? `?${query}` : ""}`);
  }, [initialCalendarReturn]);
  const toast = useToast();
  const router = useRouter();
  const { business, isOwner } = useBusiness();
  const isCompact = useMediaQuery(COMPACT_SCREEN_QUERY);
  useEffect(() => {
    const subpage = isCompact ? subpageOfAnchor(window.location.hash) : null;
    if (subpage) {
      router.replace(channelSubpagePath(business.id, subpage));
    }
  }, [isCompact, router, business.id]);
  const testFocus = useWhatsAppTestFocus();
  const [connecting, setConnecting] = useState<ConnectableChannel | null>(null);
  const [disconnecting, setDisconnecting] = useState<ConnectableChannel | null>(null);
  // Failures inside dialogs are shown in them (toasts sit under an open dialog).
  const [connectError, setConnectError] = useState<ApiError | null>(null);
  const [disconnectError, setDisconnectError] = useState<ApiError | null>(null);

  const channelsQuery = sectionQueries.channels(business.id);
  const channels = useQuery(channelsQuery.key, channelsQuery.fetch);
  // Only to mark channels the plan does not include; the page works without it.
  const plans = usePlans(business.country_code);
  const planChannels = plans.data?.quotes.find((quote) => quote.plan_key === business.plan_key)?.channels;

  const connect = useMutation(
    (kind: ConnectableChannel, body: ConnectChannelBody) =>
      api.PUT("/v1/businesses/{business_id}/channels/{channel}", {
        params: { path: { business_id: business.id, channel: channelPathName(kind) } },
        body,
      }),
    { errorToast: false, stale: [queryKeys.assistant.all(business.id)] },
  );
  const disconnect = useMutation(
    (kind: ConnectableChannel) =>
      api.DELETE("/v1/businesses/{business_id}/channels/{channel}", {
        params: { path: { business_id: business.id, channel: channelPathName(kind) } },
      }),
    // Turning the phone off gives a rented number back: its card reloads too.
    { errorToast: false, invalidate: [queryKeys.channels.all(business.id)], stale: [queryKeys.assistant.all(business.id)] },
  );

  const runConnect = async (kind: ConnectableChannel, body: ConnectChannelBody): Promise<boolean> => {
    setConnectError(null);
    const result = await connect.run(kind, body);
    if (!result.ok) {
      if (connecting === null) {
        toast.error(result.error, CONNECT_ERRORS);
      } else {
        setConnectError(result.error);
      }
      return false;
    }
    channels.setData((current) => upsertChannel(current, result.data));
    toast.success(t("channels.connectedToast", { channel: t(CHANNEL_NAMES[kind]) }));
    setConnecting(null);
    return true;
  };

  const onConnect = (kind: ConnectableChannel) => {
    if (reopenForWhatsApp(kind)) return;
    if (kind === "web_chat" && !isChannelOn(findChannel(channels.data, kind))) {
      void runConnect(kind, {});
      return;
    }
    setConnectError(null);
    setConnecting(kind);
  };

  const [showTemplates, setShowTemplates] = useState(false);
  const onFix = (kind: ConnectableChannel, fix: ChannelFix) => {
    if (fix === "reconnect") {
      onConnect(kind);
      return;
    }
    setShowTemplates(true);
    window.requestAnimationFrame(() => document.getElementById(STAFF_TEMPLATES_ID)?.scrollIntoView({ block: "start" }));
  };

  const askDisconnect = (kind: ConnectableChannel) => {
    setDisconnectError(null);
    setDisconnecting(kind);
  };

  const onDisconnect = async () => {
    if (!disconnecting) {
      return;
    }
    const kind = disconnecting;
    const result = await disconnect.run(kind);
    if (result.ok) {
      channels.setData((current) => markChannelDisabled(current, kind));
      channels.reload();
      toast.success(t("channels.disconnectedToast", { channel: t(CHANNEL_NAMES[kind]) }));
      setDisconnecting(null);
    } else {
      setDisconnectError(result.error);
    }
  };

  const list = channels.data;
  const hasAnyChannel = CONNECTABLE_CHANNELS.some((kind) => isChannelOn(findChannel(list, kind)));
  const webChat = findChannel(list, "web_chat");
  const isWebChatOn = isChannelOn(webChat);
  const isPhoneOn = isChannelOn(findChannel(list, "phone"));

  return (
    <>
      <PageHeader
        title={t("nav.channels")}
        description={t("pages.channels.description")}
        status={<LiveStatus updatedAt={channels.updatedAt} isFetching={channels.isFetching && channels.data !== undefined} />}
      />

      {!isOwner ? <OwnerOnlyNote className="mb-6" /> : null}

      {calendarReturn ? <CalendarReturnAlert calendarReturn={calendarReturn} onDismiss={() => setCalendarReturn(null)} /> : null}

      {channels.error && !list ? (
        <Card>
          <ErrorState error={channels.error} onRetry={channels.reload} />
        </Card>
      ) : !list ? (
        <LoadingRegion label={t("common.loading")}>
          <ChannelsSkeleton />
        </LoadingRegion>
      ) : (
        <div className="space-y-8">
          <section aria-labelledby="channels-customer" className="space-y-4">
            <div className="space-y-1">
              <h2 id="channels-customer" className="text-lg font-semibold text-ink">
                {t("channels.sectionCustomer")}
              </h2>
              <p className="text-sm text-ink-muted">{t("channels.sectionCustomerHint")}</p>
            </div>
            {!hasAnyChannel ? (
              <Alert tone="info" title={t("channels.emptyTitle")}>
                {t("channels.emptyDescription")}
              </Alert>
            ) : null}
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 2xl:grid-cols-3">
              {CONNECTABLE_CHANNELS.map((kind) => {
                const channel = findChannel(list, kind);
                return (
                  <ChannelCard
                    key={kind}
                    kind={kind}
                    channel={channel}
                    isInPlan={isChannelInPlan(planChannels, kind)}
                    canManage={isOwner}
                    isBusy={(connect.isPending && kind === "web_chat" && connecting === null) || (disconnect.isPending && disconnecting === kind)}
                    onConnect={onConnect}
                    onDisconnect={askDisconnect}
                    onFix={onFix}
                    onTestShown={kind === "whatsapp" ? testFocus.onShown : undefined}
                  >
                    {kind === "whatsapp" && channel && isChannelOn(channel) ? (
                      <StaffTemplatesEditor
                        // Starts again from the saved templates whenever they change.
                        key={staffTemplatesKey(channel)}
                        channel={channel}
                        canManage={isOwner}
                        isOpen={showTemplates}
                        onOpenChange={setShowTemplates}
                        onSaved={(updated) => channels.setData((current) => upsertChannel(current, updated))}
                      />
                    ) : null}
                    {kind === "phone" ? <PhoneNumberPanel canManage={isOwner} showGetNumber={!isChannelOn(channel)} onChanged={channels.reload} onReconnect={() => onConnect("phone")} /> : null}
                  </ChannelCard>
                );
              })}
            </div>
          </section>

          {isCompact ? (
            <ChannelPagesNav isWebChatOn={isWebChatOn} isPhoneOn={isPhoneOn} />
          ) : (
            <>
              {isWebChatOn && webChat ? (
                <WebChatSection
                  channel={webChat}
                  canManage={isOwner}
                  onSaved={(updated) => channels.setData((current) => upsertChannel(current, updated))}
                />
              ) : null}
              {isPhoneOn ? <CallForwardingCard /> : null}
              <ShareSection isWebChatOn={isWebChatOn} accent={webChat?.widget_color ?? null} />
            </>
          )}

          <section aria-labelledby="channels-tools" className="space-y-4">
            <h2 id="channels-tools" className="text-lg font-semibold text-ink">
              {t("channels.sectionTools")}
            </h2>
            <div className="grid gap-4 xl:grid-cols-2">
              <GoogleCalendarCard canManage={isOwner} />
              <StaffTelegramCard canManage={isOwner} />
            </div>
          </section>
        </div>
      )}

      <ConnectChannelModal
        kind={connecting}
        isReconnect={connecting !== null && isChannelOn(findChannel(list, connecting))}
        isPending={connect.isPending}
        error={connectError}
        errorOverrides={CONNECT_ERRORS}
        onClose={() => setConnecting(null)}
        onSubmit={runConnect}
        onWhatsAppConnected={testFocus.request}
      />

      <ConfirmDialog
        open={disconnecting !== null}
        onClose={() => setDisconnecting(null)}
        onConfirm={onDisconnect}
        isPending={disconnect.isPending}
        error={disconnectError}
        title={disconnecting ? t("channels.disconnectTitle", { channel: t(CHANNEL_NAMES[disconnecting]) }) : ""}
        confirmLabel={t("channels.disconnect")}
      >
        {disconnecting ? (
          <>
            <p>{t("channels.disconnectDescription", { channel: t(CHANNEL_NAMES[disconnecting]) })}</p>
            {disconnecting === "phone" ? <DisconnectPhoneNote /> : null}
          </>
        ) : null}
      </ConfirmDialog>
    </>
  );
}
