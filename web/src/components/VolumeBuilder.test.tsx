import { fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import type { Schema } from "@/api/types";
import { Pricing } from "@/app/_landing/Pricing";
import { PlansSection } from "@/app/b/[businessId]/settings/billing/_components/PlansSection";
import type * as BusinessContext from "@/components/business/BusinessContext";
import { I18nProvider } from "@/i18n/client";
import { getMessages } from "@/i18n/messages";
import { publicClientMessages } from "@/i18n/publicScope";
import type { Rules, Selection } from "@/lib/publicSite/volumeQuote";
import { renderInLocale, textsIn } from "@/test/render";

import { VolumeBuilder } from "./VolumeBuilder";

vi.mock("@/components/business/BusinessContext", async (original) => {
  const { formatMoney, formatNumber } = await import("@/lib/format");
  return {
    ...await original<typeof BusinessContext>(),
    useBusinessFormat: () => ({
      number: (value: number) => formatNumber(value, "en"),
      money: (value: number, currency: string) => formatMoney(value, currency, "en"),
    }),
  };
});

/** A quoted dollar costs 1,000 units. A minute costs 100 units, a chat costs 10. */
const rules: Rules = {
  currency_code: "USD", units_per_usd: 1000, minute_units: 100, dialog_units: 10,
  monthly_units: 3000, minimum_usd: 49, minor_per_usd: 100, overage_minor: 35,
  max_minutes: 18000, max_dialogs: 10000,
  floors: [{ minutes: 780, dialogs: 1000, amount_minor: 15900 }],
};

const current: Selection = {
  minutes: 780, dialogs: 1000, expected_price: { amount_minor: 14900, currency_code: "USD" }, expected_overage_minor: 25,
};

const money = (cents: number) => ({
  money: { amount_minor: cents, currency_code: "USD" }, text: "", is_estimated: false,
});
const base: Schema<"PlanQuote"> = {
  plan_key: "voice_and_chat", name: "Medium", description: "", included_voice_minutes: 2600,
  included_dialogs: 2500, channels: ["telegram"], is_voice_included: true, trial_days: 14,
  grace_period_days: 7, annual_discount_percent: 15, monthly_price: money(39900),
  annual_price: money(406980), setup_fee: money(6900), overage_price_per_minute: money(35),
  additional_location_price: money(36900),
};

const copy = textsIn("en").t;
const trigger = () => screen.getByText(copy("publicPricing.volume.title"));
const control = (name: string) => screen.getByRole<HTMLInputElement>("textbox", { name });
const enter = (name: string, value: string) => {
  fireEvent.change(control(name), { target: { value } });
};
const status = () => screen.getByRole("status").textContent;
const minuteLabel = copy("publicPricing.volume.minutes");
const dialogLabel = copy("publicPricing.volume.dialogs");

describe("VolumeBuilder", () => {
  it("quotes a typical day instantly on the public site, then carries its totals into manual entry", async () => {
    const user = userEvent.setup();
    render(
      <I18nProvider locale="en" messages={publicClientMessages(getMessages("en"))}>
        <Pricing translator={textsIn("en")} countries={[]} countryCode="US" formAction="/en"
          plans={{ quotes: [base], volume_rules: rules, country_code: "US", local_currency_code: "USD", display_language: "en" }} />
      </I18nProvider>,
    );
    await user.click(trigger());
    expect(control(copy("publicPricing.volume.length")).value).toBe("3");
    expect(status()).toContain("$59 per month");
    expect(status()).toContain("450 min · 300 chats · $0.35 per extra minute");

    enter(copy("publicPricing.volume.calls"), "7");
    enter(copy("publicPricing.volume.chats"), "2");
    expect(status()).toContain("$69 per month");
    expect(status()).toContain("630 min · 60 chats");
    await user.click(screen.getByRole("button", { name: copy("publicPricing.volume.direct") }));
    expect(control(minuteLabel).value).toBe("630");
    expect(control(dialogLabel).value).toBe("60");
    expect(status()).toContain("$69 per month");
    expect(screen.getByRole("link", { name: copy("publicPricing.volume.start") }).getAttribute("href")).toBe("/create");
    await user.click(screen.getByRole("button", { name: copy("publicPricing.volume.estimate") }));
    expect(control(copy("publicPricing.volume.calls")).value).toBe("7");
    expect(control(copy("publicPricing.volume.chats")).value).toBe("2");
  });

  it("starts with the cabinet's actual package and submits the exact displayed allowance and price", async () => {
    const user = userEvent.setup();
    const choose = vi.fn();
    renderInLocale(<VolumeBuilder rules={rules} current={current} action="Choose" onChoose={choose} />);
    await user.click(trigger());
    expect(control(minuteLabel).value).toBe("780");
    expect(control(dialogLabel).value).toBe("1000");
    expect(status()).toContain("$149 per month");
    expect(status()).toContain("$0.25 per extra minute");
    expect(screen.getByRole<HTMLButtonElement>("button", { name: copy("publicPricing.volume.current") }).disabled).toBe(true);
    enter(minuteLabel, "781");
    expect(status()).toContain("$159 per month");
    expect(status()).toContain("$0.35 per extra minute");
    enter(minuteLabel, "779");
    expect(status()).toContain("$99 per month");
    expect(status()).toContain("$0.35 per extra minute");
    expect(choose).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Choose" }));
    expect(choose.mock.calls).toEqual([[{
      minutes: 779, dialogs: 1000, expected_price: { amount_minor: 9900, currency_code: "USD" }, expected_overage_minor: 35,
    }]]);
  });

  it("passes the chosen monthly price and allowances through the cabinet checkout, even with yearly cards selected", async () => {
    const user = userEvent.setup();
    const choose = vi.fn();
    renderInLocale(
      <PlansSection quotes={[base]} exchangeRate={null} error={null} onRetry={vi.fn()}
        overview={{
          business_id: "business_1", currency_code: "USD", display_language: "en", service_mode: "full",
          does_trial_start_at_go_live: false, is_trial_available: false, subscription: null,
          usage: null, invoices: [], volume_rules: rules,
        }}
        period="annual" onPeriodChange={vi.fn()} canManage onChoose={choose} />,
    );
    const summary = trigger();
    await user.click(summary);
    expect(status()).toContain("$59 per month");
    const configure = within(summary.parentElement!);
    await user.click(configure.getByRole("button", { name: copy("billing.subscribe.subscribe") }));
    expect(choose).toHaveBeenCalledExactlyOnceWith(expect.objectContaining({
      action: "subscribe", period: "monthly",
      custom: { minutes: 450, dialogs: 300, expected_price: money(5900).money, expected_overage_minor: 35 },
      quote: expect.objectContaining({
        name: copy("publicPricing.volume.name"), included_voice_minutes: 450, included_dialogs: 300,
        monthly_price: { ...money(5900), text: "$59.00" }, local_monthly_price: { ...money(5900), text: "$59.00" },
      }),
    }));
  });

  it("removes the price and the purchase action for missing, negative, fractional and zero totals", async () => {
    const user = userEvent.setup();
    const choose = vi.fn();
    renderInLocale(<VolumeBuilder rules={rules} current={current} action="Choose" onChoose={choose} />);
    await user.click(trigger());
    enter(dialogLabel, "0");
    for (const minutes of ["", "-1", "2.5", "0"]) {
      enter(minuteLabel, minutes);
      expect(status()).toBe(copy("publicPricing.volume.required"));
      expect(screen.queryByRole("button", { name: "Choose" })).toBeNull();
      expect(screen.queryByRole("link", { name: copy("publicPricing.volume.contact") })).toBeNull();
    }
    enter(dialogLabel, "1");
    expect(status()).toContain("$49 per month");
    expect(choose).not.toHaveBeenCalled();
  });

  it.each([[18001, 10], [10, 10001]])("offers local contact for %i minutes and %i chats", async (minutes, dialogs) => {
    const user = userEvent.setup();
    renderInLocale(<VolumeBuilder rules={rules} current={current} action="Choose" onChoose={vi.fn()} />);
    await user.click(trigger());
    enter(minuteLabel, String(minutes));
    enter(dialogLabel, String(dialogs));
    expect(status()).toBe(copy("publicPricing.volume.large"));
    expect(screen.getByRole("link", { name: copy("publicPricing.volume.contact") }).getAttribute("href")).toBe("/en/contact");
    expect(screen.queryByRole("button", { name: "Choose" })).toBeNull();
  });

  it("opens from the keyboard in RTL and offers the localized contact link when an instant quote is unavailable", async () => {
    const user = userEvent.setup();
    const t = textsIn("fr").t;
    renderInLocale(<div dir="rtl"><VolumeBuilder rules={null} /></div>, { locale: "fr" });
    const summary = screen.getByText(t("publicPricing.volume.title"), { normalizer: (text) => text });
    await user.tab();
    expect(document.activeElement).toBe(summary);
    await user.keyboard("{Enter}");
    const contact = screen.getByRole("link", { name: t("publicPricing.volume.contact") });
    expect(contact.getAttribute("href")).toBe("/fr/contact");
    await user.tab();
    expect(document.activeElement).toBe(contact);
    expect(screen.queryByRole("textbox")).toBeNull();
    expect(screen.queryByRole("status")).toBeNull();
  });
});
