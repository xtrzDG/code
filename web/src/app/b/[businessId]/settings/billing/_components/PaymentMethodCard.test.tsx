import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import type { BusinessView, CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { renderInLocale, textsIn } from "@/test/render";

import type { PaymentMethodView } from "../_lib/paymentMethod";
import type { PaymentMethodState } from "../_lib/usePaymentMethod";
import { PaymentMethodCard } from "./PaymentMethodCard";

vi.mock("next/navigation", () => ({ usePathname: () => "/b/business_1/settings/billing", useRouter: () => ({ refresh: vi.fn() }) }));

const NOW_US = Date.now() * 1000;
const me = { user: { id: "user_owner", is_platform_admin: false } } as unknown as CurrentUserView;
const business = {
  id: "business_1",
  name: "Trattoria Roma",
  status: "active",
  viewer_role: "owner",
  timezone: "Europe/Rome",
  currency_code: "EUR",
} as unknown as BusinessView;
const card = { brand: "VISA", last_digits: "4242", expiry_month: 4, expiry_year: 2031, saved_at: NOW_US };
const retry = { last_attempt: null, last_outcome: null, next_retry_at: NOW_US + 24 * 3_600_000_000 };

const view = (overrides: Partial<PaymentMethodView>): PaymentMethodView => ({
  provider: "stripe",
  card,
  has_auto_debit: true,
  can_save_card: false,
  is_trial_card_prompt_due: false,
  retry: null,
  ...overrides,
});

function renderCard(view: PaymentMethodView, isPastDue: boolean, hasTrialPrompt = false) {
  const state = {
    method: { data: view, error: null, reload: vi.fn() },
    isOpening: false,
    openCardPage: vi.fn(),
  } as unknown as PaymentMethodState;
  return renderInLocale(
    <BusinessProvider business={business} me={me}>
      <PaymentMethodCard state={state} canManage isTrial={false} isPastDue={isPastDue} hasTrialPrompt={hasTrialPrompt} />
    </BusinessProvider>,
  );
}

const { t } = textsIn("en");

describe("PaymentMethodCard: a payment that is owed", () => {
  it("retains payment details but does not repeat the save action in the trial reminder", () => {
    renderCard(view({ card: null, can_save_card: true, is_trial_card_prompt_due: true }), false, true);
    expect(screen.getByText(t("billingCard.noCharge"))).toBeTruthy();
    expect(screen.queryByRole("button", { name: t("billingCard.save") })).toBeNull();
  });

  it("asks a past-due Stripe business to pay its bill, with no card button", () => {
    renderCard(view({}), true);

    expect(screen.queryByRole("button", { name: t("billingCard.update") })).toBeNull();
    expect(screen.getByText(t("billingCard.payToSave"))).toBeTruthy();
  });

  it("lets Flitt's retries take a new card and says the next try charges it", () => {
    renderCard(view({ provider: "flitt", can_save_card: true, retry }), true);

    expect(screen.getByRole("button", { name: t("billingCard.update") })).toBeTruthy();
    expect(screen.getByText(t("billingCard.retryUsesNewCard"))).toBeTruthy();
    expect(screen.queryByText(t("billingCard.payToSave"))).toBeNull();
  });

  it("says nothing about paying when nothing is owed and the card cannot change yet", () => {
    renderCard(view({}), false);

    expect(screen.queryByRole("button", { name: t("billingCard.update") })).toBeNull();
    expect(screen.queryByText(t("billingCard.payToSave"))).toBeNull();
  });
});
