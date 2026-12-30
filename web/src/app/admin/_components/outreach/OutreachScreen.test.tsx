import { screen } from "@testing-library/react";
import { beforeEach, expect, it, vi } from "vitest";

import { queryCache } from "@/api/queryCache";
import type { Schema } from "@/api/types";
import { answerGet, ok } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";

import { OutreachScreen } from "./OutreachScreen";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn() } }));
const { t } = textsIn("en");
const DEC_16 = 1_797_400_000_000_000;

const VIEW: Schema<"AdminOutreachView"> = {
  generated_at: DEC_16,
  stripe_mode: "test",
  referrals: [
    { referral_code: "hotel-tbilisi-7", visits_7_days: 2, visits_30_days: 5, last_visit_at: DEC_16, countries: ["GE", "DE"] },
    { referral_code: null, visits_7_days: 0, visits_30_days: 1, last_visit_at: DEC_16, countries: [] },
  ],
  latest: [
    {
      created_at: DEC_16,
      path: "/en/for/hotel",
      referral_code: "hotel-tbilisi-7",
      utm_source: "cold-email",
      utm_medium: null,
      utm_campaign: "december",
      referrer_host: "mail.google.com",
      country_code: "GE",
      user_agent: "Mozilla/5.0 (iPhone)",
    },
  ],
  owners: [
    {
      user_id: "user_1",
      signed_up_at: DEC_16,
      email: "owner@hotel.example",
      phone_number: null,
      business_names: [],
      referral_code: "hotel-tbilisi-7",
      utm_source: "cold-email",
      utm_campaign: null,
    },
  ],
  payments: [
    {
      invoice_id: "invoice_1",
      business_id: "business_1",
      business_name: "Hotel Rustaveli",
      paid_at: DEC_16,
      amount: { amount_minor: 4900, currency_code: "EUR" },
      status: "paid",
      is_live_mode: true,
    },
  ],
};

beforeEach(() => {
  queryCache.clear();
  vi.resetAllMocks();
});

it("shows the visits by code, the new owners, the payments and Stripe's mode", async () => {
  answerGet(() => ok(VIEW));

  renderInLocale(<OutreachScreen />);

  expect(await screen.findByText(t("adminOutreach.stripe.test"))).toBeTruthy();
  expect(screen.getAllByText("hotel-tbilisi-7").length).toBe(3);
  expect(screen.getByText(t("adminOutreach.referrals.noCode"))).toBeTruthy();
  expect(screen.getByText("GE, DE")).toBeTruthy();
  expect(screen.getByText("owner@hotel.example")).toBeTruthy();
  expect(screen.getByText(t("adminOutreach.signups.noBusiness"))).toBeTruthy();
  expect(screen.getByText("Hotel Rustaveli")).toBeTruthy();
  expect(screen.getByText(t("adminOutreach.payments.modes.live"))).toBeTruthy();
  expect(screen.getByText("cold-email / — / december")).toBeTruthy();
  expect(screen.getByText("mail.google.com")).toBeTruthy();
});

it("says so when nothing came in yet", async () => {
  answerGet(() => ok({ ...VIEW, stripe_mode: "not_configured", referrals: [], latest: [], owners: [], payments: [] }));

  renderInLocale(<OutreachScreen />);

  expect(await screen.findByText(t("adminOutreach.stripe.not_configured"))).toBeTruthy();
  expect(screen.getByText(t("adminOutreach.referrals.empty"))).toBeTruthy();
  expect(screen.getByText(t("adminOutreach.visits.empty"))).toBeTruthy();
  expect(screen.getByText(t("adminOutreach.signups.empty"))).toBeTruthy();
  expect(screen.getByText(t("adminOutreach.payments.empty"))).toBeTruthy();
});
