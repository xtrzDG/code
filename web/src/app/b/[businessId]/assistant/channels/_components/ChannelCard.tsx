"use client";

import type { ReactNode } from "react";

import { useBusiness, useBusinessFormat } from "@/components/business/BusinessContext";
import { TiltCard } from "@/components/motion";
import { Alert, Badge, Button, ButtonLink } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";
import { TILT_DEGREES } from "@/lib/motion";
import { businessPath } from "@/lib/navigation";

import type { ChannelFix } from "../_lib/channelHealth";
import {
  accountLabel,
  CHANNEL_STATE_TONES,
  channelState,
  isChannelOn,
  type ChannelView,
  type ConnectableChannel,
} from "../_lib/channels";
import { usePhoneLine } from "../_lib/usePhoneLine";
import { isMetaChannel } from "../_lib/metaSignIn";
import { useResumeFacebook } from "../_lib/useResumeFacebook";
import { ChannelHealthPanel } from "./ChannelHealthPanel";
import { CHANNEL_ACCOUNT_LABELS, CHANNEL_BLURBS, CHANNEL_ICONS, CHANNEL_NAMES, CHANNEL_STATE_LABELS } from "./channelMeta";
import { WhatsAppTestMessage } from "./WhatsAppTestMessage";
import { CommentRepliesEditor } from "./CommentRepliesEditor";

/**
 * One customer channel: status, account, how it is doing (last messages
 * each way, a problem in plain words with its fix), settings of its own
 * (`children`, e.g. WhatsApp's templates for late replies; Instagram's
 * replies to comments) and connect / disconnect for the owner. A Meta
 * channel's dialog reopens by itself after the page was loaded again for
 * Facebook's sign-in (_lib/useResumeFacebook.ts).
 */
export function ChannelCard({
  kind,
  channel,
  isInPlan,
  canManage,
  isBusy,
  onConnect,
  onDisconnect,
  onFix,
  onTestShown,
  children,
}: {
  kind: ConnectableChannel;
  channel: ChannelView | undefined;
  isInPlan: boolean;
  canManage: boolean;
  /** A connect or disconnect of this channel is running. */
  isBusy: boolean;
  onConnect: (kind: ConnectableChannel) => void;
  onDisconnect: (kind: ConnectableChannel) => void;
  /** The fix a problem's button asks for (connect again, or the WhatsApp templates). */
  onFix: (kind: ConnectableChannel, fix: ChannelFix) => void;
  onTestShown?: () => void;
  children?: ReactNode;
}) {
  const { t } = useI18n();
  const { business } = useBusiness();
  const format = useBusinessFormat();
  const state = channelState(channel);
  const isOn = isChannelOn(channel);
  const Icon = CHANNEL_ICONS[kind];
  const name = t(CHANNEL_NAMES[kind]);
  const account = accountLabel(kind, channel?.account_id);
  const accountLabelKey = CHANNEL_ACCOUNT_LABELS[kind];
  const headingId = `channel-${kind}-title`;
  useResumeFacebook(isMetaChannel(kind) ? kind : null, canManage, onConnect);

  const connectLabel = isOn ? t("channels.reconnect") : kind === "web_chat" ? t("channels.turnOn") : t("channels.connect");

  return (
    // Depth under the mouse (TiltCard), level again while a field in it is being edited.
    <TiltCard maxDegrees={TILT_DEGREES.subtle} className="h-full min-w-0 rounded-2xl">
      <section
        aria-labelledby={headingId}
        className={cn(
          "flex h-full flex-col rounded-2xl border bg-surface p-5 shadow-sm",
          state === "error" ? "border-danger/40" : "border-line",
        )}
      >
        <div className="flex items-start gap-3">
          <span
            className={cn(
              "flex size-10 shrink-0 items-center justify-center rounded-xl",
              isOn ? "bg-accent-soft text-accent" : "bg-surface-muted text-ink-muted",
            )}
            aria-hidden
          >
            <Icon className="size-5" />
          </span>
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
              <h3 id={headingId} className="text-base font-semibold text-ink">
                {name}
              </h3>
              {kind === "phone" && state === "connected" ? <ConnectedPhoneBadge businessId={business.id} account={channel?.account_id} /> :
                <Badge tone={CHANNEL_STATE_TONES[state]}>{t(CHANNEL_STATE_LABELS[state])}</Badge>}
              {!isInPlan ? <Badge tone="warning">{t("channels.notInPlan")}</Badge> : null}
            </div>
            <p className="mt-1 text-sm text-ink-muted">{t(CHANNEL_BLURBS[kind])}</p>
          </div>
        </div>

        {isOn && account && accountLabelKey ? (
          <dl className="mt-4 flex flex-wrap gap-x-2 text-sm">
            <dt className="text-ink-subtle">{t(accountLabelKey)}:</dt>
            <dd className="font-medium break-all text-ink" dir="ltr">
              {account}
            </dd>
          </dl>
        ) : null}
        {channel && !isOn ? (
          <p className="mt-4 text-xs text-ink-subtle">{t("channels.updatedAt", { date: format.dateTime(channel.updated_at) })}</p>
        ) : null}

        <ChannelHealthPanel kind={kind} channel={channel} name={name} canManage={canManage} onFix={(fix) => onFix(kind, fix)} />
        {state === "pending" ? (
          <Alert tone="info" className="mt-4">
            {t("channels.pendingDescription")}
          </Alert>
        ) : null}
        {!isInPlan ? (
          <Alert tone="warning" className="mt-4">
            <p>{t("channels.notInPlanHint")}</p>
            <ButtonLink href={businessPath(business.id, "settings/billing")} variant="secondary" size="sm" className="mt-3">
              {t("channels.openBilling")}
            </ButtonLink>
          </Alert>
        ) : null}

        {kind === "whatsapp" && isOn && canManage ? <WhatsAppTestMessage businessId={business.id} onShown={onTestShown} /> : null}
        {children}
        {kind === "instagram" && channel && isOn ? (
          // Starts again from the saved settings whenever they change.
          <CommentRepliesEditor key={JSON.stringify(channel.comment_replies ?? null)} channel={channel} canManage={canManage} />
        ) : null}

        {canManage ? (
          <div className="mt-auto flex flex-wrap gap-2 pt-5">
            <Button
              variant={isOn ? "secondary" : "primary"}
              size="sm"
              onClick={() => onConnect(kind)}
              isLoading={isBusy && !isOn}
              disabled={isBusy}
              aria-label={`${connectLabel} — ${name}`}
            >
              {connectLabel}
            </Button>
            {isOn ? (
              <Button
                variant="danger-ghost"
                size="sm"
                onClick={() => onDisconnect(kind)}
                disabled={isBusy}
                aria-label={`${t("channels.disconnect")} — ${name}`}
              >
                {t("channels.disconnect")}
              </Button>
            ) : null}
          </div>
        ) : null}
      </section>
    </TiltCard>
  );
}

/** A rented line already explains whether it actually answers. Keep the badge for a business’s own line. */
function ConnectedPhoneBadge({ businessId, account }: { businessId: string; account?: string | null }) {
  const { t } = useI18n();
  const line = usePhoneLine(businessId);
  if (account && line.data?.rented_number?.phone_number === account) return null;
  return <Badge tone="success">{t(CHANNEL_STATE_LABELS.connected)}</Badge>;
}
