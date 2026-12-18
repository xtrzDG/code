import { describe, expect, it } from "vitest";

import { joinCampaign, ownerContact, paymentMode, stripeState } from "./outreach";

describe("the outreach page's data", () => {
  it("names a payment's mode, unknown when it was not recorded", () => {
    expect(paymentMode(true)).toBe("live");
    expect(paymentMode(false)).toBe("test");
    expect(paymentMode(null)).toBe("unknown");
    expect(paymentMode(undefined)).toBe("unknown");
  });

  it("says whether Stripe takes real money now", () => {
    expect(stripeState({ stripe_mode: "live" })).toBe("live");
    expect(stripeState({ stripe_mode: "test" })).toBe("test");
    expect(stripeState({ stripe_mode: "not_configured" })).toBe("not_configured");
  });

  it("joins campaign values with a dash for the missing ones", () => {
    expect(joinCampaign(["cold-email", null, "december"])).toBe("cold-email / — / december");
    expect(joinCampaign([null, undefined, ""])).toBe("—");
  });

  it("reaches an owner by e-mail, else phone", () => {
    expect(ownerContact({ email: "owner@hotel.example", phone_number: null })).toBe("owner@hotel.example");
    expect(ownerContact({ email: null, phone_number: "+995555123456" })).toBe("+995555123456");
    expect(ownerContact({ email: null, phone_number: null })).toBe("—");
  });
});
