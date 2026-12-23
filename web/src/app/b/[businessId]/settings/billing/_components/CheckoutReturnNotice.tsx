"use client";

import { useState } from "react";

import { useAutoReload } from "@/components/insights/useAutoReload";
import { Alert, Button } from "@/components/ui";
import { useI18n } from "@/i18n/client";

import type { InvoiceView } from "../_lib/billing";
import { checkoutState, readCheckout } from "../_lib/checkoutReturn";

const notice = {
  pending: { tone: "info", title: "checkoutReturnTitle", body: "checkoutReturn" },
  unpaid: { tone: "warning", title: "checkoutUnpaidTitle", body: "checkoutUnpaid" },
  paid: { tone: "success", title: "checkoutPaidTitle", body: "checkoutPaid" },
  review: { tone: "info", title: "checkoutReviewTitle", body: "checkoutReview" },
} as const;

function skipReload(): void {}

export function CheckoutReturnNotice({ businessId, ownerId, invoices, reload, onClose }: {
  businessId: string;
  ownerId: string;
  invoices: readonly Pick<InvoiceView, "id" | "status">[];
  reload: () => void;
  onClose: () => void;
}) {
  const { t } = useI18n();
  const [invoiceIds] = useState(() => readCheckout({ businessId, ownerId }));
  const state = checkoutState(invoiceIds, invoices);
  const waiting = state === "pending" || state === "unpaid";
  useAutoReload(waiting ? reload : skipReload, { intervalMs: waiting ? 5_000 : null });
  const { tone, title, body } = notice[state];
  return (
    <Alert
      tone={tone}
      title={t(`billing.notices.${title}`)}
      action={<Button size="sm" variant="secondary" onClick={onClose}>{t("common.close")}</Button>}
    >
      <p role="status">{t(`billing.notices.${body}`)}</p>
    </Alert>
  );
}
