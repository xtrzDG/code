import { describe, expect, it } from "vitest";

import { acceptLanguageTags, pickLandingCountry, sharedTrialDays, type PlanQuote } from "./landing";

const money = (amount: number, currency: string) => ({
  money: { amount_minor: amount, currency_code: currency },
  text: "",
  is_estimated: false,
});

function quote(overrides: Partial<PlanQuote> = {}): PlanQuote {
  return {
    plan_key: "chat",
    name: "Chat",
    description: "",
    included_voice_minutes: 0,
    included_dialogs: 1000,
    channels: ["whatsapp"],
    is_voice_included: false,
    trial_days: 14,
    grace_period_days: 7,
    annual_discount_percent: 15,
    monthly_price: money(9900, "EUR"),
    annual_price: money(100980, "EUR"),
    setup_fee: money(15000, "EUR"),
    overage_price_per_minute: money(15, "EUR"),
    additional_location_price: money(6900, "EUR"),
    ...overrides,
  };
}

describe("landing country", () => {
  const available = ["GE", "DE", "TR", "US", "RU"];

  it("shows the country the visitor picked", () => {
    expect(pickLandingCountry({ requested: "de", available })).toBe("DE");
    expect(pickLandingCountry({ requested: " ge ", available })).toBe("GE");
  });

  it("shows US prices to everyone else, whatever their address or language", () => {
    expect(pickLandingCountry({ available })).toBe("US");
    expect(pickLandingCountry({ requested: "XX", available })).toBe("US");
    expect(pickLandingCountry({ requested: "", available })).toBe("US");
  });

  it("shows no prices only when US prices are not offered", () => {
    expect(pickLandingCountry({ available: ["IT", "DE"] })).toBeNull();
    expect(pickLandingCountry({ available: [] })).toBeNull();
  });

  it("reads Accept-Language best first", () => {
    expect(acceptLanguageTags("de;q=0.5, ru-RU, ka;q=0.8, *")).toEqual(["ru-RU", "ka", "de"]);
    expect(acceptLanguageTags("en;q=abc")).toEqual([]);
    expect(acceptLanguageTags(null)).toEqual([]);
  });
});

describe("shared trial", () => {
  it("names the trial only when every plan has the same one", () => {
    expect(sharedTrialDays([quote(), quote({ plan_key: "plus" })])).toBe(14);
    expect(sharedTrialDays([quote(), quote({ trial_days: 7 })])).toBeNull();
    expect(sharedTrialDays([quote({ trial_days: 0 })])).toBeNull();
    expect(sharedTrialDays([])).toBeNull();
  });
});
