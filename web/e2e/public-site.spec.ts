import type { Schema } from "../src/api/types";
import { rateSourceKey } from "../src/lib/publicSite/prices";
import { API_URL } from "./support/env";
import { expect, test } from "./support/fixtures";
import { en, es, fr, it, ru } from "./support/messages";

/**
 * The public site around the cabinet: every page in its language under its
 * own address (/en, /es/for/hotel, /it/privacy) with hreflang alternates for
 * the five languages,
 * structured data and a sitemap; the footer's links all open; the legal
 * texts say they are drafts; prices never show a raw conversion.
 */
const DICTIONARIES = { en, es, ru, fr, it } as const;
const LANGUAGES = ["en", "es", "ru", "fr", "it"] as const;

test.describe("the public site", () => {
  test("sends the root and a legal page without a language to the reader's", async ({ page }) => {
    await page.goto("/?country=GE");
    await expect(page).toHaveURL(/\/en\?country=GE$/);
    await expect(page.locator("html")).toHaveAttribute("lang", "en");

    await page.goto("/privacy");
    await expect(page).toHaveURL(/\/en\/privacy$/);
  });

  for (const locale of LANGUAGES) {
    test(`renders a niche page in ${locale} with its alternates and structured data`, async ({ page }) => {
      const t = DICTIONARIES[locale];
      await page.goto(`/${locale}/for/restaurant`);

      await expect(page.locator("html")).toHaveAttribute("lang", locale);
      await expect(page.getByText(t.nichePage.eyebrow)).toBeVisible();
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      await expect(page.locator('link[rel="canonical"]')).toHaveAttribute("href", new RegExp(`/${locale}/for/restaurant$`));
      for (const alternate of [...LANGUAGES, "x-default"]) {
        await expect(page.locator(`link[rel="alternate"][hreflang="${alternate}"]`)).toHaveCount(1);
      }
      const structured = await page.locator('script[type="application/ld+json"]').first().textContent();
      expect(JSON.parse(structured ?? "{}")).toMatchObject({ "@type": "Service", inLanguage: locale });
      // The calculator starts at this kind of business.
      await page.locator("#roi").scrollIntoViewIfNeeded();
      await expect(page.getByTestId("roi-calculator").getByLabel(t.roi.niche)).toHaveValue("restaurant");
    });
  }

  test("answers 404 for an unknown kind of business or language", async ({ request }) => {
    expect((await request.get("/en/for/spaceships")).status()).toBe(404);
    expect((await request.get("/de")).status()).toBe(404);
    expect((await request.get("/fr")).status()).toBe(200);
  });

  test("links every footer page to a page that opens", async ({ page, request }) => {
    await page.goto("/en");
    const footer = page.getByTestId("site-footer");
    const hrefs = await footer.locator("a[href^='/']").evaluateAll((links) => links.map((link) => link.getAttribute("href") ?? ""));
    const pages = [...new Set(hrefs.map((href) => href.split("#")[0] ?? "").filter((href) => href !== "" && href !== "/login"))];
    expect(pages).toEqual(expect.arrayContaining(["/en/terms", "/en/privacy", "/en/dpa", "/en/security", "/en/contact", "/en/for/restaurant"]));
    for (const path of pages) {
      const response = await request.get(path);
      expect(response.status(), path).toBe(200);
    }
  });

  test("shows the legal texts with a draft banner while they are not final", async ({ page }) => {
    await page.goto("/it/terms");
    await expect(page.getByTestId("legal-draft")).toContainText(it.legalPages.draftTitle);
    await expect(page.getByTestId("legal-text").getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute("content", /noindex/);

    await page.getByRole("link", { name: it.legalPages.nav.dpa }).first().click();
    await expect(page).toHaveURL(/\/it\/dpa$/);
    await expect(page.getByText(it.legalPages.dpaLead)).toBeVisible();

    await page.goto("/en/contact");
    await expect(page.getByTestId("contact-details").getByRole("heading", { level: 1, name: en.legalPages.contactTitle })).toBeVisible();
    await expect(page.getByRole("link", { name: en.legalPages.securityReportLink })).toHaveAttribute("href", "/.well-known/security.txt");
  });

  test("links the documents from the sign-in card", async ({ page }) => {
    await page.goto("/login");
    const links = page.getByTestId("login-legal-links");
    await links.getByRole("link", { name: en.legalPages.nav.privacy }).click();
    await expect(page).toHaveURL(/\/en\/privacy$/);
  });

  test("lists the public pages in the sitemap and points robots to it", async ({ request }) => {
    const sitemap = await (await request.get("/sitemap.xml")).text();
    for (const locale of LANGUAGES) {
      expect(sitemap).toContain(`/${locale}/for/restaurant`);
      expect(sitemap).toContain(`hreflang="${locale}"`);
    }
    expect(sitemap).toContain('hreflang="x-default"');
    // Drafts are not offered to search engines.
    expect(sitemap).not.toContain("/en/terms");
    const robots = await (await request.get("/robots.txt")).text();
    expect(robots).toMatch(/Sitemap: http.*\/sitemap\.xml/);
    expect(robots).toContain("Disallow: /b/");
  });

  test("prices a country with a regional price book in its own currency, euros beside it", async ({ page }) => {
    await page.goto("/en?country=US");
    const pricing = page.locator("#pricing");
    await pricing.scrollIntoViewIfNeeded();
    const tiers = [
      { name: "Small", price: "$159", euros: "€149", minutes: "780", chats: "1,000", location: "$149" },
      { name: "Medium", price: "$399", euros: "€369", minutes: "2,600", chats: "2,500", location: "$369" },
      { name: "Large", price: "$1,249", euros: "€1,149", minutes: "9,000", chats: "5,000", location: "$1,149" },
    ];
    await expect(pricing.getByTestId("plan-price")).toHaveCount(tiers.length);
    await expect(pricing.getByText(en.billing.plans.sharedFeatures, { exact: true })).toBeVisible();
    for (const tier of tiers) {
      const card = pricing.getByRole("listitem").filter({ has: page.getByRole("heading", { name: tier.name, exact: true }) });
      await expect(card.getByTestId("plan-price")).toHaveText(tier.price);
      await expect(card.getByTestId("plan-price-euros")).toContainText(tier.euros);
      for (const feature of [
        en.billing.plans.voiceMinutes.replace("{count}", tier.minutes),
        en.billing.plans.dialogs.replace("{count}", tier.chats),
        en.billing.plans.overage.replace("{price}", "$0.35"),
        en.billing.plans.setupFee.replace("{price}", "$69"),
        en.billing.plans.additionalLocation.replace("{price}", tier.location),
        en.billing.plans.trial.other.replace("{count}", "14"),
      ]) {
        await expect(card.getByText(feature, { exact: true })).toBeVisible();
      }
      const channels = card.getByText(en.billing.plans.webChat, { exact: false });
      for (const channel of ["phone", "whatsapp", "telegram", "instagram", "messenger"] as const) {
        await expect(channels).toContainText(en.channels.kinds[channel]);
      }
      await expect(channels).toContainText(en.billing.plans.webChat);
      const start = card.getByRole("link", { name: en.landing.pricing.startSetup, exact: true });
      await expect(start).toHaveAccessibleDescription(tier.name);
      await expect(start).toHaveAttribute("href", "/create");
      expect((await start.boundingBox())?.height ?? 0).toBeGreaterThanOrEqual(44);
      // The quota list contains the channel names once, without a second catalog blurb.
      expect((await card.innerText()).split(en.channels.kinds.whatsapp)).toHaveLength(2);
      // Only annual totals and the explicit extra-minute rate use cents in the USD book.
      const text = await card.innerText();
      expect(text).not.toContain("≈");
      const cents = text.split("\n").filter((line) => /\$[\d,]+\.\d{2}/.test(line));
      expect(cents).toHaveLength(2);
      expect(cents).toEqual(expect.arrayContaining([
        expect.stringMatching(/a year, \d+% less$/),
        en.billing.plans.overage.replace("{price}", "$0.35"),
      ]));
    }
  });

  test("prices a country without a price book in euros first, any conversion rounded", async ({ page, request }) => {
    await page.goto("/en?country=JP");
    const pricing = page.locator("#pricing");
    await pricing.scrollIntoViewIfNeeded();
    await expect(pricing.getByTestId("plan-price").first()).toHaveText(/^€\d+$/);
    // A yen estimate exists only once the worker has stored the ECB's rate.
    const response = await request.get(`${API_URL}/v1/catalog/plans?country_code=JP&language=en`);
    const { exchange_rate: rate } = (await response.json()) as Schema<"PlanQuoteList">;
    if (rate) {
      await expect(pricing.getByTestId("plan-price-converted").first()).toContainText(/≈ ¥[\d,]+(?!\.)/);
      await expect(pricing.getByTestId("pricing-notes")).toContainText(en.publicPricing.rateSources[rateSourceKey(rate)]);
    } else {
      await expect(pricing.getByTestId("plan-price-converted")).toHaveCount(0);
    }
    expect(await pricing.innerText()).not.toMatch(/¥[\d,]+\.\d{2}/);
  });

  test("switches a public page to another language at its own address", async ({ page }) => {
    await page.goto("/en/for/hotel");
    await page.getByRole("combobox", { name: en.language.label }).selectOption("it");
    await expect(page).toHaveURL(/\/it\/for\/hotel$/);
    await expect(page.locator("html")).toHaveAttribute("lang", "it");
    await expect(page.getByText(it.nichePage.eyebrow)).toBeVisible();
  });
});
