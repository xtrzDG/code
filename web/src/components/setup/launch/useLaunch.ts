"use client";

/**
 * The launch as state: the data processing agreement (accepted once, here
 * or in Settings), the free trial or the plan, and "Apply changes" with
 * its progress (useStagedApply). When the assistant is live, the tunnel
 * moves on to the finale.
 */

import { useEffect } from "react";

import { sectionQueries } from "@/api/sectionQueries";
import { usePlans } from "@/api/catalog";
import { useQuery } from "@/api/useQuery";
import { useBusiness } from "@/components/business/BusinessContext";
import { useI18n } from "@/i18n/client";

import type { StepContext } from "../flow/stepContext";
import { useLaunchAgreement } from "./useLaunchAgreement";
import { useStagedApply } from "./useStagedApply";

export function useLaunch(ctx: StepContext) {
  const { locale } = useI18n();
  const { business } = useBusiness();
  const { businessId } = ctx;
  const staged = useStagedApply(businessId, ctx.setup.apply);
  const { view, phase } = staged;
  const billingQuery = sectionQueries.billingOverview(businessId, locale);
  const billing = useQuery(billingQuery.key, billingQuery.fetch);
  const plans = usePlans(business.country_code);
  const trialDays = plans.data?.quotes.find((quote) => quote.plan_key === business.plan_key)?.trial_days ?? null;

  // Live: everything the cabinet shows changed; the finale is next.
  const { refresh, goTo } = ctx;
  useEffect(() => {
    if (phase === "live") {
      refresh();
      goTo("done");
    }
  }, [phase, refresh, goTo]);

  const agreement = useLaunchAgreement(businessId);
  const launch = async () => {
    if (await agreement.confirm()) await staged.start();
  };

  return {
    view,
    phase,
    agreement,
    trial: {
      isAvailable: billing.data?.is_trial_available ?? null,
      hasPlan: Boolean(billing.data?.subscription),
      days: trialDays,
    },
    isStarting: agreement.isAccepting || staged.isStarting,
    launch,
  };
}
