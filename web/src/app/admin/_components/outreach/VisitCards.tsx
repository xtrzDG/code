"use client";

import { Card, TBody, Td, Th, THead, Tr } from "@/components/ui";
import { useI18n } from "@/i18n/client";

import { joinCampaign, type OutreachReferralSummary, type OutreachVisitView } from "../../_lib/outreach";
import { ScrollingTable } from "../metrics/ScrollingTable";
import type { OutreachFormat } from "./useOutreachFormat";

/** Visits per `ref` code in the last 7 and 30 days, the newest and the main countries. */
export function ReferralsCard({ rows, format }: { rows: readonly OutreachReferralSummary[]; format: OutreachFormat }) {
  const { t } = useI18n();
  const title = t("adminOutreach.referrals.title");
  return (
    <Card title={title} description={t("adminOutreach.referrals.description")} padded={false} aria-label={title}>
      {rows.length === 0 ? (
        <p className="p-5 text-sm text-ink-muted">{t("adminOutreach.referrals.empty")}</p>
      ) : (
        <ScrollingTable caption={title}>
          <THead>
            <Tr>
              <Th>{t("adminOutreach.referrals.code")}</Th>
              <Th align="right">{t("adminOutreach.referrals.last7")}</Th>
              <Th align="right">{t("adminOutreach.referrals.last30")}</Th>
              <Th>{t("adminOutreach.referrals.lastVisit")}</Th>
              <Th>{t("adminOutreach.referrals.countries")}</Th>
            </Tr>
          </THead>
          <TBody>
            {rows.map((row) => (
              <Tr key={row.referral_code ?? ""}>
                <Th scope="row" className="font-mono text-xs font-normal break-all text-ink">
                  {row.referral_code ?? t("adminOutreach.referrals.noCode")}
                </Th>
                <Td align="right" className="tabular-nums">
                  {format.number(row.visits_7_days)}
                </Td>
                <Td align="right" className="tabular-nums">
                  {format.number(row.visits_30_days)}
                </Td>
                <Td className="whitespace-nowrap text-ink-muted">{row.last_visit_at ? format.dateTime(row.last_visit_at) : "—"}</Td>
                <Td className="text-ink-muted">{(row.countries ?? []).join(", ") || "—"}</Td>
              </Tr>
            ))}
          </TBody>
        </ScrollingTable>
      )}
    </Card>
  );
}

/** The newest visits from campaign links, one row each. */
export function VisitsCard({ rows, format }: { rows: readonly OutreachVisitView[]; format: OutreachFormat }) {
  const { t } = useI18n();
  const title = t("adminOutreach.visits.title");
  return (
    <Card title={title} description={t("adminOutreach.visits.description")} padded={false} aria-label={title}>
      {rows.length === 0 ? (
        <p className="p-5 text-sm text-ink-muted">{t("adminOutreach.visits.empty")}</p>
      ) : (
        <ScrollingTable caption={title}>
          <THead>
            <Tr>
              <Th>{t("adminOutreach.visits.time")}</Th>
              <Th>{t("adminOutreach.visits.page")}</Th>
              <Th>{t("adminOutreach.visits.code")}</Th>
              <Th>{t("adminOutreach.visits.campaign")}</Th>
              <Th>{t("adminOutreach.visits.from")}</Th>
              <Th>{t("adminOutreach.visits.country")}</Th>
              <Th>{t("adminOutreach.visits.browser")}</Th>
            </Tr>
          </THead>
          <TBody>
            {rows.map((row, index) => (
              <Tr key={`${row.created_at}:${index}`}>
                <Th scope="row" className="font-normal whitespace-nowrap text-ink">
                  {format.dateTime(row.created_at)}
                </Th>
                <Td className="font-mono text-xs break-all">{row.path}</Td>
                <Td className="font-mono text-xs break-all">{row.referral_code ?? "—"}</Td>
                <Td className="break-all text-ink-muted">{joinCampaign([row.utm_source, row.utm_medium, row.utm_campaign])}</Td>
                <Td className="break-all text-ink-muted">{row.referrer_host ?? "—"}</Td>
                <Td className="text-ink-muted">{row.country_code ?? "—"}</Td>
                <Td className="max-w-xs truncate text-xs text-ink-muted" title={row.user_agent ?? undefined}>
                  {row.user_agent ?? "—"}
                </Td>
              </Tr>
            ))}
          </TBody>
        </ScrollingTable>
      )}
    </Card>
  );
}
