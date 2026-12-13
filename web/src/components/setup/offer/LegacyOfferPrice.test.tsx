import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import { renderInLocale } from "@/test/render";
import { blankOfferRow } from "@/lib/tunnel/offer";
import { LegacyOfferPrice } from "./LegacyOfferPrice";

const season = { starts_on: "12-01", ends_on: "01-15", nightly_rate_minor: 15000, name: "Winter" };
const row = { ...blankOfferRow("room_type", "room"), sourcePrice: { price_minor: 12500, currency_code: "JPY", seasonal_rates: [season] } };

it("keeps old yen intact on cancel and requires the owner to supply each replacement USD rate", async () => {
  const onChange = vi.fn();
  const user = userEvent.setup();
  renderInLocale(<LegacyOfferPrice row={row} currency="USD" onChange={onChange} />);
  const action = screen.getByRole("button", { name: "Set a price in USD" });
  await user.click(action);
  let dialog = within(screen.getByRole("dialog"));
  expect(dialog.getByLabelText("Base price").getAttribute("value")).toBe("");
  await user.type(dialog.getByLabelText("Base price"), "145.50");
  expect(dialog.getByRole("button", { name: "Save" }).hasAttribute("disabled")).toBe(true);
  await user.click(dialog.getByRole("button", { name: "Cancel" }));
  expect(onChange).not.toHaveBeenCalled();
  await user.click(action);
  dialog = within(screen.getByRole("dialog"));
  expect(dialog.getByLabelText("Base price").getAttribute("value")).toBe("");
  await user.type(dialog.getByLabelText("Base price"), "144.50");
  await user.type(dialog.getByRole("textbox", { name: /Winter/ }), "170.123");
  expect(dialog.getByRole("button", { name: "Save" }).hasAttribute("disabled")).toBe(true);
  await user.clear(dialog.getByRole("textbox", { name: /Winter/ }));
  await user.type(dialog.getByRole("textbox", { name: /Winter/ }), "170.25");
  await user.click(dialog.getByRole("button", { name: "Save" }));
  expect(onChange).toHaveBeenCalledOnce();
  expect(onChange).toHaveBeenCalledWith({ price: "144.50", replacementRates: [{ ...season, nightly_rate_minor: 17025 }] });
});
