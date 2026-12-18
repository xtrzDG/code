/**
 * The founder's Outreach page (GET /v1/admin/outreach) as data: who opened
 * the public site from a campaign link, who signed up, who paid. Pure
 * helpers; the screen lives in _components/outreach/.
 */

import type { Schema } from "@/api/types";

export type AdminOutreachView = Schema<"AdminOutreachView">;
export type OutreachReferralSummary = Schema<"OutreachReferralSummary">;
export type OutreachVisitView = Schema<"OutreachVisitView">;
export type OutreachSignupView = Schema<"OutreachSignupView">;
export type OutreachPaymentView = Schema<"OutreachPaymentView">;

/** How a payment was taken: real money, the provider's test mode, or not recorded. */
export type PaymentMode = "live" | "test" | "unknown";

/** Whether Stripe takes real payments now (from the configured key's prefix on the server). */
export type StripeState = AdminOutreachView["stripe_mode"];

const NONE = "—";

export function paymentMode(isLiveMode: boolean | null | undefined): PaymentMode {
  return isLiveMode === true ? "live" : isLiveMode === false ? "test" : "unknown";
}

export function stripeState(view: Pick<AdminOutreachView, "stripe_mode">): StripeState {
  return view.stripe_mode;
}

/** Campaign values side by side ("cold-email / email / december"); "—" stands for a missing one, and for all. */
export function joinCampaign(values: readonly (string | null | undefined)[]): string {
  return values.some(Boolean) ? values.map((value) => value || NONE).join(" / ") : NONE;
}

/** How to reach a new owner: the sign-in e-mail, else the phone. */
export function ownerContact(owner: Pick<OutreachSignupView, "email" | "phone_number">): string {
  return owner.email ?? owner.phone_number ?? NONE;
}
