"use client";

import { useEffect, useRef, useState } from "react";

import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import type { Schema } from "@/api/types";
import { useMutation } from "@/api/useMutation";
import { AgreementField, LaunchAttention } from "@/components/setup/launch/LaunchParts";
import { useLaunchAgreement } from "@/components/setup/launch/useLaunchAgreement";
import { useStagedApply, type ApplyChangesView } from "@/components/setup/launch/useStagedApply";
import { Button, ButtonLink, ErrorState } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { businessPath, setupPath } from "@/lib/navigation";

type Action = Schema<"PhoneAnswerAction">;

/** Publishing is needed only if the live version does not yet include calls.
 * Once it finishes, attach the existing number without a second owner action. */
export function PhoneAnswerAction({ businessId, action, onReconnect }: { businessId: string; action: Action; onReconnect?: () => void }) {
  const { t, locale } = useI18n();
  const publish = useStagedApply<ApplyChangesView | null>(businessId, null, { enabled: action === "publish" });
  const agreement = useLaunchAgreement(businessId, action === "publish");
  const attach = useMutation(() => api.POST("/v1/businesses/{business_id}/phone-line/answer", {
    params: { path: { business_id: businessId }, query: { language: locale } },
  }), {
    invalidate: [queryKeys.channels.all(businessId)],
    errorMessages: { external_service_error: "phoneNumbers.panel.enableFailed", conflict: "phoneNumbers.panel.changed" },
  });
  const [waitingForPublish, waitForPublish] = useState(false);
  const requested = useRef(false);
  const { run: enable } = attach;
  useEffect(() => {
    if (!waitingForPublish || !requested.current || publish.phase !== "live") return;
    requested.current = false;
    void enable().finally(() => waitForPublish(false));
  }, [waitingForPublish, publish.phase, enable]);

  if (action === "billing") return <ButtonLink href={businessPath(businessId, "settings/billing")} size="sm" className="h-auto min-h-11 py-2 [overflow-wrap:anywhere]">{t("phoneNumbers.panel.billingAction")}</ButtonLink>;
  if (action === "reconnect") return onReconnect
    ? <Button size="sm" className="h-auto min-h-11 py-2 [overflow-wrap:anywhere]" onClick={onReconnect}>{t("channels.reconnect")}</Button>
    : <ButtonLink href={businessPath(businessId, "assistant/channels")}>{t("channels.reconnect")}</ButtonLink>;
  const needsPublication = action === "publish";
  if (needsPublication && agreement.error) {
    return <ErrorState error={agreement.error} onRetry={agreement.retry} />;
  }
  const start = async () => {
    if (action === "enable") {
      await enable();
    } else if (await agreement.confirm() && await publish.start()) {
      requested.current = true;
      waitForPublish(true);
    }
  };
  return (
    <div className="space-y-3">
      {needsPublication && !agreement.isLoading && !agreement.isAccepted ? (
        <AgreementField version={agreement.version} hasText={agreement.hasText} isAgreed={agreement.isAgreed} onAgree={agreement.setAgreed} showError={agreement.showError} />
      ) : null}
      {needsPublication && publish.phase === "attention" && publish.view ? (
        <LaunchAttention businessId={businessId} view={publish.view} onFix={(step) => window.location.assign(setupPath(businessId, step))} />
      ) : null}
      <Button
        size="sm"
        className="h-auto min-h-11 py-2 [overflow-wrap:anywhere]"
        disabled={needsPublication && agreement.isLoading}
        isLoading={attach.isPending || agreement.isAccepting || publish.isStarting || (needsPublication && publish.phase === "running")}
        loadingText={t("phoneNumbers.panel.activating")}
        onClick={() => void start()}
      >
        {action === "publish" ? t("phoneNumbers.panel.publishToAnswer") : t("phoneNumbers.panel.enableAnswering")}
      </Button>
    </div>
  );
}
