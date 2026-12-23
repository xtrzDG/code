import { screen, within } from "@testing-library/react";
import { expect, it } from "vitest";

import type { CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { formatDate, formatMoney } from "@/lib/format";
import { renderInLocale, textsIn } from "@/test/render";

import { business } from "../../_lib/settingsFixtures";
import type { BillingOverview, QuotedMoney } from "../_lib/billing";
import { NextBill } from "./NextBill";

const me: CurrentUserView = {
  is_partner: false,
  user: { id: "user_reader", is_platform_admin: false, is_verified: true, locale: "en", login_method: "email" },
};
const issued = Date.UTC(2027, 0, 2, 12) * 1000;
const renewal = Date.UTC(2027, 1, 2, 12) * 1000;
const money = (amount: number): QuotedMoney => ({
  money: { amount_minor: amount, currency_code: "USD" }, is_estimated: false, text: "",
});
const overview: BillingOverview = {
  business_id: business.id, currency_code: "USD", display_language: "en", service_mode: "full",
  is_trial_available: false, does_trial_start_at_go_live: false,
  subscription: {
    id: "subscription_current", status: "active", plan_key: "voice_and_chat", plan_name: "Studio", price: money(19900),
    billing_period: "monthly", has_auto_debit: false, period_start: issued, period_end: renewal,
  },
  invoices: [{
    id: "invoice_minutes", description: "Minutes", kind: "usage_overage", amount: money(1000), status: "failed",
    issued_at: issued, period_start: 1, period_end: issued, is_receipt_available: false,
  }],
};

it.each(["en", "es", "fr", "it", "ru"] as const)("renders issued debt and the independent forecast in %s", (locale) => {
  const { t } = textsIn(locale);
  const date = (timestamp: number) => formatDate(timestamp, { locale, timeZone: business.timezone });
  renderInLocale(
    <div dir="rtl"><BusinessProvider me={me} business={business}><NextBill overview={overview} /></BusinessProvider></div>,
    { locale },
  );
  const card = within(screen.getByRole("status"));
  const debt = card.getByText(t("billing.next.outstanding", { date: date(issued) })).parentElement!;
  const forecast = card.getByText(t("billing.next.renewal", { date: date(renewal) })).parentElement!;
  expect(debt).not.toBe(forecast);
  expect(debt.querySelector("bdi")?.textContent).toBe(formatMoney(1000, "USD", locale));
  expect(forecast.querySelector("bdi")?.textContent).toBe(formatMoney(19900, "USD", locale));
  expect(card.getByText(t("billing.next.checkoutNote"))).toBeTruthy();
});
