import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, it, vi } from "vitest";
import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { queryCache } from "@/api/queryCache";
import type { CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { answerGet, ok, pending } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";
import { business } from "../_lib/settingsFixtures";
import type { OwnerDocument } from "./documentFields";
import { DocumentsScreen } from "./DocumentsScreen";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn(), PUT: vi.fn() } }));
const { t } = textsIn("en");
const me = { user: { id: "user_owner", is_platform_admin: false } } as unknown as CurrentUserView;
const automatic: OwnerDocument = { id: "accdoc_one", kind: "invoice", media_type: "application/pdf", state: "auto_accepted",
  can_retry: false, can_undo: true, include_in_spend: true, fields: { vendor: "First supplier", document_date: "2026-12-12", currency: "EUR", amount_minor: 1234 }, created_at: 1, updated_at: 2 };
const exception: OwnerDocument = { ...automatic, id: "accdoc_two", state: "needs_one_answer", can_undo: false,
  fields: { vendor: "Other supplier", currency: "EUR" }, question: { field: "total", has_crop: false,
    options: [{ key: "one", value: "4.00" }, { key: "two", value: "5.00" }] } };

function open(items: OwnerDocument[], enabled = true, forwarding: string | null = null) {
  answerGet((path) => {
    if (path.endsWith("/availability")) return ok({ enabled });
    if (path.endsWith("/weekly")) return ok({ processed: 2, verified: 1, questions: 1, unreadable: 0 });
    if (path.endsWith("/settings")) return ok({ strict: true, strict_until: 1234, forwarding_email: forwarding });
    if (path.includes("/months/")) return ok({ month: "2026-12", spend: [], included: 0, excluded: 0 });
    if (path.endsWith("/documents")) return ok({ items, next_cursor: null });
    return pending();
  });
  renderInLocale(<BusinessProvider business={business} me={me}><DocumentsScreen /></BusinessProvider>);
}
beforeEach(() => { queryCache.clear(); vi.resetAllMocks(); });

it("puts exceptions first and files accepted money without asking the owner to review it", async () => {
  open([automatic, exception]);
  const problems = await screen.findByRole("heading", { name: t("documents.exceptions") });
  const filed = screen.getByRole("heading", { name: t("documents.list") });
  expect(problems.compareDocumentPosition(filed) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(within(problems.closest("section")!).getByText("Other supplier")).toBeTruthy();
  const row = within(filed.closest("section")!).getByRole("listitem");
  expect(within(row).getByText("First supplier")).toBeTruthy();
  expect(within(row).getByText("€12.34")).toBeTruthy();
  expect(within(row).getByRole("button", { name: t("documents.undo") })).toBeTruthy();
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(screen.queryByRole("link", { name: /@/ })).toBeNull();
});

it("shows a forwarding address only when the server has enabled receiving email", async () => {
  open([], true, "files@example.test");
  expect((await screen.findByRole("link", { name: "files@example.test" })).getAttribute("href")).toBe("mailto:files@example.test");
  await userEvent.setup().click(screen.getByText(t("documents.autoSettings")));
  expect((screen.getByRole("checkbox", { name: t("documents.strict") }) as HTMLInputElement).checked).toBe(true);
});

it("does not load tenant records while documents are unavailable", async () => {
  open([], false);
  expect(await screen.findByText(t("documents.unavailable"))).toBeTruthy();
  expect(screen.getByRole("heading", { level: 1, name: t("books.accountant") })).toBeTruthy();
  expect(api.GET).toHaveBeenCalledTimes(1);
  expect(screen.queryByRole("button", { name: t("documents.upload") })).toBeNull();
});

it("keeps the workspace closed for staff even if the owner previously loaded its availability", async () => {
  queryCache.setData(queryKeys.documents.availability(business.id), { enabled: true });
  renderInLocale(<BusinessProvider business={{ ...business, viewer_role: "staff" }} me={me}><DocumentsScreen /></BusinessProvider>);
  expect(await screen.findByText(t("documents.unavailable"))).toBeTruthy();
  expect(api.GET).not.toHaveBeenCalled();
  expect(screen.queryByRole("button", { name: t("documents.upload") })).toBeNull();
});

it("announces successive decisions once, without stacking notifications over document controls", async () => {
  const rows = [automatic];
  const user = userEvent.setup();
  const undone: OwnerDocument = { ...exception, id: automatic.id, updated_at: 3 };
  const confirmed: OwnerDocument = { ...undone, question: null, state: "reviewed", updated_at: 4 };
  vi.mocked(api.POST).mockImplementation(((path: string) => {
    rows[0] = path.endsWith("/undo") ? undone : confirmed;
    return ok(rows[0]);
  }) as never);
  open(rows);
  await user.click(await screen.findByRole("button", { name: t("documents.undo") }));
  const announcement = await screen.findByRole("status");
  expect(announcement.textContent).toBe(t("documents.states.needs_one_answer"));
  await user.click(await screen.findByRole("button", { name: /5[.,]00/ }));
  expect(announcement.textContent).toBe(t("documents.states.reviewed"));
  expect(announcement.textContent).not.toContain(t("documents.states.needs_one_answer"));
  expect(screen.queryByRole("button", { name: t("common.close") })).toBeNull();
});

it("retries a service outage from the stored original without asking for another photo", async () => {
  const user = userEvent.setup();
  const rows: OwnerDocument[] = [{ ...automatic, state: "extraction_unavailable", fields: {}, can_undo: false, can_retry: true }];
  vi.mocked(api.POST).mockImplementation((() => {
    rows[0] = { ...automatic, updated_at: 3 };
    return ok(rows[0]);
  }) as never);
  open(rows);
  expect(await screen.findByText(t("documents.serviceUnavailable"))).not.toBeNull();
  expect(screen.queryByText(t("documents.failed"))).toBeNull();
  await user.click(screen.getByRole("button", { name: t("documents.retry") }));
  expect(api.POST).toHaveBeenCalledTimes(1);
  expect(api.POST).toHaveBeenCalledWith("/v1/businesses/{business_id}/documents/{document_id}/retry", {
    params: { path: { business_id: business.id, document_id: automatic.id } }, body: { expected_updated_at: 2 },
  });
  expect(await screen.findByText("First supplier")).not.toBeNull();
  expect(screen.queryByText(t("documents.serviceUnavailable"))).toBeNull();
});

it("keeps another original open when a one-tap answer finishes in the background", async () => {
  const user = userEvent.setup();
  const rows = [automatic, exception];
  let release!: () => void;
  const delay = new Promise<void>((resolve) => { release = resolve; });
  vi.mocked(api.POST).mockImplementation((async () => {
    await delay;
    rows[1] = { ...exception, state: "reviewed", question: null, updated_at: 4 };
    return ok(rows[1]);
  }) as never);
  open(rows);
  await user.click(await screen.findByRole("button", { name: /5[.,]00/ }));
  const other = screen.getByText("First supplier").closest("li")!;
  await user.click(within(other).getByRole("button", { name: t("documents.more") }));
  const dialog = await screen.findByRole("dialog", { name: t("documents.more") });
  const original = within(dialog).getByRole("button", { name: t("documents.original") });
  release();
  await screen.findByText(t("documents.states.reviewed"), { selector: "li *" });
  const visible = screen.getByRole("dialog", { name: t("documents.more") });
  expect(within(visible).getByRole("button", { name: t("documents.original") })).toBe(original);
});
