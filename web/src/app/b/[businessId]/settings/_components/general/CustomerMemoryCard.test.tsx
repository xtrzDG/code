import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";

import { renderInLocale, textsIn } from "@/test/render";

import { CustomerMemoryCard } from "./CustomerMemoryCard";

vi.mock("@/components/business/BusinessContext", () => ({ useBusiness: () => ({ isOwner: false }) }));
vi.mock("../../_lib/useAssistantSettings", () => ({
  useAssistantSettings: () => ({
    settings: { data: { remembers_customers: false, shares_team_notes: false } },
    save: { isPending: false },
  }),
}));

it("lets staff read the memory examples even when memory is off, with privacy and permissions always in view", async () => {
  const { t } = textsIn("it");
  const user = userEvent.setup();
  renderInLocale(<CustomerMemoryCard />, { locale: "it" });

  const summary = screen.getByText(t("customerMemory.remembers.title"));
  const details = summary.closest("details");
  expect(details).toHaveProperty("open", false);
  expect(details?.contains(screen.getByText(t("customerMemory.remembers.summaries")))).toBe(true);
  expect(details?.contains(screen.getByText(t("customerMemory.privacy")))).toBe(false);
  expect(details?.contains(screen.getByText(t("customerMemory.ownerOnly")))).toBe(false);
  const switches = screen.getAllByRole("switch");
  expect(switches).toHaveLength(2);
  for (const control of switches) {
    expect(control).toHaveProperty("disabled", true);
    expect(details?.contains(control)).toBe(false);
  }

  await user.click(summary);
  expect(details).toHaveProperty("open", true);
});
