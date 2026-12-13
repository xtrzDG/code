import { describe, expect, it } from "vitest";
import type { BillingOverview, InvoiceView, QuotedMoney, SubscriptionView } from "./billing";
import { nextBills, outstandingInvoices } from "./nextBill";

function quote(minor: number, currency = "USD"): QuotedMoney {
  return { money: { currency_code: currency, amount_minor: minor }, text: "", is_estimated: false };
}

function plan(extra: Partial<SubscriptionView> = {}): SubscriptionView {
  return {
    status: "active", billing_period: "monthly", has_auto_debit: false, id: "subscription_trial",
    plan_key: "voice_and_chat", plan_name: "Studio", price: quote(4900), period_start: 1, period_end: 30,
    ...extra,
  };
}

function statement(extra: Partial<BillingOverview> = {}): BillingOverview {
  return {
    business_id: "business_studio", currency_code: "USD", display_language: "en", service_mode: "full",
    subscription: plan(), is_trial_available: false, does_trial_start_at_go_live: false,
    usage: {
      period_start: 1, period_end: 30, used_voice_minutes: 105, included_voice_minutes: 100,
      used_dialogs: 12, included_dialogs: 100, overage_voice_minutes: 5, overage_cost: quote(75),
      overage_price_per_minute: quote(15),
    }, ...extra,
  };
}

function posted(extra: Partial<InvoiceView>): InvoiceView {
  return {
    id: "invoice_test", description: "Desk", kind: "service_period", status: "issued", issued_at: 12,
    period_start: 1, period_end: 30, amount: quote(5010), is_receipt_available: false, ...extra,
  };
}

describe("the next bill", () => {
  it("uses priced overages, never re-rates usage on a downgrade", () => {
    expect(nextBills(statement())).toEqual([{ reason: "renewal", date: 30, currency: "USD", total: 4975,
      charges: [{ kind: "service_period", minor: 4900 }, { kind: "usage_overage", minor: 75 }] }]);
    const usage = statement().usage!;
    expect(nextBills(statement({ usage: { ...usage, overage_cost: quote(0) } }))[0]?.total).toBe(4900);
    expect(nextBills(statement({ usage: { ...usage, overage_cost: quote(70, "EUR") } }))[0]?.total).toBe(4900);
  });

  it("handles trials and the monthly usage window inside an annual plan", () => {
    expect(nextBills(statement({ subscription: plan({ status: "trialing", trial_ends_at: 20 }) }))[0])
      .toMatchObject({ reason: "trial", date: 20, total: 4900 });
    expect(nextBills(statement({ subscription: plan({ billing_period: "annual", period_end: 365 }) })))
      .toMatchObject([{ reason: "usage", date: 30, total: 75 }, { reason: "renewal", date: 365, total: 4900 }]);
    expect(nextBills(statement({ subscription: plan({ status: "trialing" }) }))[0]?.date).toBe(30);
  });

  it("never promises an ordinary renewal for an unstarted, paused or closed account", () => {
    for (const subscription of [null, plan({ pause_until: 40 }), plan({ status: "incomplete" }), plan({ status: "cancelled" })]) {
      expect(nextBills(statement({ subscription }))).toEqual([]);
    }
  });

  it("shows the actual rental month ahead of renewal, including when the plan is paused", () => {
    const rental = { starts_at: 10, amount: quote(1200) };
    expect(nextBills(statement({ next_number_rental: rental }))[0])
      .toMatchObject({ reason: "rental", date: 10, total: 1200, charges: [{ kind: "number_rental", minor: 1200 }] });
    expect(nextBills(statement({ subscription: plan({ status: "paused" }), next_number_rental: rental }))[0]?.total).toBe(1200);
    expect(nextBills(statement({ next_number_rental: { ...rental, starts_at: 30 } }))[0]?.total).toBe(6175);
    expect(nextBills(statement({ next_number_rental: { ...rental, starts_at: 35 } }))[0]?.total).toBe(4975);
    expect(nextBills(statement({ next_number_rental: { starts_at: 30, amount: null } }))[0]?.total).toBeNull();
    const withDebt = statement({ invoices: [posted({})], next_number_rental: rental });
    expect(outstandingInvoices(withDebt)[0]?.total).toBe(5010);
    expect(nextBills(withDebt)).toMatchObject([
      { reason: "rental", date: 10, total: 1200 },
      { reason: "renewal", date: 30, total: 4975 },
    ]);
  });

  it("keeps actual invoice totals by currency and issue date, without adding tax twice", () => {
    const bills = outstandingInvoices(statement({ invoices: [
      posted({ status: "void" }), posted({ status: "paid" }), posted({ tax: quote(110) }),
      posted({ kind: "number_rental", amount: quote(1200), status: "failed", issued_at: 10 }),
      posted({ kind: "number_rental", amount: quote(1200) }), posted({ amount: quote(3400, "EUR") }),
    ] }));
    expect(bills[0]).toEqual({ reason: "outstanding", date: 10, total: 7410, currency: "USD",
      charges: [{ kind: "service_period", minor: 5010 }, { kind: "number_rental", minor: 2400 }] });
    expect(bills[1]).toMatchObject({ total: 3400, currency: "EUR" });
  });

  it("keeps an older outstanding bill separate from the newly selected plan", () => {
    const overview = statement({
      subscription: plan({ price: quote(9900), billing_period: "annual", period_end: 365 }),
      usage: null,
      invoices: [posted({ amount: quote(1500), kind: "usage_overage", status: "failed", issued_at: 9 }),
        posted({ status: "void", amount: quote(4900) })],
    });
    expect(outstandingInvoices(overview)).toMatchObject([{ reason: "outstanding", date: 9, total: 1500 }]);
    expect(nextBills(overview)).toMatchObject([{ reason: "renewal", date: 365, total: 9900 }]);
  });

  it("shows an expired account's posted minutes without estimating its checkout", () => {
    const overview = statement({
      subscription: plan({ status: "past_due", price: quote(19900) }),
      invoices: [posted({ amount: quote(1000), kind: "usage_overage" })],
    });
    expect(outstandingInvoices(overview)).toMatchObject([{ reason: "outstanding", total: 1000 }]);
    expect(nextBills(overview)).toEqual([]);
  });

});
