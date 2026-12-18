/**
 * The six sections: every section and page opens from the sidebar (the
 * open section's pages under it) and on a phone from the tab bar and
 * "More", fits the screen, and the sidebar folds to icons and stays so.
 * The tab bar's names keep their words whole in every cabinet language.
 */

import type { Page } from "@playwright/test";

import { SECTION_PAGES, visibleSections, type BusinessSection } from "../src/lib/sections";

import { WEB_URL } from "./support/env";
import { expect, test } from "./support/fixtures";
import { en, es, fr, it, ru } from "./support/messages";
import { waitForNetworkQuiet } from "./support/network";

type MessagePath = string;

/** The English text of a dictionary key ("navigation.pages.settingsTeam"). */
function text(key: MessagePath): string {
  return key.split(".").reduce<unknown>((node, part) => (node as Record<string, unknown>)[part], en) as string;
}

async function expectPageOpened(page: Page, businessId: string, path: string): Promise<void> {
  await expect(page).toHaveURL(new RegExp(`/b/${businessId}/${path}(\\?|$)`));
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await waitForNetworkQuiet(page);
  // No page failed to load its data.
  await expect(page.getByRole("button", { name: en.common.retry })).toHaveCount(0);
}

for (const width of [390, 1440]) {
  test(`the owner opens today's bookings in one step at ${width}px`, async ({ page, owner }) => {
    await page.setViewportSize({ width, height: 844 });
    await page.goto(`/b/${owner.businessId}/overview`);
    const today = page.locator("[data-today-block]");
    const bookings = today.getByRole("link", { name: new RegExp(en.value.queue.bookings) });
    await expect(bookings).toBeInViewport();
    await bookings.click();
    await expect(page).toHaveURL(new RegExp(`/b/${owner.businessId}/bookings\\?range=today$`));
    const ranges = page.getByRole("group", { name: en.bookings.filters.range, exact: true });
    await expect(ranges.getByRole("radio", { name: en.bookings.ranges.today, exact: true })).toBeChecked();
  });
}

test("with reduced motion, the current tab stays underlined when the assistant header moves", async ({ page, owner }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`/b/${owner.businessId}/assistant/knowledge`);
  const tabs = page.getByRole("navigation", {
    name: en.navigation.sectionPages.replace("{section}", en.navigation.sections.assistant),
  });
  const current = tabs.locator('a[aria-current="page"]');
  await expect(current).toBeVisible();
  await waitForNetworkQuiet(page);
  const marker = current.locator(':scope > [aria-hidden="true"]');
  await expect(marker).toBeVisible();
  await expect(marker).toHaveCSS("transform", "none");
  const distance = await marker.evaluate((element) =>
    Math.abs(element.getBoundingClientRect().bottom - element.closest("a")!.getBoundingClientRect().bottom),
  );
  expect(distance).toBeLessThanOrEqual(1);
});

test("signed-in language and theme controls have 44px targets", async ({ page, owner }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`/b/${owner.businessId}/overview`);
  await page.goto("/account/security");
  // Wait for the security screen, including the end of the streamed loading state.
  await expect(page.getByRole("heading", { level: 1, name: en.security.title, exact: true })).toBeVisible();
  const header = page.locator("[data-owner-header]");
  await expect(header).toHaveCount(1);
  await expect(header).toBeVisible();
  const choices = header.locator('select, label:has(> input[type="radio"])');
  await expect(choices).toHaveCount(4);
  for (const choice of await choices.all()) {
    const box = await choice.boundingBox();
    expect(box?.height ?? 0).toBeGreaterThanOrEqual(44);
    expect(box?.width ?? 0).toBeGreaterThanOrEqual(44);
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

async function openSetting(page: Page, label: string, advanced: boolean) {
  const links = page.getByRole("navigation", { name: new RegExp(en.navigation.sections.settings) });
  const link = links.getByRole("link", { name: label, exact: true });
  if (advanced && !(await link.isVisible())) {
    const toggle = links.getByRole("button", { name: en.navigation.moreSettings });
    await expect(toggle).toHaveAttribute("aria-expanded", "false");
    await toggle.click();
    await expect(toggle).toHaveAttribute("aria-expanded", "true");
  }
  await link.click();
  await expect(link).toHaveAttribute("aria-current", "page");
  await expect(links.locator('[aria-current="page"]')).toHaveCount(1);
}

test.describe("every section of a business", () => {
  test("opens from the sidebar, with the open section's pages under it", async ({ page, owner }) => {
    await page.goto(`/b/${owner.businessId}/overview`);
    const navigation = page.getByRole("navigation", { name: en.nav.mainNavigation });

    for (const section of visibleSections("owner")) {
      await test.step(section, async () => {
        const sectionLink = navigation.getByRole("link", { name: text(`navigation.sections.${section}`), exact: true });
        await sectionLink.click();
        await expectPageOpened(page, owner.businessId, section);
        await expect(sectionLink).toHaveAttribute("aria-current", "page");

        for (const entry of SECTION_PAGES[section].slice(1)) {
          if (entry.page === "settings/documents") {
            // The enabled case opens the link in accounting-documents.spec.ts.
            await expect(navigation.getByRole("link", { name: en.documents.title, exact: true })).toHaveCount(0);
            await expect(navigation.getByRole("link", { name: en.books.accountant, exact: true })).toHaveCount(0);
          } else if (section === "settings") {
            await expect(navigation.getByRole("link", { name: text(entry.label), exact: true })).toHaveCount(0);
            await openSetting(page, text(entry.label), Boolean(entry.isAdvanced));
            await expectPageOpened(page, owner.businessId, entry.page);
          } else {
            if (entry.isAdvanced) {
              await navigation.getByRole("button", { name: en.navigation.advanced }).click();
            }
            await navigation.getByRole("link", { name: text(entry.label), exact: true }).click();
            await expectPageOpened(page, owner.businessId, entry.page);
            await expect(navigation.getByRole("link", { name: text(entry.label), exact: true })).toHaveAttribute("aria-current", "page");
            // The section's own tabs mark the same page.
            const tabs = page.getByRole("navigation", { name: new RegExp(text(`navigation.sections.${section}`)) });
            await expect(tabs.locator('[aria-current="page"]')).toHaveCount(1);
          }
        }
      });
    }
  });

  test("folds the sidebar to icons and keeps it folded", async ({ page, owner }) => {
    await page.goto(`/b/${owner.businessId}/bookings`);
    await page.getByRole("button", { name: en.navigation.collapse }).click();
    const navigation = page.getByRole("navigation", { name: en.nav.mainNavigation });
    // Folded, every section keeps its name for screen readers.
    await expect(navigation.getByRole("link", { name: en.navigation.sections.bookings, exact: true })).toHaveAttribute(
      "aria-current",
      "page",
    );
    await page.reload();
    await expect(page.getByRole("button", { name: en.navigation.expand })).toBeVisible();
    await page.getByRole("button", { name: en.navigation.expand }).click();
    await expect(page.getByRole("button", { name: en.navigation.collapse })).toBeVisible();
  });

  test("the user menu holds the theme, all businesses and signing out", async ({ page, owner }) => {
    await page.goto(`/b/${owner.businessId}/overview`);
    await page.getByRole("button", { name: en.account.menu }).click();
    const menu = page.getByRole("dialog", { name: en.account.menu });
    await menu.getByTitle(en.theme.light, { exact: true }).click();
    await expect(menu.getByRole("radio", { name: en.theme.light })).toBeChecked();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
    await expect(menu.getByRole("link", { name: en.account.businesses })).toBeVisible();
    await expect(menu.getByRole("button", { name: en.shell.signOut })).toBeVisible();
  });
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

  const fits = async (page: Page, where: string) => {
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow, `${where} scrolls sideways`).toBeLessThanOrEqual(0);
  };

  test("the tab bar opens four sections and More the rest", async ({ page, owner }) => {
    await page.goto(`/b/${owner.businessId}/overview`);
    const tabBar = page.getByRole("navigation", { name: en.navigation.tabBar });
    const inTabBar: BusinessSection[] = ["inbox", "bookings"];

    for (const section of inTabBar) {
      await test.step(section, async () => {
        const place = tabBar.getByRole("link", { name: text(`navigation.sections.${section}`), exact: true });
        await place.click();
        await expectPageOpened(page, owner.businessId, section);
        await expect(place).toHaveAttribute("aria-current", "page");
        // Every place is big enough for a thumb.
        expect((await place.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(44);
        await fits(page, section);
      });
    }

    for (const section of ["offer", "hours"] as const) {
      const title = en.profileEdit.sections[section].title;
      const tab = tabBar.getByRole("link", { name: title, exact: true });
      await tab.click();
      await expect(page).toHaveURL(new RegExp(`/assistant/profile/${section}$`));
      await expect(page.getByRole("heading", { level: 2, name: title, exact: true })).toBeVisible();
      await expect(tab).toHaveAttribute("aria-current", "page");
      expect((await tab.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(44);
      await fits(page, section);
    }

    for (const entry of [...SECTION_PAGES.overview, ...SECTION_PAGES.assistant, ...SECTION_PAGES.customers, ...SECTION_PAGES.settings]) {
      await test.step(entry.page, async () => {
        await tabBar.getByRole("button", { name: en.navigation.more }).click();
        if (entry.page === "settings/documents") {
          // Disabled here. The enabled journey exercises both entry points.
          const menu = page.getByRole("dialog", { name: en.navigation.more });
          await expect(menu).toBeVisible();
          await expect(menu.getByRole("link", { name: en.documents.title, exact: true })).toHaveCount(0);
          await expect(menu.getByRole("link", { name: en.books.accountant, exact: true })).toHaveCount(0);
          await page.keyboard.press("Escape");
          await expect(menu).toBeHidden();
          return;
        }
        const sheet = page.getByRole("dialog", { name: en.navigation.more });
        await expect(sheet).toBeVisible();
        if (entry.page.startsWith("settings")) {
          await sheet.getByRole("link", { name: en.navigation.sections.settings, exact: true }).click();
          await expect(sheet).toBeHidden();
          await expectPageOpened(page, owner.businessId, "settings");
          await openSetting(page, text(entry.label), Boolean(entry.isAdvanced));
        } else {
          const link = sheet.getByRole("link", { name: text(entry.label), exact: true });
          if (entry.isAdvanced) {
            const group = sheet.locator("details").filter({ has: page.getByText(text(entry.label), { exact: true }) });
            await expect(group).toHaveCount(1);
            // Reopening the sheet on an advanced page expands its own group.
            if (!(await group.evaluate((node) => node.hasAttribute("open")))) {
              await expect(link).toBeHidden();
              await group.getByText(en.navigation.advanced, { exact: true }).click();
            }
            await expect(link).toBeVisible();
          }
          await link.click();
        }
        await expect(sheet).toBeHidden();
        await expectPageOpened(page, owner.businessId, entry.page);
        await fits(page, entry.page);
      });
    }
  });

  test("the tab bar's names keep their words whole in every language", async ({ page, context, owner }) => {
    const languages = { en, es, fr, it, ru };
    for (const [locale, messages] of Object.entries(languages)) {
      await test.step(locale, async () => {
        await context.addCookies([{ name: "aw_locale", value: locale, url: WEB_URL, sameSite: "Lax" }]);
        await page.goto(`/b/${owner.businessId}/overview`);
        const tabBar = page.getByRole("navigation", { name: messages.navigation.tabBar });
        await expect(tabBar.locator("[data-tab-label]")).toHaveCount(5);
        // A word on two lines ("Posteingan|g") or cut with "…" is a problem; two words on two lines are not.
        const problems = await tabBar.evaluate((nav) =>
          [...nav.querySelectorAll<HTMLElement>("[data-tab-label]")].flatMap((label) => {
            const text = label.textContent ?? "";
            const found: string[] = [];
            if (label.scrollWidth > label.clientWidth + 1 || label.scrollHeight > label.clientHeight + 1) {
              found.push(`“${text}” is cut`);
            }
            const node = label.firstChild;
            let start = 0;
            for (const word of text.split(" ")) {
              if (node) {
                const range = document.createRange();
                range.setStart(node, start);
                range.setEnd(node, start + word.length);
                const lines = new Set([...range.getClientRects()].filter((rect) => rect.width > 0).map((rect) => Math.round(rect.top)));
                if (lines.size > 1) found.push(`“${word}” breaks inside`);
              }
              start += word.length + 1;
            }
            return found;
          }),
        );
        expect(problems, `the tab bar in ${locale}`).toEqual([]);
      });
    }
  });

  test("More holds the business switcher and the account", async ({ page, owner }) => {
    await page.goto(`/b/${owner.businessId}/bookings`);
    await page.getByRole("button", { name: en.navigation.more }).click();
    const sheet = page.getByRole("dialog", { name: en.navigation.more });
    await expect(sheet.getByRole("button", { name: new RegExp(en.shell.switchBusiness) })).toBeVisible();
    const audit = sheet.getByRole("link", { name: en.navigation.pages.settingsAudit });
    await expect(audit).toBeHidden();
    await sheet.getByRole("link", { name: en.navigation.sections.settings, exact: true }).click();
    await expect(sheet).toBeHidden();
    await expectPageOpened(page, owner.businessId, "settings");
    const settings = page.getByRole("navigation", { name: new RegExp(en.navigation.sections.settings) });
    const auditLink = settings.getByRole("link", { name: en.navigation.pages.settingsAudit, exact: true });
    await expect(auditLink).toBeHidden();
    await settings.getByRole("button", { name: en.navigation.moreSettings }).click();
    await expect(auditLink).toBeVisible();
    await page.getByRole("navigation", { name: en.navigation.tabBar }).getByRole("button", { name: en.navigation.more, exact: true }).click();
    await expect(sheet).toBeVisible();
    await expect(sheet.getByRole("combobox", { name: en.language.label })).toBeVisible();
    await expect(sheet.getByRole("group", { name: en.theme.label })).toBeVisible();
    await expect(sheet.getByRole("button", { name: en.shell.signOut })).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(sheet).toBeHidden();
  });
});
