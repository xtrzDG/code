import { fireEvent, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import type { CountryListItem } from "@/api/types";
import { renderInLocale, textsIn } from "@/test/render";

import { CountrySelect } from "./CountrySelect";

const country: CountryListItem = {
  country_code: "NZ", display_name: "New Zealand", english_name: "New Zealand",
  calling_code: 64, currency_code: "NZD", default_timezone: "Pacific/Auckland",
  default_owner_language: "en", has_price_book: false, onboarding_status: "supported",
};

it.each([null, ""])("shows the empty choice until a country is chosen (%s)", (value) => {
  const change = vi.fn();
  renderInLocale(<CountrySelect countries={[country]} value={value} onValueChange={change} />);
  const select = screen.getByRole<HTMLSelectElement>("combobox");
  expect(select.value).toBe("");
  expect(select.selectedOptions[0]?.textContent).toBe(textsIn("en").t("common.select"));
  fireEvent.change(select, { target: { value: "NZ" } });
  expect(change).toHaveBeenCalledWith("NZ");
});
