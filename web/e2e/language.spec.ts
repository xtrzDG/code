import type { Page } from "@playwright/test";

import { expect, test } from "./support/fixtures";
import { CABINET_LANGUAGES, LOCALE_NATIVE_NAMES } from "../src/i18n/config";
import { en, it, ru } from "./support/messages";

/** The user menu at the bottom of the sidebar holds the language. */
async function chooseLanguage(
  page: Page,
  menuLabel: string,
  languageLabel: string,
  locale: string,
): Promise<void> {
  await page.getByRole("button", { name: menuLabel }).click();
  await page
    .getByRole("combobox", { name: languageLabel })
    .selectOption(locale);
  await expect(page.locator("html")).toHaveAttribute("lang", locale);
}

test("switches the interface language from the user menu and keeps it", async ({
  page,
  owner,
}) => {
  await page.goto(`/b/${owner.businessId}/overview`);
  const navigation = page.getByRole("navigation", {
    name: en.nav.mainNavigation,
  });

  await expect(page.locator("html")).toHaveAttribute("lang", "en");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await expect(
    navigation.getByRole("link", {
      name: en.navigation.sections.bookings,
      exact: true,
    }),
  ).toBeVisible();

  await chooseLanguage(page, en.account.menu, en.language.label, "it");
  const italianNavigation = page.getByRole("navigation", {
    name: it.nav.mainNavigation,
  });
  await expect(
    italianNavigation.getByRole("link", {
      name: it.navigation.sections.bookings,
      exact: true,
    }),
  ).toBeVisible();
  // Every cabinet language reads left to right.
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");

  // The choice is stored (cookie and account) and survives a reload.
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("lang", "it");
  await italianNavigation
    .getByRole("link", { name: it.navigation.sections.settings, exact: true })
    .click();
  await expect(
    page.getByRole("heading", {
      level: 1,
      name: it.navigation.sections.settings,
    }),
  ).toBeVisible();

  await chooseLanguage(page, it.account.menu, it.language.label, "en");
  await expect(
    navigation.getByRole("link", {
      name: en.navigation.sections.settings,
      exact: true,
    }),
  ).toHaveAttribute("aria-current", "page");
});

test("offers the five interface languages and switches to Russian", async ({
  page,
  owner,
}) => {
  await page.goto(`/b/${owner.businessId}/overview`);
  await page.getByRole("button", { name: en.account.menu }).click();
  const picker = page.getByRole("combobox", { name: en.language.label });
  // Each language in its own name, in the switcher's order.
  await expect(picker.locator("option")).toHaveText(
    CABINET_LANGUAGES.map((locale) => LOCALE_NATIVE_NAMES[locale]),
  );

  await picker.selectOption({ label: LOCALE_NATIVE_NAMES.ru });
  await expect(page.locator("html")).toHaveAttribute("lang", "ru");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await expect(
    page
      .getByRole("navigation", { name: ru.nav.mainNavigation })
      .getByRole("link", { name: ru.navigation.sections.bookings, exact: true }),
  ).toBeVisible();

  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("lang", "ru");
  await chooseLanguage(page, ru.account.menu, ru.language.label, "en");
});
