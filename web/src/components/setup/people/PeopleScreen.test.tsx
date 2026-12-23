import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { renderInLocale, textsIn } from "@/test/render";

import type { StepContext } from "../flow/stepContext";
import { PeopleScreen } from "./PeopleScreen";

const inbox = "owner@example.test";
const add = vi.fn();
const people = { add, contacts: [] as { channel: string; name: string; address: string }[], telegram: { isLinking: false } };
const next = vi.fn();
const refresh = vi.fn();
const ctx = { next, refresh, wizard: { profile: {} }, starters: {} } as unknown as StepContext;

vi.mock("./usePeople", () => ({ usePeople: () => people }));
vi.mock("../edit/PeopleEditExtras", () => ({ PeopleEditExtras: () => null }));
vi.mock("@/components/business/BusinessContext", () => ({
  useBusiness: () => ({ me: { user: { email: inbox, display_name: "Alex" } }, business: { owner_language: "en" } }),
}));

describe("The first handoff recipient", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    people.contacts = [];
    people.telegram.isLinking = false;
    add.mockResolvedValue(true);
  });

  it.each(["en", "es", "ru", "fr", "it"] as const)("explicitly chooses the displayed inbox and continues once saved (%s)", async (locale) => {
    const { t } = textsIn(locale);
    renderInLocale(<PeopleScreen ctx={ctx} />, { locale });
    expect(add).not.toHaveBeenCalled();
    expect(screen.queryByRole("button", { name: t("tunnel.continue") })).toBeNull();
    await userEvent.click(screen.getByRole("button", { name: `${t("tunnelTeam.people.emailAndContinue")} ${inbox}` }));
    expect(add).toHaveBeenCalledExactlyOnceWith({ name: "Alex", channel: "email", address: inbox, language: "en" });
    expect(refresh).toHaveBeenCalledOnce();
    expect(next).toHaveBeenCalledOnce();
  });

  it("stays on the step if saving fails", async () => {
    add.mockResolvedValueOnce(false);
    renderInLocale(<PeopleScreen ctx={ctx} />);
    await userEvent.click(screen.getByRole("button", { name: /owner@example.test/ }));
    expect(add).toHaveBeenCalledOnce();
    expect(refresh).not.toHaveBeenCalled();
    expect(next).not.toHaveBeenCalled();
  });

  it.each(["edit", "recipient", "draft", "telegram"])("adds without navigating during %s", async (state) => {
    if (state === "recipient") people.contacts = [{ channel: "email", address: "team@example.test", name: "Team" }];
    people.telegram.isLinking = state === "telegram";
    const { t } = textsIn("en");
    renderInLocale(<PeopleScreen ctx={ctx} mode={state === "edit" ? "edit" : "tunnel"} />, { locale: "en" });
    if (state === "draft") await userEvent.click(screen.getByText(t("tunnelTeam.people.someoneElse")));
    expect(screen.queryByText(t("tunnelTeam.people.emailAndContinue"))).toBeNull();
    await userEvent.click(screen.getByRole("button", { name: /owner@example.test/ }));
    expect(add).toHaveBeenCalledOnce();
    expect(next).not.toHaveBeenCalled();
  });
});
