import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it } from "vitest";

import { visiblePages } from "@/lib/sections";
import { renderInLocale, textsIn } from "@/test/render";

import { SettingsLinks } from "./SettingsLinks";

const pages = visiblePages("settings", "owner");

it.each(["en", "es", "fr", "it", "ru"] as const)("keeps the common links in view and every setting reachable in %s", async (locale) => {
  const { t } = textsIn(locale);
  const user = userEvent.setup();
  renderInLocale(<SettingsLinks businessId="one" pages={pages} current="settings" />, { locale });
  expect(screen.getAllByRole("link")).toHaveLength(4);
  const more = screen.getByRole("button", { name: t("navigation.moreSettings") });
  expect(more.getAttribute("aria-expanded")).toBe("false");
  await user.click(more);
  expect(more.getAttribute("aria-expanded")).toBe("true");
  for (const entry of pages) {
    expect(screen.getByRole("link", { name: t(entry.label) }).getAttribute("href")).toBe(`/b/one/${entry.page}`);
  }
  expect(screen.getAllByRole("link")).toHaveLength(11);
  await user.keyboard("{Enter}");
  expect(screen.getAllByRole("link")).toHaveLength(4);
});

it("keeps a bookmarked setting visible and current without repeating it in More", async () => {
  const user = userEvent.setup();
  renderInLocale(<SettingsLinks businessId="one" pages={pages} current="settings/privacy" />);
  const current = screen.getByRole("link", { current: "page" });
  expect(current.getAttribute("href")).toBe("/b/one/settings/privacy");
  await user.click(screen.getByRole("button"));
  expect(screen.getAllByRole("link")).toHaveLength(11);
  expect(screen.getByRole("link", { current: "page" })).toBe(current);
});
