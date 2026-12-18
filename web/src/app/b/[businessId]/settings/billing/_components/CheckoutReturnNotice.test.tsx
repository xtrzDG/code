import { act, fireEvent, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

import { renderInLocale, textsIn } from "@/test/render";

import type { InvoiceView } from "../_lib/billing";
import { checkoutState, readCheckout, rememberCheckout } from "../_lib/checkoutReturn";
import { CheckoutReturnNotice } from "./CheckoutReturnNotice";

const scope = { businessId: "business_a", ownerId: "owner_a" };
const previous = { id: "previous-period", status: "paid" } as const;
const current = { id: "current-period", status: "issued" } as const;
const extra = { id: "usage", status: "paid" } as const;

afterEach(() => {
  window.sessionStorage.clear();
  vi.useRealTimers();
  vi.restoreAllMocks();
});

it.each(["en", "es", "fr", "it", "ru"] as const)("updates the notice only when every checkout invoice is paid (%s)", (locale) => {
  vi.useFakeTimers();
  const { t } = textsIn(locale);
  const reload = vi.fn();
  const close = vi.fn();
  rememberCheckout(scope, [current.id, extra.id]);
  const notice = (invoices: Pick<InvoiceView, "id" | "status">[]) => (
    <div dir="rtl"><CheckoutReturnNotice {...scope} invoices={invoices} reload={reload} onClose={close} /></div>
  );

  // A renewal can have an active plan and a paid previous period while the new invoice is still open.
  const view = renderInLocale(notice([previous, current, extra]), { locale });
  expect(screen.getByRole("status").textContent).toBe(t("billing.notices.checkoutReturn"));
  act(() => vi.advanceTimersByTime(5_000));
  expect(reload).toHaveBeenCalledOnce();

  view.rerender(notice([previous, { ...current, status: "failed" }, extra]));
  expect(screen.getByRole("status").textContent).toBe(t("billing.notices.checkoutUnpaid"));

  view.rerender(notice([previous, { ...current, status: "paid" }, extra]));
  expect(screen.getByRole("status").textContent).toBe(t("billing.notices.checkoutPaid"));
  act(() => vi.advanceTimersByTime(10_000));
  expect(reload).toHaveBeenCalledOnce();
  fireEvent.click(screen.getByRole("button", { name: t("common.close") }));
  expect(close).toHaveBeenCalledOnce();
});

it("an unrelated paid invoice, missing items or a void invoice cannot confirm checkout", () => {
  expect(checkoutState([], [previous])).toBe("review");
  expect(checkoutState([previous.id, current.id], [previous])).toBe("review");
  expect(checkoutState([current.id], [{ ...current, status: "void" }])).toBe("review");
});

it("remembers only the latest checkout in the same business and owner session", () => {
  rememberCheckout(scope, [previous.id]);
  rememberCheckout(scope, [current.id]);
  expect(readCheckout(scope)).toEqual([current.id]);
  expect(readCheckout({ ...scope, businessId: "another" })).toEqual([]);
  expect(readCheckout({ ...scope, ownerId: "another" })).toEqual([]);
});

it("can return without stored invoices when the browser restricts storage", () => {
  rememberCheckout(scope, [previous.id]);
  vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => { throw new Error("unavailable"); });
  rememberCheckout(scope, [current.id]);
  expect(readCheckout(scope)).toEqual([]);
  renderInLocale(<CheckoutReturnNotice {...scope} invoices={[previous]} reload={vi.fn()} onClose={vi.fn()} />);
  expect(screen.getByRole("status").textContent).toBe(textsIn("en").t("billing.notices.checkoutReview"));
});
