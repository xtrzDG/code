/**
 * The placeholder guard: Spanish, Russian and French started as copies of
 * the English texts (same files, same keys as Italian), and translators
 * replace them. This test fails while any of their texts is still
 * byte-identical to English, except the few that stay English in every
 * language (sameAsEnglish.ts), and while a Russian counted text lacks the
 * plural forms Russian needs ("1 запись", "3 записи", "5 записей").
 *
 *     cd web && npx vitest run src/i18n/placeholderTexts.test.ts
 *
 * The translations are in; it keeps a new or changed text from being left
 * in English.
 */

import { describe, expect, it } from "vitest";

import { DICTIONARIES } from "./messages";
import { en } from "./messages/en";
import { PLACEHOLDER_LOCALES, SAME_BY_KEY, SAME_BY_VALUE, hasNoWords, mayStayEnglish } from "./sameAsEnglish";
import { lookupMessage, type MessageTree } from "./translate";

const PLURAL_CATEGORIES = new Set(["zero", "one", "two", "few", "many", "other"]);

const isPluralForms = (value: MessageTree): boolean => Object.keys(value).every((key) => PLURAL_CATEGORIES.has(key));

function leaves(tree: MessageTree, prefix = ""): [string, string][] {
  return Object.entries(tree).flatMap(([key, value]): [string, string][] =>
    typeof value === "string" ? [[`${prefix}${key}`, value]] : value ? leaves(value, `${prefix}${key}.`) : [],
  );
}

function pluralPaths(tree: MessageTree, prefix = ""): [string, MessageTree][] {
  return Object.entries(tree).flatMap(([key, value]): [string, MessageTree][] => {
    if (!value || typeof value === "string") {
      return [];
    }
    return isPluralForms(value) ? [[`${prefix}${key}`, value]] : pluralPaths(value, `${prefix}${key}.`);
  });
}

/** The English text a path translates: the same path, or for a plural form English lacks, English's `other`. */
function englishOf(path: string): string | undefined {
  const text = lookupMessage(en as unknown as MessageTree, path);
  if (typeof text === "string") {
    return text;
  }
  const other = lookupMessage(en as unknown as MessageTree, path.replace(/\.(zero|one|two|few|many)$/, ".other"));
  return typeof other === "string" ? other : undefined;
}

function untranslated(locale: (typeof PLACEHOLDER_LOCALES)[number]): string[] {
  return leaves(DICTIONARIES[locale])
    .filter(([path, text]) => englishOf(path) === text && !mayStayEnglish(locale, path, text))
    .map(([path]) => path);
}

describe("the placeholder guard", () => {
  it.each(PLACEHOLDER_LOCALES)("finds no English placeholder left in %s", (locale) => {
    const left = untranslated(locale);
    const total = leaves(DICTIONARIES[locale]).length;
    expect(left.length, `${left.length} of ${total} ${locale} texts are still English, e.g.:\n${left.slice(0, 40).join("\n")}`).toBe(0);
  });

  it("gives every Russian counted text the forms one, few, many and other", () => {
    const lacking = pluralPaths(DICTIONARIES.ru)
      .filter(([, forms]) => !["one", "few", "many", "other"].every((category) => typeof forms[category] === "string"))
      .map(([path]) => path);
    expect(lacking.length, `${lacking.length} Russian plural texts lack forms, e.g.:\n${lacking.slice(0, 40).join("\n")}`).toBe(0);
  });
});

describe("the allowlist of texts that stay English", () => {
  it("names only English texts the dictionaries have, and nothing a rule already lets through", () => {
    const englishTexts = new Set(leaves(en as unknown as MessageTree).map(([, text]) => text));
    const unknown = Object.keys(SAME_BY_VALUE).filter((text) => !englishTexts.has(text) || hasNoWords(text));
    expect(unknown).toEqual([]);
    for (const locale of PLACEHOLDER_LOCALES) {
      const stale = SAME_BY_KEY[locale].filter((path) => typeof lookupMessage(en as unknown as MessageTree, path) !== "string");
      expect(stale, locale).toEqual([]);
    }
  });

  it("lets through texts without words, and brand names, but not ordinary words", () => {
    expect(mayStayEnglish("es", "a", "{count}")).toBe(true);
    expect(mayStayEnglish("ru", "a", "{name} · {date}")).toBe(true);
    expect(mayStayEnglish("fr", "a", "WhatsApp")).toBe(true);
    expect(mayStayEnglish("fr", "a", "Save")).toBe(false);
    expect(mayStayEnglish("ru", "a", "{count} min")).toBe(false);
  });
});
