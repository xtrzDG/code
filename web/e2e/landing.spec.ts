import { expect, test } from "./support/fixtures";
import { en, it } from "./support/messages";

test.describe("the public landing page", () => {
  test("shows the product and the prices of a chosen country", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1, name: en.landing.hero.title })).toBeVisible();
    // Dark is the default theme, rendered by the server.
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");

    const pricing = page.locator("#pricing");
    // International by default: everyone first sees the US prices in dollars.
    await expect(pricing.getByLabel(en.landing.pricing.country)).toHaveValue("US");
    await expect(pricing.getByText(/\$159/).first()).toBeVisible();

    await pricing.getByLabel(en.landing.pricing.country).selectOption("GE");
    await expect(page).toHaveURL(/[?&]country=GE\b/);
    // Georgia pays in lari; the plan's own price in euros is beside it.
    await expect(pricing.getByText(/GEL|₾/).first()).toBeVisible();
    await expect(pricing.getByText(en.landing.pricing.inEuros.replace("{price}", "")).first()).toBeVisible();

    // The main button starts "Create an AI assistant", after signing in.
    await page.getByRole("link", { name: en.landing.hero.primary }).first().click();
    await expect(page).toHaveURL(/\/login\?next=%2Fcreate$/);
  });

  test.describe("when the browser speaks another language", () => {
    test.use({ locale: "it" });

    test("still shows the US prices, never guesses a country, and keeps the visitor's choice", async ({ page }) => {
      await page.goto("/it");
      const pricing = page.locator("#pricing");
      const country = pricing.getByRole("combobox", { name: it.landing.pricing.country });
      await expect(country).toHaveValue("US");
      await expect(pricing.getByText(it.landing.pricing.chooseCountry)).toHaveCount(0);

      await country.selectOption("CH");
      await expect(page).toHaveURL(/[?&]country=CH\b/);
      await expect(country).toHaveValue("CH");
      await page.getByRole("combobox", { name: it.language.label }).selectOption("en");
      await expect(page).toHaveURL(/\/en\?country=CH\b/);
      await expect(pricing.getByRole("combobox", { name: en.landing.pricing.country })).toHaveValue("CH");
    });
  });

  test("keeps the theme and the language the visitor picks", async ({ page }) => {
    await page.goto("/");
    const themes = page.getByRole("group", { name: en.theme.label });
    // Each theme is an icon in a label with the theme's name as its tooltip.
    await themes.getByTitle(en.theme.light).click();
    await expect(themes.getByRole("radio", { name: en.theme.light })).toBeChecked();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "light");

    await page.getByRole("combobox", { name: en.language.label }).selectOption("it");
    await expect(page.locator("html")).toHaveAttribute("lang", "it");
    await expect(page.getByRole("heading", { level: 1, name: it.landing.hero.title })).toBeVisible();

    // Both choices are cookies, so the server renders them after a reload.
    await page.reload();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
    await expect(page.locator("html")).toHaveAttribute("lang", "it");
    await page.getByRole("group", { name: it.theme.label }).getByTitle(it.theme.system).click();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "system");
  });

  test("sends a signed-in user to their businesses, or into the tunnel without one", async ({ page, account }) => {
    expect(account.token).toBeTruthy();
    await page.goto("/");
    await expect(page).toHaveURL(/\/create$/);
  });
});
