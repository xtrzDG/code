import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";
import { api } from "@/api/client";
import type { CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { failure, ok } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";
import { business } from "../_lib/settingsFixtures";
import type { OwnerDocument } from "./documentFields";
import { DocumentQuestion } from "./DocumentQuestion";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));
const base: OwnerDocument = { id: "accdoc_example", kind: "invoice", state: "needs_one_answer", fields: { currency: "USD" }, media_type: "image/png",
  created_at: 1, updated_at: 2, include_in_spend: false, can_retry: false, can_undo: false,
  question: { field: "total", options: [{ key: "a", value: "142.30" }, { key: "b", value: "142.80" }], has_crop: false } };
const me = { user: { id: "user_owner", is_platform_admin: false } } as unknown as CurrentUserView;
function show(doc = base) {
  const saved = vi.fn(), stale = vi.fn();
  renderInLocale(<BusinessProvider business={business} me={me}><DocumentQuestion id={business.id} doc={doc} saved={saved} stale={stale} /></BusinessProvider>);
  return { saved, stale };
}
beforeEach(() => vi.resetAllMocks());

it("renders only the disputed value and posts its opaque key against the visible revision", async () => {
  const accepted = { ...base, state: "reviewed", question: null };
  vi.mocked(api.POST).mockImplementation((() => ok(accepted)) as never);
  const { saved } = show();
  expect(screen.queryByRole("textbox")).toBeNull();
  await userEvent.setup().click(screen.getByRole("button", { name: "$142.80" }));
  expect(api.POST).toHaveBeenCalledWith("/v1/businesses/{business_id}/documents/{document_id}/answer", {
    params: { path: { business_id: business.id, document_id: base.id } }, body: { choice: "b", expected_updated_at: 2 },
  });
  expect(saved).toHaveBeenCalledWith(accepted);
});

it("keeps a refused choice out of the local totals and refreshes stale evidence", async () => {
  vi.mocked(api.POST).mockImplementation((() => failure(409, { error: "conflict", message: "Updated" })) as never);
  const { saved, stale } = show();
  await userEvent.setup().click(screen.getByRole("button", { name: "$142.30" }));
  expect(saved).not.toHaveBeenCalled();
  expect(stale).toHaveBeenCalledOnce();
});

it("lets the owner compare two tenant-scoped originals for a possible duplicate", () => {
  const { t } = textsIn("en");
  show({ ...base, duplicate_of: "accdoc_earlier", question: { field: "duplicate", has_crop: false,
    options: [{ key: "same", value: "same_document" }, { key: "different", value: "separate_documents" }] } });
  expect(screen.getByRole("button", { name: t("documents.sameDocument") })).toBeTruthy();
  expect(screen.getByRole("button", { name: t("documents.previousOriginal") })).toBeTruthy();
});

it.each([
  { currency: "USD", key: "first", value: "12.34", amount: 1234, label: "$12.34", foreign: "$1,200.00" },
  { currency: "JPY", key: "second", value: "1200", amount: 1200, label: "¥1,200", foreign: "¥12" },
])("confirms the displayed amount only in the selected $currency", async ({ currency, key, value, amount, label, foreign }) => {
  const doc: OwnerDocument = {
    ...base, fields: { currency }, question: { field: "total", options: [{ key, value }], has_crop: false },
  };
  const accepted = { ...doc, state: "reviewed", fields: { currency, amount_minor: amount }, question: null };
  vi.mocked(api.POST).mockImplementation((() => ok(accepted)) as never);
  const { saved } = show(doc);
  expect(screen.queryByRole("button", { name: foreign })).toBeNull();
  await userEvent.setup().click(screen.getByRole("button", { name: label }));
  expect(api.POST).toHaveBeenCalledWith("/v1/businesses/{business_id}/documents/{document_id}/answer", {
    params: { path: { business_id: business.id, document_id: doc.id } }, body: { choice: key, expected_updated_at: doc.updated_at },
  });
  expect(saved).toHaveBeenCalledWith(accepted);
});
