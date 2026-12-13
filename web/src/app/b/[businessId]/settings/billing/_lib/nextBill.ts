import { isInvoiceOpen, type BillingOverview, type InvoiceView } from "./billing";

interface Charge {
  kind: InvoiceView["kind"];
  minor: number | null;
}

interface Bill {
  reason: "outstanding" | "renewal" | "trial" | "usage" | "rental";
  date: number;
  currency: string;
  total: number | null;
  charges: Charge[];
}

function summarize(reason: Bill["reason"], date: number, currency: string, charges: Charge[]): Bill {
  const total = charges.reduce<number | null>((sum, charge) => sum === null || charge.minor === null ? null : sum + charge.minor, 0);
  return { reason, date, currency, total, charges };
}

/** The invoice register covers the business and can include earlier subscriptions. */
export function outstandingInvoices(overview: BillingOverview): Bill[] {
  const open = (overview.invoices ?? []).filter(isInvoiceOpen);
  const currencies = new Set(open.map((item) => item.amount.money.currency_code));
  return Array.from(currencies, (currency) => {
    const invoices = open.filter((item) => item.amount.money.currency_code === currency);
    const byKind = new Map<Charge["kind"], number>();
    for (const { kind, amount } of invoices) {
      byKind.set(kind, (byKind.get(kind) ?? 0) + amount.money.amount_minor);
    }
    const oldestIssued = Math.min(...invoices.map((item) => item.issued_at));
    return summarize("outstanding", oldestIssued, currency,
      Array.from(byKind, ([kind, minor]) => ({ kind, minor })));
  });
}

/** The next known charges, keeping the current plan's renewal in view. */
export function nextBills(overview: BillingOverview): Bill[] {
  const forecasts = subscriptionForecasts(overview);
  const rental = overview.next_number_rental;
  if (!rental) return forecasts;

  const currency = rental.amount?.money.currency_code ?? overview.subscription?.price.money.currency_code ?? overview.currency_code;
  const charge: Charge = { kind: "number_rental", minor: rental.amount?.money.amount_minor ?? null };
  const rent = summarize("rental", rental.starts_at, currency, [charge]);
  const last = forecasts.at(-1);
  if (!last) return [rent];
  if (rent.date > last.date) return forecasts;

  const same = forecasts.find((bill) => bill.date === rent.date && bill.currency === currency);
  if (same) {
    return forecasts.map((bill) => bill === same ? summarize(bill.reason, bill.date, currency, [...bill.charges, charge]) : bill);
  }
  return [...forecasts, rent].sort((a, b) => a.date - b.date);
}

function subscriptionForecasts(overview: BillingOverview): Bill[] {
  const { subscription, usage } = overview;
  if (!subscription || subscription.pause_until || !["active", "trialing"].includes(subscription.status)) return [];

  const { amount_minor, currency_code } = subscription.price.money;
  const plan: Charge = { kind: "service_period", minor: amount_minor };
  if (subscription.status === "trialing") {
    return [summarize("trial", subscription.trial_ends_at ?? subscription.period_end, currency_code, [plan])];
  }

  const renewal = summarize("renewal", subscription.period_end, currency_code, [plan]);
  const overage = usage?.overage_cost?.money;
  if (!usage || !overage || overage.amount_minor <= 0 || overage.currency_code !== currency_code
      || usage.period_end > subscription.period_end) return [renewal];

  const minutes: Charge = { kind: "usage_overage", minor: overage.amount_minor };
  if (usage.period_end < subscription.period_end) {
    return [summarize("usage", usage.period_end, currency_code, [minutes]), renewal];
  }
  return [summarize("renewal", renewal.date, currency_code, [plan, minutes])];
}
