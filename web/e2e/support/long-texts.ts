/**
 * Long texts never break a layout. The pseudo-locale (accented English, 40 %
 * longer, in brackets: src/i18n/pseudo.ts) stands in for Italian and any
 * language to come, which run longer than English: every page of a business,
 * the setup invitation and tunnel, the business list, the account settings
 * (Reduce motion among them) and the sign-in page, on a desktop and on a
 * phone, fit the screen and keep every button, tab and link whole. Its right-to-left twin (`ar-XB`) checks the same pages laid out
 * right to left (the layout stays ready for such a language): a box placed by a physical side would push the page sideways
 * there. One spec file per direction (pseudo-locale-ltr.spec.ts,
 * pseudo-locale-rtl.spec.ts), so CI's shards can run them side by side.
 */

import type { Page } from "@playwright/test";

import { pseudoLocalize } from "../../src/i18n/pseudo";
import { SECTION_PAGES, visibleSections } from "../../src/lib/sections";

import { expect, test } from "./fixtures";
import { en } from "./messages";
import { waitForNetworkQuiet } from "./network";
import { findOverflow, usePseudoLocale } from "./overflow";

type Direction = "ltr" | "rtl";

const SCREENS = [
  { name: "desktop", viewport: { width: 1440, height: 900 }, isMobile: false },
  { name: "phone", viewport: { width: 390, height: 844 }, isMobile: true },
] as const;

const OWNER_PAGES: readonly string[] = visibleSections("owner").flatMap(
  (section) => SECTION_PAGES[section].map((entry) => entry.page),
);

const TUNNEL_STEPS = [
  "business",
  "place",
  "offer",
  "hours",
  "people",
  "channels",
  "try",
  "launch",
] as const;

/** A test that opens every page of a business may take three minutes. */
export const LONG_TEXTS_TIMEOUT_MS = 180_000;

async function expectFits(
  page: Page,
  path: string,
  direction: Direction,
): Promise<void> {
  await page.goto(path);
  await expect(page.locator("html")).toHaveAttribute("dir", direction);
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await waitForNetworkQuiet(page);
  // The texts are the pseudo-locale's (not a page left in English).
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(/^\[.*\]$/);
  expect(
    await findOverflow(page),
    `${path} at ${page.viewportSize()?.width} px`,
  ).toEqual([]);
}

/** Declares the checks of one direction on every screen. */
export function checkLongTexts(direction: Direction): void {
  for (const screen of SCREENS) {
    test.describe(`long texts on a ${screen.name}, ${direction === "rtl" ? "right to left" : "left to right"}`, () => {
      test.use({
        viewport: screen.viewport,
        isMobile: screen.isMobile,
        hasTouch: screen.isMobile,
      });

      test("every page of a business fits", async ({
        page,
        context,
        owner,
      }) => {
        await usePseudoLocale(context, direction);
        for (const path of OWNER_PAGES) {
          await test.step(path, () =>
            expectFits(page, `/b/${owner.businessId}/${path}`, direction),
          );
        }
      });

      test("the setup invitation, every screen of the tunnel and the business list fit", async ({
        page,
        context,
        newOwner,
      }) => {
        await usePseudoLocale(context, direction);
        await test.step("setup", () =>
          expectFits(page, `/b/${newOwner.businessId}/overview`, direction));
        for (const step of TUNNEL_STEPS) {
          await test.step(`tunnel: ${step}`, () =>
            expectFits(
              page,
              `/b/${newOwner.businessId}/setup?step=${step}`,
              direction,
            ));
        }
        await test.step("create", () => expectFits(page, "/create", direction));
        await test.step("full setup", () => expectFits(page, "/create?step=business", direction));
        await test.step("businesses", () =>
          expectFits(page, "/businesses", direction));
      });

      test("the account settings, Reduce motion among them, fit", async ({
        page,
        context,
        owner,
      }) => {
        await usePseudoLocale(context, direction);
        await expectFits(page, `/b/${owner.businessId}/overview`, direction);
        // A phone keeps them in the More sheet, a desktop in the account menu.
        const opener = pseudoLocalize(
          screen.isMobile ? en.navigation.more : en.account.menu,
        );
        await page.getByRole("button", { name: opener }).click();
        const panel = page.getByRole("dialog", { name: opener });
        const motion = { name: pseudoLocalize(en.account.motion) };
        await expect(panel.getByRole("checkbox", motion)).toBeVisible();
        expect(await findOverflow(page)).toEqual([]);
        // Its label and hint wrap inside the panel.
        const setting = panel
          .locator("label")
          .filter({ has: page.getByRole("checkbox", motion) });
        const [panelBox, settingBox] = await Promise.all([
          panel.boundingBox(),
          setting.boundingBox(),
        ]);
        if (!panelBox || !settingBox) {
          throw new Error("the account settings are not laid out");
        }
        expect(settingBox.x).toBeGreaterThanOrEqual(panelBox.x - 1);
        expect(settingBox.x + settingBox.width).toBeLessThanOrEqual(
          panelBox.x + panelBox.width + 1,
        );
        expect(
          await setting.evaluate(
            (label) => label.scrollWidth <= label.clientWidth + 1,
          ),
        ).toBe(true);
      });

      test("the sign-in page fits", async ({ page, context }) => {
        await usePseudoLocale(context, direction);
        await expectFits(page, "/login", direction);
      });
    });
  }
}
