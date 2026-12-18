"use client";

import { RefreshFailed } from "@/components/insights/common";
import { LiveStatus } from "@/components/shell/LiveStatus";
import { Badge, Card, ErrorState, LoadingRegion, PageHeader, SkeletonCard, type BadgeTone } from "@/components/ui";
import { useI18n } from "@/i18n/client";

import { stripeState, type StripeState } from "../../_lib/outreach";
import { useAdminOutreach } from "../../_lib/useAdminOutreach";
import { PaymentsCard, SignupsCard } from "./PeopleCards";
import { useOutreachFormat } from "./useOutreachFormat";
import { ReferralsCard, VisitsCard } from "./VisitCards";

const STRIPE_TONES: Record<StripeState, BadgeTone> = { live: "success", test: "warning", not_configured: "neutral" };

/**
 * /admin/outreach: who opened the public site from the founder's links
 * (?ref= and utm_*, counted without cookies), who signed up and who paid
 * in the last 30 days, and whether Stripe takes real money now.
 */
export function OutreachScreen() {
  const { t } = useI18n();
  const outreach = useAdminOutreach();
  const format = useOutreachFormat();
  const view = outreach.data;

  return (
    <>
      <PageHeader
        title={t("adminOutreach.title")}
        description={t("adminOutreach.description")}
        status={<LiveStatus updatedAt={outreach.updatedAt} isFetching={outreach.isFetching && view !== undefined} />}
      />
      {outreach.error && !view ? (
        <Card>
          <ErrorState error={outreach.error} onRetry={outreach.reload} />
        </Card>
      ) : !view ? (
        <LoadingRegion label={t("common.loading")}>
          <OutreachSkeleton />
        </LoadingRegion>
      ) : (
        <div className="space-y-6">
          {outreach.error ? <RefreshFailed error={outreach.error} onRetry={outreach.reload} /> : null}
          <p>
            <Badge tone={STRIPE_TONES[stripeState(view)]}>{t(`adminOutreach.stripe.${stripeState(view)}`)}</Badge>
          </p>
          <div className="grid items-start gap-6 2xl:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
            <ReferralsCard rows={view.referrals} format={format} />
            <SignupsCard rows={view.owners} format={format} />
          </div>
          <PaymentsCard rows={view.payments} format={format} />
          <VisitsCard rows={view.latest} format={format} />
        </div>
      )}
    </>
  );
}

/** The page while its lists load. */
export function OutreachSkeleton() {
  return (
    <div aria-hidden className="space-y-6">
      <div className="grid gap-6 xl:grid-cols-2">
        <SkeletonCard lines={5} />
        <SkeletonCard lines={5} />
      </div>
      <SkeletonCard lines={6} />
    </div>
  );
}
