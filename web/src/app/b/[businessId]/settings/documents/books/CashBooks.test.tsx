import { fireEvent, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";
import { api } from "@/api/client";
import { queryCache } from "@/api/queryCache";
import type { CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { answerGet, failure, ok } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";
import { business } from "../../_lib/settingsFixtures";
import { DocumentsScreen } from "../DocumentsScreen";
import { previousMonth, type Book } from "./bookModel";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));
const { t } = textsIn("en");
const owner = { user: { id: "owner", is_platform_admin: false } } as unknown as CurrentUserView;
const book: Book = {
  month: "2026-01", revision: 7, closed: false, stale: false, entries: [], documents: [], history: [], skipped_duplicates: 0,
  totals: [{ currency: "USD", income_minor: 2000, expense_minor: 500, net_minor: 1500, movement_minor: 400,
    opening_minor: 10000, closing_minor: 10400, unpaid_minor: 300, difference_minor: 0 }],
};
function setup(data: Book = book, prior?: Book, enabled = true) {
  answerGet((path, request) => path.endsWith("/availability") ? ok({ enabled })
    : ok(request.params?.path?.month === "2025-12" && prior ? prior : { ...data, month: request.params?.path?.month }));
  renderInLocale(<div dir="rtl"><BusinessProvider business={{ ...business, currency_code: "USD" }} me={owner}><DocumentsScreen showBooks /></BusinessProvider></div>);
}
beforeEach(() => { queryCache.clear(); vi.resetAllMocks(); });
it("keeps the ledger behind the documents feature flag", async () => {
  setup(book, undefined, false);
  expect(await screen.findByText(t("documents.unavailable"))).toBeTruthy();
  expect(api.GET).toHaveBeenCalledTimes(1);
  expect(api.GET).toHaveBeenCalledWith(expect.stringMatching(/\/availability$/), expect.anything());
});
it("reads a balance from net movement, not from income, and shows retention and revision conflict", async () => {
  const user = userEvent.setup();
  setup({ ...book, purge_after: 1798761600000000 });
  const usd = await screen.findByRole("region", { name: "USD" });
  expect(within(usd).getByText("$104.00")).toBeTruthy();
  expect(within(usd).getByText("$15.00")).toBeTruthy();
  expect(screen.getByText(/download the accountant’s zip before/i)).toBeTruthy();
  expect(screen.getByText(/each original document/i)).toBeTruthy();
  await user.click(screen.getByRole("button", { name: t("books.add") }));
  const dialog = within(screen.getByRole("dialog"));
  const month = (screen.getByLabelText(t("books.period")) as HTMLInputElement).value;
  fireEvent.change(dialog.getByLabelText(t("books.date")), { target: { value: month + "-01" } });
  await user.type(dialog.getByLabelText(t("books.amount")), "12.50");
  await user.type(dialog.getByLabelText(t("books.description")), "Desk");
  vi.mocked(api.POST).mockImplementation(() => failure(409, { error: "conflict" }) as never);
  await user.click(dialog.getByRole("button", { name: t("books.save") }));
  expect(await dialog.findByRole("alert")).toBeTruthy();
  expect(dialog.getByDisplayValue("Desk")).toBeTruthy();
  expect(api.POST).toHaveBeenCalledWith(expect.stringContaining("/documents/books/"), expect.objectContaining({
    body: expect.objectContaining({ expected_revision: 7, action: "add", rows: [expect.objectContaining({ amount_minor: 1250, kind: "income", currency: "USD", date: month + "-01" })] }),
  }));
});
it("requires an explicit payment date for a confirmed document", async () => {
  const user = userEvent.setup();
  const source = { document_id: "doc", kind: "invoice" as const, date: "2026-01-05", vendor: "Studio", currency: "USD", amount_minor: 1250, category: null, due_date: null, entry_id: null, overdue: false };
  setup({ ...book, documents: [source] });
  await user.click(await screen.findByRole("button", { name: t("books.record") }));
  const dialog = within(screen.getByRole("dialog"));
  expect((dialog.getByLabelText(t("books.date")) as HTMLInputElement).value).toBe("");
  expect((dialog.getByRole("button", { name: t("books.record") }) as HTMLButtonElement).disabled).toBe(true);
});
it("offers reopening, keeps closed outflows read-only and prevents exporting a stale close", async () => {
  setup({ ...book, closed: true, stale: true });
  expect(await screen.findByRole("button", { name: t("books.reopen") })).toBeTruthy();
  expect(screen.queryByRole("button", { name: t("books.add") })).toBeNull();
  expect((screen.getByRole("button", { name: t("books.download") }) as HTMLButtonElement).disabled).toBe(true);
});
it("offers the previous closing balance only for the matching currency, and keeps the entered amount editable", async () => {
  const user = userEvent.setup();
  setup({ ...book, totals: [] }, { ...book, closed: true });
  await screen.findByRole("button", { name: t("books.balances") });
  fireEvent.change(screen.getByLabelText(t("books.period")), { target: { value: "2026-01" } });
  await user.click(await screen.findByRole("button", { name: t("books.balances") }));
  const dialog = within(screen.getByRole("dialog"));
  await user.click(await dialog.findByRole("button", { name: t("books.fromLastMonth", { amount: "$104.00", month: previousMonth("2026-01") }) }));
  const field = dialog.getByLabelText(t("books.opening")) as HTMLInputElement;
  expect(field.value).toBe("104");
  await user.clear(field); await user.type(field, "90");
  expect(field.value).toBe("90");
  expect(dialog.queryByRole("button", { name: /104.00/ })).toBeNull();
});

it("requires removing a stale link before recording a corrected receipt again", async () => {
  const source = { document_id: "doc", kind: "receipt" as const, date: "2026-01-05", vendor: "Studio", currency: "USD", amount_minor: 1500, category: null, due_date: null, entry_id: null, overdue: false };
  const entry = { id: "entry", date: source.date, kind: "expense" as const, description: "Studio", currency: "USD", amount_minor: 1000, category: null, document_id: source.document_id, source: "document" as const, voided: false };
  setup({ ...book, stale: true, entries: [entry], documents: [source] });
  const sources = within(await screen.findByRole("region", { name: t("books.sources") }));
  expect(sources.queryByRole("button", { name: t("books.record") })).toBeNull();
  expect(sources.queryByRole("button", { name: t("books.match") })).toBeNull();
  expect(sources.getByRole("button", { name: t("books.unmatch") })).toBeTruthy();
});
