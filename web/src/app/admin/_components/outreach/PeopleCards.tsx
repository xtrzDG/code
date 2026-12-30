"use client";

import { Badge, Card, TBody, Td, Th, THead, Tr, type BadgeTone } from "@/components/ui";
import { useI18n } from "@/i18n/client";

import {
  joinCampaign,
  ownerContact,
  paymentMode,
  type OutreachPaymentView,
  type OutreachSignupView,
  type PaymentMode,
} from "../../_lib/outreach";
import { ScrollingTable } from "../metrics/ScrollingTable";
import type { OutreachFormat } from "./useOutreachFormat";

const MODE_TONES: Record<PaymentMode, BadgeTone> = { live: "success", test: "warning", unknown: "neutral" };

/** The owners who signed up in the last 30 days, with the link they came by. */
export function SignupsCard({ rows, format }: { rows: readonly OutreachSignupView[]; format: OutreachFormat }) {
  const { t } = useI18n();
  const title = t("adminOutreach.signups.title");
  return (
    <Card title={title} description={t("adminOutreach.signups.description")} padded={false} aria-label={title}>
      {rows.length === 0 ? (
        <p className="p-5 text-sm text-ink-muted">{t("adminOutreach.signups.empty")}</p>
      ) : (
        <ScrollingTable caption={title}>
          <THead>
            <Tr>
              <Th>{t("adminOutreach.signups.date")}</Th>
              <Th>{t("adminOutreach.signups.contact")}</Th>
              <Th>{t("adminOutreach.signups.businesses")}</Th>
              <Th>{t("adminOutreach.signups.code")}</Th>
              <Th>{t("adminOutreach.signups.campaign")}</Th>
            </Tr>
          </THead>
          <TBody>
            {rows.map((row) => (
              <Tr key={row.user_id}>
                <Th scope="row" className="font-normal whitespace-nowrap text-ink">
                  {format.date(row.signed_up_at)}
                </Th>
                <Td className="break-all">{ownerContact(row)}</Td>
                <Td className="text-ink-muted">
                  {(row.business_names ?? []).join(", ") || t("adminOutreach.signups.noBusiness")}
                </Td>
                <Td className="font-mono text-xs break-all">{row.referral_code ?? "—"}</Td>
                <Td className="break-all text-ink-muted">{joinCampaign([row.utm_source, row.utm_campaign])}</Td>
              </Tr>
            ))}
          </TBody>
        </ScrollingTable>
      )}
    </Card>
  );
}

/** Invoices paid in the last 30 days: whose, how much, live or test. */
export function PaymentsCard({ rows, format }: { rows: readonly OutreachPaymentView[]; format: OutreachFormat }) {
  const { t } = useI18n();
  const title = t("adminOutreach.payments.title");
  return (
    <Card title={title} description={t("adminOutreach.payments.description")} padded={false} aria-label={title}>
      {rows.length === 0 ? (
        <p className="p-5 text-sm text-ink-muted">{t("adminOutreach.payments.empty")}</p>
      ) : (
        <ScrollingTable caption={title}>
          <THead>
            <Tr>
              <Th>{t("adminOutreach.payments.date")}</Th>
              <Th>{t("adminOutreach.payments.business")}</Th>
              <Th align="right">{t("adminOutreach.payments.amount")}</Th>
              <Th>{t("adminOutreach.payments.status")}</Th>
              <Th>{t("adminOutreach.payments.mode")}</Th>
            </Tr>
          </THead>
          <TBody>
            {rows.map((row) => {
              const mode = paymentMode(row.is_live_mode);
              return (
                <Tr key={row.invoice_id}>
                  <Th scope="row" className="font-normal whitespace-nowrap text-ink">
                    {format.dateTime(row.paid_at)}
                  </Th>
                  <Td className="break-all">{row.business_name ?? row.business_id}</Td>
                  <Td align="right" className="tabular-nums">
                    {format.money(row.amount)}
                  </Td>
                  <Td className="text-ink-muted">{t(`adminOutreach.payments.statuses.${row.status}`)}</Td>
                  <Td>
                    <Badge tone={MODE_TONES[mode]}>{t(`adminOutreach.payments.modes.${mode}`)}</Badge>
                  </Td>
                </Tr>
              );
            })}
          </TBody>
        </ScrollingTable>
      )}
    </Card>
  );
}
