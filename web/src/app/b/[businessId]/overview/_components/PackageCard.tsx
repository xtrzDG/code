"use client";

import { sectionQueries } from "@/api/sectionQueries";
import { useQuery } from "@/api/useQuery";
import { useBusiness, useBusinessFormat } from "@/components/business/BusinessContext";
import type { DashboardPackageUsage } from "@/components/insights/types";
import { Alert, ButtonLink, Card } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { businessPath, setupPath } from "@/lib/navigation";
import { isUsageWarned, usageLevel } from "@/lib/usage";

import { Meter } from "./DashboardWidgets";
import { isLaunched } from "./dashboardModel";

/**
 * Package minutes and dialogues of the current billing window (from the
 * dashboard, so staff see them too) with the 80% warning. Prices are for
 * owners only: their warning names the price of an extra minute from the
 * owner-only billing overview.
 */
export function PackageCard({ usage }: { usage: DashboardPackageUsage | null }) {
  const { t, locale } = useI18n();
  const { business, isOwner } = useBusiness();
  const format = useBusinessFormat();
  const businessId = business.id;
  const voiceLevel = usageLevel(usage?.voice_usage_percent);
  const dialogLevel = usageLevel(usage?.dialog_usage_percent);
  const isWarned = isUsageWarned(voiceLevel) || isUsageWarned(dialogLevel);
  const needsPrice = isOwner && usage !== null && (isUsageWarned(voiceLevel) || usage.overage_voice_minutes > 0);
  const beforeLaunch = usage === null && !isLaunched(business.status);

  const billingQuery = sectionQueries.billingOverview(businessId, locale);
  const billing = useQuery(billingQuery.key, billingQuery.fetch, { enabled: needsPrice || (isOwner && beforeLaunch) });
  const prices = billing.data?.usage ?? null;
  // Before the launch the trial starts by itself, unless the billing says otherwise (a trial already used).
  const trialAtLaunch = beforeLaunch && billing.data?.does_trial_start_at_go_live !== false;

  if (!usage) {
    return (
      <Card title={t("dashboard.usage.title")}>
        <div className="space-y-3">
          <p className="text-sm font-medium text-ink">
            {t(trialAtLaunch ? "dashboard.usage.trialAtLaunchTitle" : "dashboard.usage.noPlanTitle")}
          </p>
          <p className="text-sm text-ink-muted">
            {trialAtLaunch
              ? t("dashboard.usage.trialAtLaunchDescription")
              : t(isOwner ? "dashboard.usage.noPlanDescription" : "dashboard.usage.noPlanStaff")}
          </p>
          {isOwner ? (
            <ButtonLink
              href={trialAtLaunch ? setupPath(businessId) : businessPath(businessId, "settings/billing")}
              variant="secondary"
              size="sm"
            >
              {t(trialAtLaunch ? "dashboard.continueSetup" : "dashboard.usage.toBilling")}
            </ButtonLink>
          ) : null}
        </div>
      </Card>
    );
  }

  const voice = usage.included_voice_minutes > 0;
  const dialogs = usage.included_dialogs > 0;
  return (
    <section aria-label={t("dashboard.usage.monthly")} className="space-y-3 rounded-2xl border border-line bg-surface p-4">
      <div className="grid items-center gap-x-6 gap-y-3 lg:grid-cols-[minmax(0,1fr)_minmax(0,3fr)]">
        <div className="flex flex-wrap items-baseline justify-between gap-x-2 gap-y-1 lg:block">
          <h2 className="text-sm font-semibold text-ink">{t("dashboard.usage.monthly")}</h2>
          <p className="text-xs text-ink-muted lg:mt-1">{t("dashboard.usage.periodUntil", { date: format.date(usage.period_end) })}</p>
        </div>
        <div className={voice && dialogs ? "grid gap-x-6 gap-y-3 sm:grid-cols-2" : "min-w-0"}>
          {voice && <Meter label={t("dashboard.usage.voiceMinutes")} used={usage.used_voice_minutes} max={usage.included_voice_minutes} />}
          {dialogs && <Meter label={t("dashboard.usage.dialogs")} used={usage.used_dialogs} max={usage.included_dialogs} />}
          {!voice && !dialogs && <p className="text-sm text-ink-muted">{t("dashboard.usage.notIncluded")}</p>}
        </div>
      </div>
      {usage.overage_voice_minutes > 0 ? (
        <Alert tone="danger">
          {prices
            ? t("dashboard.usage.over", {
                minutes: format.number(usage.overage_voice_minutes),
                cost: prices.overage_cost.text,
              })
            : t("dashboard.usage.overStaff", { minutes: format.number(usage.overage_voice_minutes) })}
        </Alert>
      ) : isWarned ? (
        <Alert tone="warning">
          {needsPrice && prices
            ? t("dashboard.usage.warning", { price: prices.overage_price_per_minute.text })
            : t("dashboard.usage.warningStaff")}
        </Alert>
      ) : null}
    </section>
  );
}
