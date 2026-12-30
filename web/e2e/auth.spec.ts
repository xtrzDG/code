import type { Page } from "@playwright/test";

import { uniqueEmail } from "./support/api";
import { expect, test } from "./support/fixtures";
import { apiLogSize, waitForLoginCode } from "./support/login-codes";
import { en } from "./support/messages";

/** Eight random digits for a fresh German mobile number (+49 151 …). */
function randomMobileDigits(): string {
  return String(Math.floor(Math.random() * 1e8)).padStart(8, "0");
}

/** The phone/e-mail switch is a pair of visually hidden radios inside their labels. */
async function chooseEmail(page: Page): Promise<void> {
  await page.getByRole("group", { name: en.auth.methodLabel }).getByText(en.auth.methodEmail, { exact: true }).click();
  await expect(page.getByRole("radio", { name: en.auth.methodEmail })).toBeChecked();
}

test("phone sign-in has full-size targets from the first tap", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/login");
  await expect(page.getByLabel(en.auth.phone)).toBeVisible();
  const targets = page.locator("select:visible, input[type=tel]:visible, input[type=email]:visible, label:visible:has(> input[type=radio]), button:visible");
  for (const method of ["phone", "email"]) {
    if (method === "email") await chooseEmail(page);
    const small = await targets.evaluateAll((items) => items.filter((item) => {
      const { height, width } = item.getBoundingClientRect();
      return height < 44 || width < 44;
    }).map((item) => item.tagName + " " + item.textContent?.slice(0, 24)));
    expect(small).toEqual([]);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  }
});

test.describe("sign-in", () => {
  test("by phone with a German number", async ({ page }) => {
    const digits = randomMobileDigits();
    await page.goto("/businesses");
    // Signed-out visitors land on the sign-in page.
    await expect(page).toHaveURL(/\/login(\?|$)/);

    await page.getByLabel(en.auth.country).selectOption("DE");
    await expect(page.getByText(en.auth.phoneHint.replace("{code}", "49"))).toBeVisible();
    await page.getByLabel(en.auth.phone).fill(`0151 ${digits}`);
    const since = apiLogSize();
    await page.getByRole("button", { name: en.auth.sendCode }).click();

    await expect(page.getByRole("heading", { name: en.auth.codeTitle })).toBeVisible();
    await expect(page.getByText(/\+49/)).toBeVisible();
    const code = await waitForLoginCode({ since });
    await page.getByLabel(en.auth.code, { exact: true }).fill(code);

    // A new account starts in "Create an AI assistant".
    await expect(page).toHaveURL(/\/create$/);
    await expect(page.getByRole("heading", { level: 1, name: en.tunnelBusiness.first.title })).toBeVisible();
  });

  test("by e-mail", async ({ page }) => {
    const email = uniqueEmail();
    await page.goto("/login");
    await chooseEmail(page);
    await page.getByRole("textbox", { name: en.auth.email, exact: true }).fill(email);
    const since = apiLogSize();
    await page.getByRole("button", { name: en.auth.sendCode }).click();

    await expect(page.getByRole("heading", { name: en.auth.codeTitle })).toBeVisible();
    const code = await waitForLoginCode({ since });
    await page.getByLabel(en.auth.code, { exact: true }).fill(code);

    await expect(page).toHaveURL(/\/create$/);
    await expect(page.getByRole("heading", { level: 1, name: en.tunnelBusiness.first.title })).toBeVisible();
  });

  test("refuses a wrong code and accepts the right one", async ({ page, consoleErrors }) => {
    // The browser reports the refused verification request itself.
    consoleErrors.allow(/Failed to load resource: the server responded with a status of 4\d\d/);
    const email = uniqueEmail();
    await page.goto("/login");
    await chooseEmail(page);
    await page.getByRole("textbox", { name: en.auth.email, exact: true }).fill(email);
    const since = apiLogSize();
    await page.getByRole("button", { name: en.auth.sendCode }).click();
    const code = await waitForLoginCode({ since });
    const wrong = code === "000000" ? "111111" : "000000";

    await page.getByLabel(en.auth.code, { exact: true }).fill(wrong);
    await expect(page.getByText(en.auth.errors.wrongCode)).toBeVisible();
    await page.getByLabel(en.auth.code, { exact: true }).fill(code);
    await expect(page).toHaveURL(/\/create$/);
  });
});

test.describe("the first private service answer", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, locale: "en-US", timezoneId: "America/Chicago" });

  test("a new owner hears the stored price in three screens and eight actions", async ({ page }) => {
    const email = `owner-${Date.now()}@apricot-studio.example`;
    await page.goto("/login");
    await chooseEmail(page);
    await page.getByRole("textbox", { name: en.auth.email, exact: true }).fill(email);
    const since = apiLogSize();
    await page.getByRole("button", { name: en.auth.sendCode }).click();
    await page.getByLabel(en.auth.code, { exact: true }).fill(await waitForLoginCode({ since }));
    await expect(page.getByRole("heading", { name: en.tunnelBusiness.first.title })).toBeVisible();
    const controls = page.locator("main form :is(input, select, button):visible");
    await expect(page.locator("main form select")).toHaveCount(2);
    for (const control of await controls.all()) {
      const bounds = await control.boundingBox();
      expect(bounds?.height ?? 0).toBeGreaterThanOrEqual(44);
      expect(bounds?.width ?? 0).toBeGreaterThanOrEqual(44);
    }
    const service = "Apricot studio haircut";
    await page.getByLabel(en.tunnelBusiness.business.kindTitle).selectOption("beauty_salon");
    await page.getByLabel(en.tunnelBusiness.first.service).fill(service);
    await page.getByLabel(en.tunnelOffer.offer.price.replace("{currency}", "USD")).fill("47.25");
    const preview = page.waitForResponse((response) => response.request().method() === "POST" && new URL(response.url()).pathname.endsWith("/test-chat"));
    await page.getByRole("button", { name: en.tunnelBusiness.first.try }).click();
    const answered = await preview;
    expect(answered.ok()).toBe(true);
    const businessPath = new URL(answered.url()).pathname.replace(/\/test-chat$/, "");
    const business = await (await page.request.get(businessPath)).json();
    expect(business.name).toBe("Apricot Studio");
    expect(business.timezone).toBe("America/Chicago");
    expect(business.published_assistant_version_id).toBeNull();
    const channels = await (await page.request.get(businessPath + "/channels")).json() as { kind: string; status: string }[];
    expect(channels.filter((channel) => channel.kind !== "owner_test" && channel.status === "connected")).toEqual([]);
    const setup = await (await page.request.get(businessPath + "/setup")).json();
    expect(setup.is_live).toBe(false);
    expect(setup.trial_ends_at).toBeNull();
    const knowledge = await (await page.request.get(businessPath + "/knowledge")).json();
    expect(knowledge.items).toMatchObject([{ kind: "service", title: service, price_minor: 4725, currency_code: "USD" }]);
    const { text } = await answered.json() as { text: string };
    expect(text).toMatch(/47[.,]25/);
    expect(text).toMatch(/USD|\$/);
    expect(text).toContain("AI assistant");
    expect(text).toContain("Test reply");
    const chat = page.getByRole("log", { name: en.tunnelLaunch.try.chatLabel });
    await expect(chat.getByText(text, { exact: true })).toBeVisible();
    await expect(chat.getByText(en.tunnelBusiness.first.question.replace("{service}", service), { exact: true })).toBeVisible();
    await expect(page.getByRole("heading", { name: en.tunnelBusiness.first.title })).toBeVisible();
    await expect(page.getByLabel(en.tunnelBusiness.first.service)).toHaveCount(0);
    const heading = page.getByRole("heading", { level: 1 });
    await expect(heading).toBeInViewport({ ratio: 1 });
    await expect(chat.getByText(text, { exact: true })).toBeInViewport({ ratio: 1 });
    const finish = page.getByRole("link", { name: en.tunnelBusiness.first.checklist });
    expect((await finish.boundingBox())?.height).toBeGreaterThanOrEqual(44);
    await expect(page.getByRole("button", { name: en.tunnelBusiness.first.call })).toHaveCount(0);
    expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBe(0);
    await page.reload();
    await expect(chat.getByText(text, { exact: true })).toBeVisible();
    await page.getByRole("link", { name: en.tunnelBusiness.first.checklist }).click();
    const guide = page.locator("#setup-guide");
    await expect(guide.getByRole("heading", { name: en.setupGuide.titleSetup })).toBeVisible();
    await guide.getByText(en.tunnelBusiness.first.details).click();
    await expect(guide.getByRole("link", { name: en.profileEdit.sections.place.title, exact: true })).toBeVisible();
    await expect(guide.getByRole("link", { name: en.profileEdit.sections.hours.title, exact: true })).toBeVisible();
    await expect(guide.getByRole("link", { name: en.profileEdit.sections.business.title, exact: true })).toBeVisible();
    await expect(guide.getByRole("link", { name: en.tunnelTeam.channels.title, exact: true })).toBeVisible();
  });
});

test("the phone-verified restaurant owner can request a call about their menu item", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel(en.auth.country).selectOption("DE");
  await page.getByLabel(en.auth.phone).fill(`0151 ${randomMobileDigits()}`);
  const since = apiLogSize();
  await page.getByRole("button", { name: en.auth.sendCode }).click();
  await page.getByLabel(en.auth.code, { exact: true }).fill(await waitForLoginCode({ since }));
  await page.getByLabel(en.tunnelBusiness.business.kindTitle).selectOption("restaurant");
  await page.getByLabel(en.tunnelBusiness.first.service).fill("Lemon soup");
  await page.getByLabel(en.tunnelOffer.offer.price.replace("{currency}", "EUR")).fill("14.50");
  await page.getByRole("button", { name: en.tunnelBusiness.first.try }).click();
  await expect(page.getByRole("log", { name: en.tunnelLaunch.try.chatLabel })).toContainText(/14[.,]50/);
  await page.getByRole("button", { name: en.tunnelBusiness.first.call, exact: true }).click();
  await expect(page.getByRole("status").filter({ hasText: en.tunnelBusiness.first.calling })).toBeVisible();
  await page.reload();
  await expect(page.getByRole("button", { name: en.tunnelBusiness.first.call, exact: true })).toHaveCount(0);
  await expect(page.getByText(en.tunnelBusiness.first.calling, { exact: true })).toBeVisible();
});
