import { screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { api } from "@/api/client";
import type { BusinessView, CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import type { DashboardPackageUsage } from "@/components/insights/types";
import { renderInLocale, textsIn } from "@/test/render";

import { PackageCard } from "./PackageCard";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn() } }));

const business = { id: "business_usage", viewer_role: "staff", status: "live", currency_code: "USD", timezone: "America/Los_Angeles" } as unknown as BusinessView;
const me = { user: { is_platform_admin: false } } as unknown as CurrentUserView;
const usage: DashboardPackageUsage = {
  period_start: Date.UTC(2026, 10, 1) * 1000, period_end: Date.UTC(2026, 11, 1) * 1000,
  used_voice_minutes: 120, included_voice_minutes: 400, voice_usage_percent: 30,
  used_dialogs: 80, included_dialogs: 100, dialog_usage_percent: 80, overage_voice_minutes: 0,
};

function card(data: DashboardPackageUsage | null) {
  return <BusinessProvider business={business} me={me}><PackageCard usage={data} /></BusinessProvider>;
}

it.each(["en", "es", "ru", "fr", "it"] as const)("separates monthly allowances and the remaining amounts in %s", (locale) => {
  const { t } = textsIn(locale);
  renderInLocale(card(usage), { locale });
  expect(screen.getByRole("heading", { name: t("dashboard.usage.monthly") })).toBeTruthy();
  const voice = screen.getByRole("meter", { name: t("dashboard.usage.voiceMinutes") });
  expect(voice.getAttribute("aria-valuenow")).toBe("120");
  expect(voice.getAttribute("aria-valuemax")).toBe("400");
  expect(voice.getAttribute("aria-valuetext")).toContain(t("dashboard.usage.left", { count: "280" }));
  expect(screen.getByRole("meter", { name: t("dashboard.usage.dialogs") }).getAttribute("aria-valuetext")).toContain(
    t("dashboard.usage.left", { count: "20" }),
  );
  expect(api.GET).not.toHaveBeenCalled();
});

it("uses business time and the real overage, even if the owner changed the plan", () => {
  renderInLocale(card({ ...usage, used_voice_minutes: 490, voice_usage_percent: 122, overage_voice_minutes: 7 }));
  const meter = screen.getByRole("meter", { name: "Voice minutes" });
  expect(meter.getAttribute("aria-valuenow")).toBe("400");
  expect(meter.getAttribute("aria-valuetext")).toContain("490 of 400");
  expect(screen.getByText("0 left")).toBeTruthy();
  expect(screen.getByText(/Nov.*30/)).toBeTruthy();
  expect(screen.getByText(/7 min above/)).toBeTruthy();
  expect(api.GET).not.toHaveBeenCalled();
});

it("omits unavailable limits, shows a genuine zero and doesn't fabricate a plan", () => {
  const { rerender } = renderInLocale(card({ ...usage, included_voice_minutes: 0, used_voice_minutes: 0,
    voice_usage_percent: null, dialog_usage_percent: null, used_dialogs: 0 }));
  expect(screen.getAllByRole("meter")).toHaveLength(1);
  expect(screen.getByText("100 left")).toBeTruthy();
  expect(screen.getByText("0%")).toBeTruthy();
  rerender(card(null));
  expect(screen.queryByRole("meter")).toBeNull();
  expect(screen.getByText("No active plan")).toBeTruthy();
});

it("distinguishes a first call from zero without rounding a nearly full package up", () => {
  renderInLocale(card({ ...usage, used_voice_minutes: 2, voice_usage_percent: 0,
    used_dialogs: 999, included_dialogs: 1000, dialog_usage_percent: 99 }));
  expect(screen.getByText("1%")).toBeTruthy();
  expect(screen.getByRole("meter", { name: "Voice minutes" }).getAttribute("aria-valuetext")).toContain("2 of 400 · 1%");
  expect(screen.getByText("99%")).toBeTruthy();
  expect(screen.getByText("1 left")).toBeTruthy();
});

it("does not request a voice price for an owner approaching only the chat limit", () => {
  renderInLocale(
    <BusinessProvider business={{ ...business, viewer_role: "owner" }} me={me}>
      <PackageCard usage={usage} />
    </BusinessProvider>,
  );
  expect(screen.getByText(textsIn("en").t("dashboard.usage.warningStaff"))).toBeTruthy();
  expect(api.GET).not.toHaveBeenCalled();
});
