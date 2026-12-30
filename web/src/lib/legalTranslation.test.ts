import { describe, expect, it } from "vitest";

import { BINDING_LEGAL_LANGUAGE, isCourtesyTranslation } from "./legalTranslation";

describe("legal translations", () => {
  it("binds the English text and calls every other language a courtesy translation", () => {
    expect(BINDING_LEGAL_LANGUAGE).toBe("en");
    expect(isCourtesyTranslation("en")).toBe(false);
    expect(isCourtesyTranslation("en-GB")).toBe(false);
    for (const language of ["es", "es-419", "ru", "fr", "fr-CA", "it", "IT_ch"]) {
      expect(isCourtesyTranslation(language), language).toBe(true);
    }
    expect(isCourtesyTranslation("")).toBe(false);
  });
});
