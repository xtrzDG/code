import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CABINET_LANGUAGES } from "@/i18n/config";
import { textsIn } from "@/test/render";

import { OperatorCard, OperatorNotice } from "./OperatorNotice";

/** The operator line as the business profile's review compares it with the registry, word for word. */
const ENGLISH_NOTICE =
  "Assistant Workshop is operated by Individual Entrepreneur DANILA GONCHAROV (Georgia), ID 306581605. " +
  "Legal address: 1st Police Dead-end No. 5, 2nd Floor, No. 4a, Tbilisi, Georgia. " +
  "Contact: danila@assistantworkshop.com";

/** The text as a reader sees it: runs of white space as one space. */
function normalized(text: string | null): string {
  return (text ?? "").replace(/\s+/g, " ").trim();
}

describe("OperatorNotice", () => {
  it("names the operator in English exactly as registered, the e-mail a link", () => {
    render(<OperatorNotice t={textsIn("en").t} />);

    expect(normalized(screen.getByTestId("operator-notice").textContent)).toBe(ENGLISH_NOTICE);
    expect(screen.getByRole("link", { name: "danila@assistantworkshop.com" }).getAttribute("href")).toBe(
      "mailto:danila@assistantworkshop.com",
    );
  });

  it.each(CABINET_LANGUAGES)("keeps the registry's details untranslated in %s", (locale) => {
    render(<OperatorNotice t={textsIn(locale).t} />);

    const text = screen.getByTestId("operator-notice").textContent ?? "";
    for (const detail of ["DANILA GONCHAROV", "306581605", "1st Police Dead-end No. 5, 2nd Floor, No. 4a, Tbilisi, Georgia"]) {
      expect(text).toContain(detail);
    }
  });

  it("heads the card at the top of the Terms and the Privacy Policy", () => {
    render(<OperatorCard t={textsIn("en").t} />);

    expect(screen.getByRole("region", { name: "Service operator" }).textContent).toContain("DANILA GONCHAROV");
  });

  // The Stripe account belongs to the operator as an individual resident in Italy.
  const ITALY: Record<string, string> = {
    en: "Italy",
    es: "Italia",
    ru: "Итали",
    fr: "Italie",
    it: "Italia",
  };

  it.each(CABINET_LANGUAGES)("says in %s who Stripe payers contract with", (locale) => {
    render(<OperatorCard t={textsIn(locale).t} />);

    const text = screen.getByTestId("operator-stripe-payers").textContent ?? "";
    expect(text).toContain("DANILA GONCHAROV");
    expect(text).toContain("Stripe");
    expect(text).toContain(ITALY[locale]);
    expect(text).not.toContain("sole proprietor");
  });
});
