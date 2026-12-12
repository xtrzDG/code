import { expect, test } from "./support/fixtures";
import { en, es, fr, ru } from "./support/messages";

/**
 * The public site in the languages added after Italian: the home page and a
 * legal page render in Spanish, Russian and French at their own address,
 * a translated legal text says that the English one binds (with a link to
 * it), the bare root follows the browser's language, and every page lists
 * the five languages and x-default as alternates.
 */
const TRANSLATED = { es, ru, fr } as const;
const LANGUAGES = ["en", "es", "ru", "fr", "it"] as const;

test.describe("the public site in Spanish, Russian and French", () => {
  for (const locale of ["es", "ru", "fr"] as const) {
    const t = TRANSLATED[locale];

    test(`renders the home page and a legal page in ${locale}`, async ({ page }) => {
      await page.goto(`/${locale}`);
      await expect(page.locator("html")).toHaveAttribute("lang", locale);
      await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
      await expect(page.getByRole("heading", { level: 1, name: t.landing.hero.title })).toBeVisible();

      await page.goto(`/${locale}/privacy`);
      await expect(page.locator("html")).toHaveAttribute("lang", locale);
      const notice = page.getByTestId("legal-courtesy-translation");
      await expect(notice).toContainText(t.legalPages.document.translation.title);
      await expect(notice).toContainText(t.legalPages.document.translation.text);
      // The translated text itself, not the English one with a note.
      await expect(page.getByTestId("legal-text").getByRole("heading", { level: 1 })).toHaveAttribute("lang", locale);
      await notice.getByRole("link", { name: t.legalPages.document.translation.englishLink }).click();
      await expect(page).toHaveURL(/\/en\/privacy$/);
      await expect(page.locator("html")).toHaveAttribute("lang", "en");
    });

    test(`sends the bare root to ${locale} when the browser asks for it`, async ({ browser }) => {
      const context = await browser.newContext({
        locale,
        extraHTTPHeaders: { "Accept-Language": `${locale};q=1, en;q=0.5` },
      });
      const page = await context.newPage();
      await page.goto("/");
      await expect(page).toHaveURL(new RegExp(`/${locale}$`));
      await expect(page.locator("html")).toHaveAttribute("lang", locale);
      await expect(page.getByRole("heading", { level: 1, name: t.landing.hero.title })).toBeVisible();
      await context.close();
    });
  }

  test("shows no courtesy-translation note on an English legal page", async ({ page }) => {
    await page.goto("/en/privacy");
    await expect(page.getByTestId("legal-text").getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.getByTestId("legal-courtesy-translation")).toHaveCount(0);
    await expect(page.getByText(en.legalPages.document.translation.title)).toHaveCount(0);
  });

  test("links the five languages and x-default from the home page", async ({ page }) => {
    await page.goto("/ru");
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute("href", /\/ru$/);
    for (const locale of LANGUAGES) {
      await expect(page.locator(`link[rel="alternate"][hreflang="${locale}"]`)).toHaveAttribute(
        "href",
        new RegExp(`/${locale}$`),
      );
    }
    await expect(page.locator('link[rel="alternate"][hreflang="x-default"]')).toHaveCount(1);
  });
});
