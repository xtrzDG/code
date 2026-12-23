/**
 * "Get a number" on the phone channel card and in the setup tunnel. The
 * e2e server rents no numbers by itself (no PHONE_NUMBER_PROVIDER), so a
 * search there says our team arranges the number and the owner sends a
 * request, then cancels it. Taking a number on offer is served by the test
 * (the carrier is not reachable here): the dialog shows the monthly price,
 * asks to confirm and sends the price the owner saw.
 */

import type { Page } from "@playwright/test";

import type { Schema } from "../src/api/types";

import { expect, test } from "./support/fixtures";
import { en, es, fr, it, ru } from "./support/messages";
import { WEB_URL } from "./support/env";
import { expectNoSidewaysScroll } from "./support/tunnel";

const phone = en.phoneNumbers;
const AUSTIN: Schema<"PhoneNumberOfferList"> = {
  country_code: "US",
  number_type: "local",
  availability: "self_serve",
  monthly_price: { money: { amount_minor: 1200, currency_code: "EUR" }, text: "€12.00", is_estimated: false },
  offers: [{ phone_number: "+15125550142", display_number: "+1 512-555-0142", offer_token: "1767225600.AAAAAAAAAAAAAAAAAAAAAA", locality: "Austin", region: "TX" }],
};

const RENTED: Schema<"RentedPhoneNumberView"> = {
  phone_number: "+15125550142",
  display_number: "+1 512-555-0142",
  country_code: "US",
  number_type: "local",
  locality: "Austin",
  monthly_price: AUSTIN.monthly_price!,
  status: "active",
  is_attached: false,
  has_answering_agent: true,
  rented_at: 1,
};

async function openGetNumber(page: Page) {
  await page.getByRole("button", { name: phone.panel.getNumber }).click();
  const dialog = page.getByRole("dialog", { name: phone.dialog.title });
  await expect(dialog).toBeVisible();
  return dialog;
}

test("where our team arranges numbers the owner asks it, then cancels", async ({ page, owner }) => {
  await page.goto(`/b/${owner.businessId}/assistant/channels`);
  await expect(page.getByText(phone.panel.noNumber)).toBeVisible();

  const dialog = await openGetNumber(page);
  // A self-serve country, but this server has no carrier: the team arranges it.
  await dialog.getByLabel(phone.dialog.country).selectOption("US");
  await dialog.getByLabel(phone.dialog.city, { exact: false }).fill("Austin");
  await dialog.getByRole("button", { name: phone.dialog.search }).click();
  await expect(dialog.getByText(phone.request.on_request)).toBeVisible();
  await dialog.getByRole("button", { name: phone.request.ask }).click();

  await expect(dialog).toBeHidden();
  await expect(page.getByText(phone.panel.requestTitle)).toBeVisible();
  await expect(page.getByText(/near Austin/)).toBeVisible();

  await page.reload();
  await expect(page.getByText(phone.panel.requestTitle)).toBeVisible();
  await page.getByRole("button", { name: phone.panel.cancelRequest }).click();
  await expect(page.getByRole("button", { name: phone.panel.getNumber })).toBeVisible();
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("the rented number, agreement and answering action fit at 390 px in every cabinet language", async ({ page, owner }) => {
    const base = `**/api/backend/v1/businesses/${owner.businessId}`;
    const line: Schema<"PhoneLineView"> = {
      business_id: owner.businessId, are_numbers_self_serve: true, default_country_code: "US",
      rented_number: { ...RENTED, has_answering_agent: false }, answer_action: "publish",
    };
    const connection: Schema<"ChannelView"> = {
      id: "channel_5f0c6b1e-2a3d-4c5b-9e8f-7a6b5c4d3e2f", business_id: owner.businessId,
      channel: "phone", account_id: RENTED.phone_number, status: "connected", has_credential: true, updated_at: 1,
    };
    await page.route(`${base}/phone-line?*`, (route) => route.fulfill({ json: line }));
    await page.route(`${base}/channels`, (route) => route.fulfill({ json: [connection] }));
    await page.route(`${base}/dpa`, (route) => route.fulfill({ json: {
      business_id: owner.businessId, current_document_version: "test", document_url: "/legal/dpa",
      is_current_version_accepted: false, needs_reacceptance: false,
    } satisfies Schema<"DpaStatusView"> }));
    const url = `/b/${owner.businessId}/assistant/channels`;
    for (const [locale, words] of Object.entries({ en, es, fr, it, ru })) {
      await test.step(locale, async () => {
        await page.context().addCookies([{ name: "aw_locale", value: locale, url: WEB_URL }]);
        await page.goto(url);
        const phoneCard = page.getByRole("region", { name: words.channels.kinds.phone, exact: true });
        const rental = phoneCard.getByRole("region", { name: words.phoneNumbers.panel.rentedTitle });
        await expect(rental.getByText(words.phoneNumbers.panel.waitsForPublish)).toBeVisible();
        await expect(rental.getByRole("checkbox")).toBeVisible();
        await expect(rental.getByRole("button", { name: words.tunnelLaunch.launch.readAgreement })).toBeVisible();
        await expect(rental.getByRole("button", { name: words.phoneNumbers.panel.publishToAnswer })).toBeVisible();
        await expect(phoneCard.getByText(words.channels.state.connected, { exact: true })).toBeHidden();
        // A shell can clip its children without increasing document.scrollWidth.
        // Check the actual line boxes, including the two lines of DPA consent.
        const clipped = await phoneCard.evaluate((card) => {
          const box = card.getBoundingClientRect();
          const left = Math.max(0, box.left) - 1;
          const right = Math.min(document.documentElement.clientWidth, box.right) + 1;
          const failures: string[] = [];
          const walker = document.createTreeWalker(card, NodeFilter.SHOW_TEXT);
          const range = document.createRange();
          for (let node = walker.nextNode(); node; node = walker.nextNode()) {
            if (!node.textContent?.trim() || node.parentElement?.closest("[aria-hidden=true], .sr-only")) continue;
            range.selectNodeContents(node);
            if (Array.from(range.getClientRects()).some((line) => line.width > 1 && (line.left < left || line.right > right))) {
              failures.push(node.textContent);
            }
          }
          return failures;
        });
        expect(clipped).toEqual([]);
        await expectNoSidewaysScroll(page);
      });
    }
    // A connected customer-owned line has no detailed rental status to replace the badge.
    line.rented_number = null;
    line.answer_action = null;
    await page.reload();
    const ownLine = page.getByRole("region", { name: ru.channels.kinds.phone, exact: true });
    await expect(ownLine.getByText(ru.channels.state.connected, { exact: true })).toBeVisible();
  });

  test("the owner sees the monthly price, confirms and the number is taken", async ({ page, owner }) => {
    let sent: unknown = null;
    await page.route("**/api/backend/v1/businesses/*/phone-line/offers*", (route) => route.fulfill({ json: AUSTIN }));
    await page.route("**/api/backend/v1/businesses/*/phone-line/number*", async (route) => {
      sent = route.request().postDataJSON();
      await route.fulfill({ status: 201, json: RENTED });
    });
    await page.goto(`/b/${owner.businessId}/assistant/channels`);

    const dialog = await openGetNumber(page);
    await dialog.getByLabel(phone.dialog.country).selectOption("US");
    await dialog.getByRole("button", { name: phone.dialog.search }).click();
    await expect(dialog.getByText("+1 512-555-0142")).toBeVisible();
    await expect(dialog.getByText(/a month for any of them/)).toBeVisible();
    await expectNoSidewaysScroll(page);

    await dialog.getByRole("button", { name: `Take +1 512-555-0142` }).click();
    await expect(dialog.getByText(/monthly price is .*12/)).toBeVisible();
    await expect(dialog.getByText(phone.confirm.channel, { exact: true })).toBeVisible();
    expect(phone.confirm.channel).toContain("the rental fee starts immediately");
    expect(phone.confirm.channel).toContain("free trial is included");
    expect(sent).toBeNull();
    await dialog.getByRole("button", { name: phone.confirm.take }).click();

    await expect(dialog).toBeHidden();
    // The owner can switch sections as soon as the number is theirs.
    const tabs = page.getByRole("navigation", { name: en.navigation.tabBar });
    const receipt = page.locator("[data-toast-viewport] > *").filter({ hasText: "512-555-0142" });
    await expect(receipt).toBeVisible();
    await expect(tabs).toBeInViewport();
    await expect.poll(async () => {
      const notice = await receipt.boundingBox();
      const bar = await tabs.boundingBox();
      return !!notice && !!bar && notice.y + notice.height <= bar.y;
    }).toBe(true);
    expect(sent).toEqual({
      phone_number: "+15125550142",
      number_type: "local",
      // The token of the offer the search gave: the server takes only that.
      offer_token: "1767225600.AAAAAAAAAAAAAAAAAAAAAA",
      monthly_price: { amount_minor: 1200, currency_code: "EUR" },
      locality: "Austin",
    });
  });
});

test("the tunnel's channels step offers a number for calls", async ({ page, newOwner }) => {
  await page.goto(`/b/${newOwner.businessId}/setup?step=channels`);
  await expect(page.getByRole("heading", { name: phone.tunnel.title })).toBeVisible();
  await expect(page.getByRole("button", { name: phone.panel.getNumber })).toBeVisible();
});
