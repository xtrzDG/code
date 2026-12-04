"use client";

import Link from "next/link";
import type { ReactNode } from "react";

import { useBusiness, useBusinessFormat } from "@/components/business/BusinessContext";
import { Alert, ButtonLink, Card } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { helpArticlePath } from "@/lib/help/helpTopics";
import { businessPath } from "@/lib/navigation";
import { formatPhone } from "@/lib/phone";

import { TRANSFER_READINESS_TEXTS, TRANSFER_READINESS_TONES, type TransferReadiness } from "../../_lib/calls";
import { transferTexts } from "../../_lib/transferTexts";

/**
 * Transfers to staff, an opt-in for rare cases (a complaint, an urgent
 * matter, a caller who still insists on a person after the assistant
 * tried to help) while the business is open: the switch (off by default;
 * turning it on confirms that the staff were told the voice platform may
 * process the call after the transfer), the staff number calls go to and
 * where they go now. Off, a caller who needs a person leaves a callback
 * request in the Inbox. What the card says depends on the business's country
 * (`transferTexts`): the Italian labour law and the help article with the
 * notice to give staff for a business in Italy only, "another EU country"
 * in the staff number rule for a business in the EU only. "Calls go to"
 * shows only while transfers are on, so an owner never reads that calls
 * are forwarded while they are not. The switch itself is the form's.
 */
export function TransferCard({
  readiness,
  phoneNumber,
  confirmedAt,
  switchRow,
  numberField,
}: {
  readiness: TransferReadiness;
  phoneNumber: string | null;
  confirmedAt: number | null;
  switchRow: ReactNode;
  numberField?: ReactNode;
}) {
  const { t } = useI18n();
  const { business } = useBusiness();
  const format = useBusinessFormat();
  const texts = transferTexts(business.country_code);
  return (
    <Card title={t("callSettings.transfers.title")} description={t(texts.description)}>
      <div className="space-y-5">
        {switchRow}
        {confirmedAt !== null ? (
          <p className="text-sm text-ink-muted">{t("callSettings.transfers.confirmedOn", { date: format.date(confirmedAt) })}</p>
        ) : null}
        {numberField}
        <Alert tone={TRANSFER_READINESS_TONES[readiness]}>
          <p>{t(TRANSFER_READINESS_TEXTS[readiness])}</p>
          {texts.noticeTemplate ? (
            <p className="mt-1">
              <Link
                href={helpArticlePath(texts.noticeTemplate)}
                className="font-medium text-accent underline underline-offset-2 hover:no-underline"
              >
                {t("callSettings.transfers.noticeTemplate")}
              </Link>
            </p>
          ) : null}
        </Alert>
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-4">
          <div className="min-w-0 text-sm">
            {readiness === "ready" && phoneNumber ? (
              <dl className="flex flex-wrap gap-x-2">
                <dt className="text-ink-muted">{t("callSettings.transfers.goesTo")}</dt>
                <dd dir="ltr" className="font-medium text-ink">
                  {formatPhone(phoneNumber)}
                </dd>
              </dl>
            ) : null}
            <p className="mt-0.5 text-ink-muted">{t(texts.numberRule)}</p>
          </div>
          <ButtonLink href={businessPath(business.id, "settings/notifications")} variant="secondary" size="sm">
            {t("callSettings.transfers.openContacts")}
          </ButtonLink>
        </div>
      </div>
    </Card>
  );
}
