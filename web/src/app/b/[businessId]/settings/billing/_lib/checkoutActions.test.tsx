import { act, renderHook } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, expect, it, vi } from "vitest";

import type { CurrentUserView } from "@/api/types";
import type { Query } from "@/api/useQuery";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { Providers } from "@/test/render";

import { business } from "../../_lib/settingsFixtures";
import type { BillingOverview, CheckoutSession, PlanQuote } from "./billing";
import { readCheckout } from "./checkoutReturn";
import { useBillingActions } from "./useBillingActions";

const { post } = vi.hoisted(() => ({ post: vi.fn() }));
vi.mock("@/api/client", () => ({ api: { POST: post } }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ refresh: vi.fn() }) }));

const owner: CurrentUserView = {
  is_partner: false,
  user: { id: "owner", is_platform_admin: false, is_verified: true, locale: "en", login_method: "email" },
};
const money = { money: { amount_minor: 4900, currency_code: "USD" }, is_estimated: false, text: "$49" };
const activePlan = {
  id: "subscription", plan_key: "chat", plan_name: "Chat", status: "active", price: money,
  billing_period: "monthly", has_auto_debit: true, period_start: 2, period_end: 3,
} as const;
const previousInvoice = {
  id: "old", kind: "service_period", status: "paid", amount: money, description: "Previous month",
  issued_at: 1, period_start: 1, period_end: 2, is_receipt_available: true,
} as const;

function wrapper({ children }: { children: ReactNode }) {
  return <Providers><BusinessProvider business={business} me={owner}>{children}</BusinessProvider></Providers>;
}

afterEach(() => {
  window.sessionStorage.clear();
  window.history.replaceState(null, "", "/");
  post.mockReset();
});

it.each(["subscribe", "checkout"] as const)("retains the invoices returned by /%s before leaving for payment", async (action) => {
  const overview: Query<BillingOverview> = {
    data: {
      business_id: business.id, currency_code: "USD", service_mode: "full", display_language: "en",
      is_trial_available: false, does_trial_start_at_go_live: false,
      subscription: action === "subscribe" ? null : activePlan, invoices: action === "subscribe" ? [] : [previousInvoice],
    },
    isFetching: false, isLoading: false, isPlaceholder: false, error: null, updatedAt: 1, reload: vi.fn(), setData: vi.fn(),
  };
  // A fragment uses a real same-document navigation without contacting a payment provider.
  const session: CheckoutSession = {
    amount: money, checkout_url: "#hosted-payment", payment_order_id: "order", invoice_ids: ["new-service", "setup"],
  };
  post.mockResolvedValue({ data: session, response: new Response() });
  const { result } = renderHook(() => useBillingActions(overview), { wrapper });
  if (action === "subscribe") {
    act(() => result.current.openChoice({ action, period: "monthly", quote: { plan_key: "chat" } as PlanQuote }));
    await act(() => result.current.onConfirmChoice());
  } else {
    await act(() => result.current.onPay());
  }
  expect(post).toHaveBeenCalledWith(`/v1/businesses/{business_id}/billing/${action}`, expect.any(Object));
  expect(readCheckout({ businessId: business.id, ownerId: owner.user.id })).toEqual(session.invoice_ids);
  expect(window.location.hash).toBe("#hosted-payment");
});
