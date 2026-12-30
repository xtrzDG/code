import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { ok } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";

import { DpaReader } from "./DpaReader";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn(), PATCH: vi.fn(), PUT: vi.fn(), DELETE: vi.fn() } }));

/** GET /v1/legal/dpa/{version}: the French courtesy translation, or the English text. */
function serveDpa(): void {
  vi.mocked(api.GET).mockImplementation((async (_path: string, init: { params: { query: { language: string } } }) => {
    const language = init.params.query.language === "fr" ? "fr" : "en";
    return ok({
      version: "2026-10-06",
      language,
      available_languages: ["en", "fr"],
      title: language === "fr" ? "Accord de traitement" : "Data Processing Agreement",
      text: language === "fr" ? "# Accord\n\nTexte traduit." : "# DPA\n\nThe binding text.",
    });
  }) as unknown as typeof api.GET);
}

beforeEach(() => {
  vi.mocked(api.GET).mockReset();
  serveDpa();
});

describe("the DPA reader", () => {
  it("says a translation is only for reading, and switches to the English text owners accept", async () => {
    const { t } = textsIn("fr");
    renderInLocale(<DpaReader open version="2026-10-06" canConfirm={false} onClose={() => {}} onConfirm={() => {}} />, {
      locale: "fr",
    });

    const notice = await screen.findByTestId("legal-courtesy-translation");
    expect(notice.textContent).toContain(t("legalPages.document.translation.text"));
    await userEvent.click(within(notice).getByRole("button", { name: t("legalPages.document.translation.showEnglish") }));

    await waitFor(() => expect(screen.queryByTestId("legal-courtesy-translation")).toBeNull());
    expect(await screen.findByText("The binding text.")).toBeTruthy();
    expect(vi.mocked(api.GET)).toHaveBeenLastCalledWith("/v1/legal/dpa/{version}", {
      params: { path: { version: "2026-10-06" }, query: { language: "en" } },
    });
    expect(screen.getByRole("button", { name: t("legalPages.document.translation.showTranslation") })).toBeTruthy();
  });

  it("shows no notice over the English text", async () => {
    renderInLocale(<DpaReader open version="2026-10-06" canConfirm={false} onClose={() => {}} onConfirm={() => {}} />);

    expect(await screen.findByText("The binding text.")).toBeTruthy();
    expect(screen.queryByTestId("legal-courtesy-translation")).toBeNull();
  });
});
