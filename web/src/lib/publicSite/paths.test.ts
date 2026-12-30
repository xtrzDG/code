import { describe, expect, it } from "vitest";

import {
  LEGAL_PAGES,
  isLegalPage,
  languageAlternates,
  legalPath,
  localeHomePath,
  localizedRedirectPath,
  nichePath,
  pathLocale,
  switchPathLocale,
} from "./paths";

describe("public site paths", () => {
  it("puts every public page under its language", () => {
    expect(localeHomePath("it")).toBe("/it");
    expect(nichePath("it", "beauty_salon")).toBe("/it/for/beauty_salon");
    expect(nichePath("en", "a b")).toBe("/en/for/a%20b");
    expect(legalPath("en", "privacy")).toBe("/en/privacy");
    expect(LEGAL_PAGES).toEqual(["terms", "privacy", "cookies", "dpa", "security", "accessibility", "contact"]);
    expect(legalPath("it", "accessibility")).toBe("/it/accessibility");
    expect(isLegalPage("dpa")).toBe(true);
    expect(isLegalPage("refunds")).toBe(false);
  });

  it("reads the language of a path and swaps it", () => {
    expect(pathLocale("/it/for/hotel")).toBe("it");
    expect(pathLocale("/en")).toBe("en");
    expect(pathLocale("/login")).toBeNull();
    expect(pathLocale("/")).toBeNull();
    expect(pathLocale("/es/for/hotel")).toBe("es");
    expect(pathLocale("/ru/privacy")).toBe("ru");
    expect(pathLocale("/fr")).toBe("fr");
    // A language the site does not have is not a public path.
    expect(pathLocale("/de/for/hotel")).toBeNull();
    expect(pathLocale("/ka")).toBeNull();
    expect(switchPathLocale("/ru/for/hotel", "fr")).toBe("/fr/for/hotel");
    expect(switchPathLocale("/es/privacy", "ru")).toBe("/ru/privacy");
    expect(switchPathLocale("/it/for/hotel", "en")).toBe("/en/for/hotel");
    expect(switchPathLocale("/en", "it")).toBe("/it");
    expect(switchPathLocale("/businesses", "it")).toBe("/businesses");
  });

  it("sends a legal page without a language to the reader's", () => {
    expect(localizedRedirectPath("/privacy", "it")).toBe("/it/privacy");
    expect(localizedRedirectPath("/terms/", "it")).toBe("/it/terms");
    expect(localizedRedirectPath("/cookies", "it")).toBe("/it/cookies");
    expect(localizedRedirectPath("/accessibility", "en")).toBe("/en/accessibility");
    expect(localizedRedirectPath("/accessibility/", "it")).toBe("/it/accessibility");
    expect(localizedRedirectPath("/privacy", "es")).toBe("/es/privacy");
    expect(localizedRedirectPath("/dpa", "ru")).toBe("/ru/dpa");
    expect(localizedRedirectPath("/terms", "fr")).toBe("/fr/terms");
    expect(localizedRedirectPath("/login", "en")).toBeNull();
    expect(localizedRedirectPath("/", "en")).toBeNull();
  });

  it("links every language of a page with an x-default", () => {
    expect(languageAlternates("")).toEqual({ en: "/en", es: "/es", ru: "/ru", fr: "/fr", it: "/it", "x-default": "/" });
    expect(languageAlternates("/for/hotel")).toEqual({
      en: "/en/for/hotel",
      es: "/es/for/hotel",
      ru: "/ru/for/hotel",
      fr: "/fr/for/hotel",
      it: "/it/for/hotel",
      "x-default": "/en/for/hotel",
    });
    expect(Object.keys(languageAlternates("/privacy"))).toEqual(["en", "es", "ru", "fr", "it", "x-default"]);
  });
});
