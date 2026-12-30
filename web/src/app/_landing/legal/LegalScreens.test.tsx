import { screen, within } from "@testing-library/react";
import type { ReactNode } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { Locale } from "@/i18n/config";
import { renderInLocale, textsIn } from "@/test/render";

import { DpaScreen, LegalDocumentScreen } from "./LegalScreens";
import { loadDpaText, loadLegalOverview, loadLegalText, type LegalOverview, type LegalText } from "./legalData";

const pageLocale = vi.hoisted(() => ({ current: "en" as Locale }));

vi.mock("@/i18n/server", async () => {
  const { textsIn: texts } = await import("@/test/render");
  return { getI18n: vi.fn(async () => texts(pageLocale.current)) };
});
vi.mock("./legalData", () => ({ loadLegalOverview: vi.fn(), loadLegalText: vi.fn(), loadDpaText: vi.fn() }));
vi.mock("../LandingHeader", () => ({ LandingHeader: () => null }));
vi.mock("../LandingFooter", () => ({ LandingFooter: () => null }));
vi.mock("next/link", () => ({
  default: ({ href, children, ...rest }: { href: string; children: ReactNode }) => (
    <a href={href} {...rest}>
      {children}
    </a>
  ),
}));

/** A privacy policy as GET /v1/legal/privacy serves it in `language`. */
function privacy(language: string): LegalText {
  return {
    kind: "privacy",
    version: "2026-10-05",
    language,
    available_languages: ["en", language],
    title: `Privacy (${language})`,
    text: `# Privacy (${language})\n\nThe text.`,
    has_placeholders: false,
    is_draft: false,
    upcoming_version: null,
  } as LegalText;
}

async function renderPrivacy(locale: Locale, served: string): Promise<void> {
  pageLocale.current = locale;
  vi.mocked(loadLegalText).mockResolvedValue(privacy(served));
  renderInLocale(await LegalDocumentScreen({ locale, kind: "privacy" }), { locale });
}

beforeEach(() => {
  vi.mocked(loadLegalOverview).mockResolvedValue({ is_draft: false, dpa_version: "2026-10-06" } as LegalOverview);
});

describe("a translated legal page", () => {
  it.each(["es", "ru", "fr", "it"] as const)("says in %s that the English text binds, and links it", async (locale) => {
    await renderPrivacy(locale, locale);
    const { t } = textsIn(locale);

    const notice = screen.getByTestId("legal-courtesy-translation");
    expect(notice.textContent).toContain(t("legalPages.document.translation.title"));
    expect(notice.textContent).toContain(t("legalPages.document.translation.text"));
    const link = within(notice).getByRole("link", { name: t("legalPages.document.translation.englishLink") });
    expect(link.getAttribute("href")).toBe("/en/privacy");
    // The note comes before the text itself.
    const article = screen.getByTestId("legal-text");
    expect(article.firstElementChild).toBe(notice);
  });

  it("has its notice texts in every language's own words", () => {
    const english = textsIn("en").t("legalPages.document.translation.text");
    for (const locale of ["es", "ru", "fr", "it"] as const) {
      expect(textsIn(locale).t("legalPages.document.translation.text"), locale).not.toBe(english);
    }
  });

  it("shows no notice on an English page, nor where the English text stands in for a missing translation", async () => {
    await renderPrivacy("en", "en");
    expect(screen.queryByTestId("legal-courtesy-translation")).toBeNull();
  });

  it("says the text is in English when the version has no translation", async () => {
    await renderPrivacy("fr", "en");
    expect(screen.queryByTestId("legal-courtesy-translation")).toBeNull();
    expect(screen.getByTestId("legal-text").textContent).toMatch(/english|anglais/i);
  });

  it("links the English agreement from a translated DPA", async () => {
    pageLocale.current = "ru";
    vi.mocked(loadDpaText).mockResolvedValue({
      version: "2026-10-06",
      language: "ru",
      available_languages: ["en", "ru"],
      title: "DPA",
      text: "# DPA\n\nText.",
    } as Awaited<ReturnType<typeof loadDpaText>>);
    renderInLocale(await DpaScreen({ locale: "ru" }), { locale: "ru" });

    const notice = screen.getByTestId("legal-courtesy-translation");
    expect(within(notice).getByRole("link").getAttribute("href")).toBe("/en/dpa");
    expect(loadDpaText).toHaveBeenCalledWith("2026-10-06", "ru");
  });
});
