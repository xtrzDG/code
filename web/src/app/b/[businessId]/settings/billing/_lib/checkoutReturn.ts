import type { InvoiceView } from "./billing";

type CheckoutScope = { businessId: string; ownerId: string };

function storageKey({ businessId, ownerId }: CheckoutScope): string {
  return `aw:checkout-invoices:${businessId}:${ownerId}`;
}

/** Match the latest checkout opened in this tab to invoices on the owner's billing page. */
export function rememberCheckout(scope: CheckoutScope, invoiceIds: readonly string[]): void {
  try {
    const key = storageKey(scope);
    window.sessionStorage.removeItem(key);
    window.sessionStorage.setItem(key, JSON.stringify(invoiceIds));
  } catch {
    // Storage can be disabled. The payment page should still open.
  }
}

export function readCheckout(scope: CheckoutScope): string[] {
  try {
    const stored = window.sessionStorage.getItem(storageKey(scope));
    const ids: unknown = stored ? JSON.parse(stored) : null;
    if (Array.isArray(ids) && ids.every((id) => typeof id === "string" && id.length > 0)) return ids;
  } catch {
    // A different tab or unavailable storage needs the neutral return notice.
  }
  return [];
}

export function checkoutState(invoiceIds: readonly string[], invoices: readonly Pick<InvoiceView, "id" | "status">[]) {
  const statuses = invoiceIds.map((id) => invoices.find((invoice) => invoice.id === id)?.status);
  if (!statuses.length || statuses.some((status) => !status || status === "void")) return "review";
  if (statuses.some((status) => status === "failed")) return "unpaid";
  if (statuses.some((status) => status === "issued")) return "pending";
  return statuses.every((status) => status === "paid") ? "paid" : "review";
}
