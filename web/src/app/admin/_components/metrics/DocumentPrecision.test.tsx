import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";
import { api } from "@/api/client";
import { queryCache } from "@/api/queryCache";
import { answerGet, ok } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";
import { DocumentPrecision } from "./DocumentPrecision";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn() } }));
const { t } = textsIn("en");
beforeEach(() => { queryCache.clear(); vi.resetAllMocks(); });

it("shows the target and explicitly unknown precision until independent audit fields exist", async () => {
  answerGet(() => ok({ correct_fields: 0, audited_fields: 0, accepted_documents: 47, precision: null, target: 0.99 }));
  renderInLocale(<DocumentPrecision />);
  expect(api.GET).not.toHaveBeenCalled();
  await userEvent.setup().click(screen.getByText(t("documents.precision")));
  expect(await screen.findByText(t("documents.noEvidence"))).toBeTruthy();
  expect(screen.getByText(t("documents.target", { target: "99%", documents: "47" }))).toBeTruthy();
});

it("discloses both correct fields and the full audited sample", async () => {
  answerGet(() => ok({ correct_fields: 19, audited_fields: 20, accepted_documents: 50, precision: 0.95, target: 0.99 }));
  renderInLocale(<DocumentPrecision />);
  await userEvent.setup().click(screen.getByText(t("documents.precision")));
  expect(await screen.findByText(t("documents.measuredPrecision", { precision: "95%", correct: "19", audited: "20" }))).toBeTruthy();
});
