import { describe, expect, it } from "vitest";

import { publicPageRests, sitemapEntries } from "./sitemap";

describe("sitemap", () => {
  it("lists the home and the niches, and the legal pages only once they are final", () => {
    expect(publicPageRests(["restaurant", "hotel"], false)).toEqual(["", "/for/restaurant", "/for/hotel"]);
    expect(publicPageRests([], true)).toEqual(["", "/terms", "/privacy", "/cookies", "/dpa", "/security", "/accessibility", "/contact"]);
    expect(sitemapEntries("https://app.example.com", publicPageRests([], true)).map((entry) => entry.url)).toEqual(
      expect.arrayContaining([
        "https://app.example.com/en/cookies",
        "https://app.example.com/es/cookies",
        "https://app.example.com/ru/cookies",
        "https://app.example.com/fr/cookies",
        "https://app.example.com/it/cookies",
        "https://app.example.com/en/accessibility",
        "https://app.example.com/it/accessibility",
      ]),
    );
  });

  it("gives every page in every language with the others as alternates", () => {
    const entries = sitemapEntries("https://app.example.com/", ["", "/for/hotel"]);

    expect(entries.map((entry) => entry.url)).toEqual([
      "https://app.example.com/en",
      "https://app.example.com/es",
      "https://app.example.com/ru",
      "https://app.example.com/fr",
      "https://app.example.com/it",
      "https://app.example.com/en/for/hotel",
      "https://app.example.com/es/for/hotel",
      "https://app.example.com/ru/for/hotel",
      "https://app.example.com/fr/for/hotel",
      "https://app.example.com/it/for/hotel",
    ]);
    const hotel = {
      en: "https://app.example.com/en/for/hotel",
      es: "https://app.example.com/es/for/hotel",
      ru: "https://app.example.com/ru/for/hotel",
      fr: "https://app.example.com/fr/for/hotel",
      it: "https://app.example.com/it/for/hotel",
      "x-default": "https://app.example.com/en/for/hotel",
    };
    for (const entry of entries.slice(5)) {
      expect(entry.alternates.languages).toEqual(hotel);
    }
    expect(entries[2]?.alternates.languages["x-default"]).toBe("https://app.example.com/");
    expect(entries[0]?.priority).toBe(1);
    expect(entries[5]?.priority).toBe(0.8);
  });
});
