"use client";

import { Fragment } from "react";

import { useBusinessFormat } from "@/components/business/BusinessContext";
import { useI18n } from "@/i18n/client";

import type { BillingOverview } from "../_lib/billing";
import { nextBills, outstandingInvoices } from "../_lib/nextBill";

type Bill = ReturnType<typeof nextBills>[number];

function BillLine({ bill }: { bill: Bill }) {
  const { t } = useI18n();
  const format = useBusinessFormat();
  const { charges, currency, date, reason, total } = bill;
  return (
    <p className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
      <strong className="font-display">{t(`billing.next.${reason}`, { date: format.date(date) })}</strong>
      <bdi className="font-display tabular-nums">{total === null ? t("billing.next.awaitingRate") : format.money(total, currency)}</bdi>
      <span className="text-ink-muted">
        {charges.map(({ kind, minor }, index) => {
          const label = t(`billing.invoices.kinds.${kind}`);
          const amount = minor === null ? t("billing.next.awaitingRate") : format.money(minor, currency);
          return (
            <Fragment key={kind}>
              {index > 0 ? " + " : null}
              <bdi>{charges.length === 1 ? label : t("billing.next.part", { label, amount })}</bdi>
            </Fragment>
          );
        })}
      </span>
    </p>
  );
}

export function NextBill({ overview }: { overview: BillingOverview }) {
  const { t } = useI18n();
  const outstanding = outstandingInvoices(overview);
  const forecast = nextBills(overview);
  return (
    <div role="status" className="divide-y divide-line rounded-xl border border-line bg-surface px-4 text-sm text-ink">
      {outstanding.length > 0 ? (
        <div className="space-y-1 py-3">
          {outstanding.map((bill) => <BillLine key={bill.currency} bill={bill} />)}
          <p className="text-xs text-ink-muted">{t("billing.next.checkoutNote")}</p>
        </div>
      ) : null}
      <div className="space-y-1 py-3">
        {forecast.map((bill) => <BillLine key={`${bill.reason}-${bill.date}-${bill.currency}`} bill={bill} />)}
        {forecast.length ? <p className="text-xs text-ink-muted">{t("billing.next.note")}</p> : <p>{t("billing.next.noEstimate")}</p>}
      </div>
    </div>
  );
}
