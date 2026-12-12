import { API_URL } from "./support/env";
import { expect, test } from "./support/fixtures";
import { en } from "./support/messages";

const copy = en.publicPricing.volume;

for (const width of [390, 1440]) {
  test.describe(`custom volume at ${width} px`, () => {
    test.use({ viewport: { width, height: width === 390 ? 844 : 900 } });

    test("the public US quote updates locally and refers large accounts to support", async ({ page }) => {
      await page.goto("/en?country=US");
      const calculator = page.locator("#pricing details").filter({ hasText: copy.title });
      await calculator.locator("summary").click();
      const result = calculator.getByRole("status");
      await expect(result).toContainText("$119 per month");
      await expect(result).toContainText("$0.23 per extra minute");
      await calculator.getByRole("button", { name: copy.direct }).click();
      const minutes = calculator.getByLabel(copy.minutes);
      await expect(minutes).toHaveValue("450");
      await minutes.fill("18001");
      await expect(calculator.getByRole("link", { name: copy.contact })).toHaveAttribute("href", "/en/contact");
      await expect(result).not.toContainText("$");
      await minutes.fill("1");
      await expect(result).toContainText("$49 per month");
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    });

    test("a monthly custom trial persists its quoted monthly price, overage rate and both limits", async ({ page, request, owner }) => {
      await page.goto(`/b/${owner.businessId}/settings/billing`);
      const calculator = page.locator("#billing-plans details").filter({ hasText: copy.title });
      await calculator.locator("summary").click();
      const estimate = calculator.getByRole("status");
      await expect(estimate).toContainText("€110.67");
      await expect(estimate).toContainText("€0.22 per extra minute");
      await calculator.getByRole("button", { name: en.billing.plans.startTrial }).click();
      const dialog = page.getByRole("dialog");
      await expect(dialog).toContainText(copy.name);
      await expect(dialog).toContainText("€110.67");
      await dialog.getByRole("button", { name: en.billing.dialogs.trialConfirm }).click();
      await expect(page.getByText(en.billing.status.trialing, { exact: true })).toBeVisible();
      await page.reload();
      await expect(page.getByText(copy.name, { exact: true })).toBeVisible();
      const response = await request.get(`${API_URL}/v1/businesses/${owner.businessId}/billing`, {
        headers: { authorization: `Bearer ${owner.token}` },
      });
      expect(response.ok()).toBe(true);
      expect(await response.json()).toMatchObject({
        subscription: {
          billing_period: "monthly",
          custom_volume: {
            minutes: 450, dialogs: 300, expected_price: { amount_minor: 11067, currency_code: "EUR" },
            expected_overage_minor: 22,
          },
        },
        usage: { included_voice_minutes: 450, included_dialogs: 300 },
      });
    });
  });
}
