"use client";

import { VolumeBuilder } from "@/components/VolumeBuilder";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { IconCheck } from "@/components/icons";
import { TiltCard } from "@/components/motion";
import { Badge, Button, Card, ErrorState, LoadingRegion, SkeletonCard } from "@/components/ui";
import { CHANNEL_NAMES } from "@/components/workspace/channelNames";
import { useI18n } from "@/i18n/client";
import type { ApiError } from "@/api/errors";
import type { Schema } from "@/api/types";
import { cn } from "@/lib/cn";
import { TILT_DEGREES } from "@/lib/motion";
import { listFormat } from "@/lib/intl/formatters";
import { rateDayLabel, rateSourceKey } from "@/lib/publicSite/prices";

import {
  hasEstimatedPrices,
  maxAnnualDiscount,
  needsSubscription,
  monthlyEquivalentMinor,
  planActions,
  planOveragePrice,
  planPrice,
  planSetupFee,
  quotedMoneyText,
  type BillingOverview,
  type BillingPeriod,
  type PlanAction,
  type PlanQuote,
} from "../_lib/billing";
import { setupOptionFee } from "../_lib/setupOptions";

export interface PlanChoice {
  quote: PlanQuote;
  period: BillingPeriod;
  action: PlanAction;
  custom?: Schema<"VolumeChoice">;
}

const ACTION_LABELS: Record<PlanAction, "billing.plans.switchTo" | "billing.plans.startTrial" | "billing.subscribe.subscribe"> = {
  switch: "billing.plans.switchTo",
  trial: "billing.plans.startTrial",
  subscribe: "billing.subscribe.subscribe",
};

/** How this business pays: a further location of a brand, a setup fee another location carried. */
export interface LocationPricing {
  isAdditionalLocation: boolean;
  isSetupFeeCovered: boolean;
}

/** The plans priced as this business is billed, monthly or yearly, with the owner's action per plan. */
export function PlansSection({
  quotes,
  pricing,
  exchangeRate,
  error,
  onRetry,
  overview,
  period,
  onPeriodChange,
  canManage,
  onChoose,
}: {
  quotes: readonly PlanQuote[] | undefined;
  pricing?: LocationPricing;
  exchangeRate: { sources?: Schema<"ExchangeRateQuote">["sources"]; rate_date: string } | null | undefined;
  error: ApiError | null;
  onRetry: () => void;
  overview: BillingOverview;
  period: BillingPeriod;
  onPeriodChange: (period: BillingPeriod) => void;
  canManage: boolean;
  onChoose: (choice: PlanChoice) => void;
}) {
  const { t, tp, locale } = useI18n();
  const format = useBusinessFormat();
  const base = quotes?.find((quote) => quote.plan_key === "voice_and_chat");
  const customAction = base && (overview.subscription && !needsSubscription(overview)
    ? "switch" : planActions(base, "monthly", overview).actions[0]);
  const discount = quotes ? maxAnnualDiscount(quotes) : 0;

  return (
    <section id="billing-plans" aria-labelledby="billing-plans-title" className="scroll-mt-6 space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="space-y-1">
          <h2 id="billing-plans-title" className="text-lg font-semibold text-ink">
            {t("billing.plans.title")}
          </h2>
          {discount > 0 ? <p className="text-sm text-ink-muted">{t("billing.plans.description", { percent: discount })}</p> : null}
        </div>
        <fieldset className="flex rounded-xl border border-line bg-surface-muted p-1">
          <legend className="sr-only">{t("billing.plans.periodLabel")}</legend>
          {(["monthly", "annual"] as const).map((value) => (
            <label
              key={value}
              className={cn(
                "relative flex cursor-pointer items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium transition-colors",
                "has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-focus",
                period === value ? "bg-surface text-ink ring-1 ring-line-strong/40" : "text-ink-muted hover:text-ink",
              )}
            >
              <input
                type="radio"
                name="billing-period"
                value={value}
                checked={period === value}
                onChange={() => onPeriodChange(value)}
                className="sr-only"
              />
              {t(value === "annual" ? "billing.periodNames.annual" : "billing.periodNames.monthly")}
              {value === "annual" && discount > 0 ? (
                <Badge tone="success">{t("billing.plans.save", { percent: discount })}</Badge>
              ) : null}
            </label>
          ))}
        </fieldset>
      </div>

      {(overview.subscription?.status === "past_due" || overview.subscription?.status === "cancelled") && canManage ? (
        <p className="text-sm text-ink-muted">{t("billing.subscribe.resumeHint")}</p>
      ) : null}
      {pricing?.isAdditionalLocation ? (
        <p className="text-sm text-ink-muted">{t("billing.plans.furtherLocationNote")}</p>
      ) : null}
      {overview.subscription?.status === "paused" && canManage ? (
        <p className="text-sm text-ink-muted">{t("billingLifecycle.pause.plansHint")}</p>
      ) : null}

      {error && !quotes ? (
        <Card>
          <ErrorState error={error} onRetry={onRetry} />
        </Card>
      ) : !quotes ? (
        <Card>
          <LoadingRegion label={t("common.loading")} className="py-1"><div className="grid gap-4 md:grid-cols-3">
            <SkeletonCard lines={4} header={false} />
            <SkeletonCard lines={4} header={false} />
            <SkeletonCard lines={4} header={false} />
          </div></LoadingRegion>
        </Card>
      ) : quotes.length === 0 ? (
        <Card>
          <p className="text-sm text-ink-muted">{t("billing.plans.empty")}</p>
        </Card>
      ) : (
        <>
          <ul className="grid gap-4 lg:grid-cols-3">
            {quotes.map((quote) => {
              const { isCurrent, actions } = planActions(quote, period, overview);
              const price = planPrice(quote, period);
              const features = [
                quote.is_voice_included && quote.included_voice_minutes > 0
                  ? t("billing.plans.voiceMinutes", { count: format.number(quote.included_voice_minutes) })
                  : t("billing.plans.noVoice"),
                t("billing.plans.dialogs", { count: format.number(quote.included_dialogs) }),
                period === "annual"
                  ? t("billing.plans.setupFeeAnnual")
                  : pricing?.isSetupFeeCovered
                    ? t("billing.plans.setupFeeCovered")
                    : t("billing.plans.setupFee", {
                        price: quotedMoneyText(setupOptionFee(quote, "done_for_you", period) ?? planSetupFee(quote), format.money),
                      }),
                quote.is_voice_included
                  ? t("billing.plans.overage", { price: quotedMoneyText(planOveragePrice(quote), format.money) })
                  : null,
                overview.is_trial_available && quote.trial_days > 0 ? tp("billing.plans.trial", quote.trial_days) : null,
              ].filter((feature): feature is string => feature !== null);

              return (
                <li key={quote.plan_key} className="flex" aria-current={isCurrent ? "true" : undefined}>
                  <TiltCard
                    maxDegrees={TILT_DEGREES.subtle}
                    className={cn(
                      "flex w-full flex-col rounded-2xl border bg-surface p-5 shadow-sm",
                      isCurrent ? "border-accent-solid ring-1 ring-accent-solid" : "border-line",
                    )}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="text-base font-semibold text-ink">{quote.name}</h3>
                      {isCurrent ? <Badge tone="accent">{t("billing.plans.current")}</Badge> : null}
                    </div>
                    <p className="mt-1 min-h-10 text-sm text-ink-muted">{quote.description}</p>
                    <div className="mt-4">
                      <p className="flex flex-wrap items-baseline gap-x-1.5">
                        <span className="text-2xl font-semibold tracking-tight text-ink">{quotedMoneyText(price, format.money)}</span>
                        <span className="text-sm text-ink-muted">
                          {t(period === "annual" ? "billing.unit.annual" : "billing.unit.monthly")}
                        </span>
                      </p>
                      {period === "annual" ? (
                        <p className="mt-0.5 text-sm text-ink-muted">
                          {t("billing.plans.perMonthEquivalent", {
                            price: format.money(monthlyEquivalentMinor(price), price.money.currency_code),
                          })}
                        </p>
                      ) : null}
                    </div>
                    <ul className="mt-4 space-y-2 text-sm text-ink">
                      {features.map((feature) => (
                        <li key={feature} className="flex gap-2">
                          <IconCheck className="mt-0.5 size-4 shrink-0 text-success" aria-hidden />
                          <span>{feature}</span>
                        </li>
                      ))}
                    </ul>
                    <p className="mt-3 text-xs text-ink-subtle">
                      <span className="font-medium">{t("billing.plans.channelsLabel")}: </span>
                      {listFormat(locale, { type: "conjunction" }).format(
                        quote.channels.map((channel) => t(CHANNEL_NAMES[channel])),
                      )}
                    </p>
                    <div className="mt-auto space-y-2 pt-5">
                      {actions.length === 0 ? (
                        isCurrent ? (
                          <Button variant="secondary" fullWidth disabled>
                            {t("billing.plans.current")}
                          </Button>
                        ) : null
                      ) : canManage ? (
                        actions.map((action, index) => (
                          <Button
                            key={action}
                            variant={index === 0 ? "primary" : "ghost"}
                            fullWidth
                            onClick={() => onChoose({ quote, period, action })}
                          >
                            {action === "subscribe" && isCurrent
                              ? t("billing.subscribe.subscribeCurrent")
                              : t(ACTION_LABELS[action])}
                          </Button>
                        ))
                      ) : null}
                    </div>
                  </TiltCard>
                </li>
              );
            })}
          </ul>
          {canManage && base && customAction && overview.subscription?.status !== "paused" && overview.volume_rules !== undefined ? (
            <VolumeBuilder
              rules={overview.volume_rules}
              current={needsSubscription(overview) ? null : overview.subscription?.custom_volume}
              action={t(ACTION_LABELS[customAction])}
              onChoose={(custom) => {
                const money = custom.expected_price;
                const monthly = { money, text: format.money(money.amount_minor, money.currency_code), is_estimated: false };
                onChoose({
                  action: customAction, custom, period: "monthly",
                  quote: {
                    ...base, name: t("publicPricing.volume.name"), included_voice_minutes: custom.minutes,
                    included_dialogs: custom.dialogs, local_monthly_price: monthly, monthly_price: monthly,
                  },
                });
              }}
            />
          ) : null}
          {exchangeRate && hasEstimatedPrices(quotes, period) ? (
            <p className="text-xs text-ink-subtle">
              {t("billing.plans.estimatedNote", {
                source: t(`publicPricing.rateSources.${rateSourceKey(exchangeRate)}`),
                date: rateDayLabel(exchangeRate.rate_date, locale),
              })}
            </p>
          ) : null}
        </>
      )}
    </section>
  );
}
