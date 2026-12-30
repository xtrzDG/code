import { screen, within } from "@testing-library/react";
import { expect, it } from "vitest";
import type { KnowledgeItemDetails } from "@/api/types";
import { pendingPriceOf } from "@/lib/tunnel/offer";
import { renderInLocale } from "@/test/render";
import { DraftPrice } from "./DraftPrice";

const first = { starts_on: "12-20", ends_on: "01-10", nightly_rate_minor: 15000, name: "Winter" };
const second = { starts_on: "02-29", ends_on: "03-02", nightly_rate_minor: 18000, name: "Leap weekend" };
const room: KnowledgeItemDetails = {
  id: "room", business_id: "business", kind: "room_type", title: "Double room", price_minor: 10000,
  currency_code: "USD", formatted_price: "$100.00", is_active: true, tags: [], attributes: [], languages: [],
  source: "owner", created_at: 1, updated_at: 2, seasonal_rates: [second],
  pending_price: { customer_price: "$100.00", customer_currency_code: "USD", customer_seasonal_rates: [first] },
};

function show(item: KnowledgeItemDetails) {
  return renderInLocale(<DraftPrice price={pendingPriceOf(item, "USD")} />);
}

it("shows both actual recurring date ranges and nightly prices without repeating an unchanged base price", () => {
  show(room);
  const current = screen.getByRole("list", { name: "Seasonal nightly rates customers see until you publish" });
  const draft = screen.getByRole("list", { name: "Draft seasonal nightly rates" });
  expect(within(current).getByText("Winter")).toBeTruthy();
  expect(current.textContent).toMatch(/Dec 20.*Jan 10.*\$150\.00/);
  expect(within(draft).getByText("Leap weekend")).toBeTruthy();
  expect(draft.textContent).toMatch(/Feb 29.*Mar 2.*\$180\.00/);
  expect(screen.queryByText(/\$100\.00/)).toBeNull();
});

it("distinguishes removing all seasonal rates from a pending base price change", () => {
  show({ ...room, currency_code: "EUR", formatted_price: "€100.00", seasonal_rates: [],
    pending_price: { customer_price: "$100.00", customer_currency_code: "USD", customer_seasonal_rates: [first] } });
  expect(screen.getByText("No seasonal rates")).toBeTruthy();
  const prior = screen.getByRole("list", { name: "Seasonal nightly rates customers see until you publish" });
  expect(prior.textContent).toContain("$150.00");
  expect(screen.getByText(/Draft: .*€100\.00.*Customers see .*\$100\.00/)).toBeTruthy();
});

it("shows the first draft seasonal rate and keeps an absent customer schedule explicit", () => {
  show({ ...room, currency_code: null, pending_price: { customer_price: "$100.00", customer_seasonal_rates: [] } });
  expect(screen.getByText("No seasonal rates")).toBeTruthy();
  expect(screen.getByRole("list", { name: "Draft seasonal nightly rates" }).textContent).toContain("$180.00");
});

it("uses the currency of each version even when the seasonal amounts in minor units match", () => {
  show({ ...room, currency_code: "KWD", formatted_price: null, seasonal_rates: [first],
    pending_price: { customer_price: null, customer_currency_code: "JPY", customer_seasonal_rates: [first] } });
  const draft = screen.getByRole("list", { name: "Draft seasonal nightly rates" });
  const prior = screen.getByRole("list", { name: "Seasonal nightly rates customers see until you publish" });
  expect(draft.textContent).toMatch(/15\.000/);
  expect(prior.textContent).toMatch(/15,000/);
});
