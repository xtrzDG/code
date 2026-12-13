import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import type { CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { business } from "../../_lib/settingsFixtures";
import { renderInLocale, textsIn } from "@/test/render";
import { StatementDialog } from "./StatementDialog";

const { t } = textsIn("en");
it("previews all pages, preserves signs and chosen kinds and only then posts the complete statement", async () => {
  const user = userEvent.setup();
  const submit = vi.fn().mockResolvedValue(true);
  const me = { user: { id: "owner", is_platform_admin: false } } as unknown as CurrentUserView;
  renderInLocale(<BusinessProvider business={business} me={me}><StatementDialog month="2026-01" currency="USD" busy={false} submit={submit} /></BusinessProvider>);
  const data = "date;description;amount;currency\n" + Array.from({ length: 6 }, (_, i) =>
    `2026-01-02;Entry ${i + 1};${i % 2 ? "3,50" : "-6,10"};USD`).join("\n");
  const file = Object.assign(new File([data], "sample.csv", { type: "text/csv" }), {
    arrayBuffer: async () => new TextEncoder().encode(data).buffer,
  });
  await user.upload(screen.getByLabelText(t("books.file")), file);
  const decimal = await screen.findByLabelText(t("books.decimal")) as HTMLSelectElement;
  expect(decimal.value).toBe(",");
  const options = decimal.closest("details")!;
  expect(options.open).toBe(false);
  await user.click(options.querySelector("summary")!);
  await user.selectOptions(decimal, ".");
  expect((screen.getByRole("button", { name: t("books.addRows") }) as HTMLButtonElement).disabled).toBe(true);
  await user.selectOptions(decimal, ",");
  await user.click(options.querySelector("summary")!);
  const preview = within(screen.getByRole("region", { name: t("books.preview") }));
  const firstKind = preview.getByLabelText(t("books.rowKind", { row: 2 }));
  expect(within(firstKind).queryByRole("option", { name: t("books.income") })).toBeNull();
  await user.selectOptions(firstKind, "refund");
  await user.click(preview.getByRole("button", { name: t("books.nextRows") }));
  const lastKind = preview.getByLabelText(t("books.rowKind", { row: 7 }));
  expect(within(lastKind).queryByRole("option", { name: t("books.expense") })).toBeNull();
  await user.selectOptions(lastKind, "transfer_in");
  await user.click(preview.getByRole("button", { name: t("books.previousRows") }));
  expect((preview.getByLabelText(t("books.rowKind", { row: 2 })) as HTMLSelectElement).value).toBe("refund");
  expect(submit).not.toHaveBeenCalled();
  await user.click(screen.getByRole("button", { name: t("books.addRows") }));
  const [command] = submit.mock.calls[0]!;
  expect(command.action).toBe("import");
  expect(command.rows).toHaveLength(6);
  expect(command.rows[0]).toMatchObject({ kind: "refund", amount_minor: 610, currency: "USD" });
  expect(command.rows[5]).toMatchObject({ kind: "transfer_in", amount_minor: 350, currency: "USD" });
});

it("requires the owner to disambiguate thousands from three decimal places", async () => {
  const user = userEvent.setup();
  const submit = vi.fn().mockResolvedValue(true);
  const me = { user: { id: "owner", is_platform_admin: false } } as unknown as CurrentUserView;
  renderInLocale(<BusinessProvider business={business} me={me}><StatementDialog month="2026-01" currency="KWD" busy={false} submit={submit} /></BusinessProvider>);
  const data = "date;description;amount;currency\n2026-01-02;Stock;-1,234;KWD";
  await user.upload(screen.getByLabelText(t("books.file")), Object.assign(new File([data], "one.csv", { type: "text/csv" }), {
    arrayBuffer: async () => new TextEncoder().encode(data).buffer,
  }));
  expect(await screen.findByText(t("books.confirmDecimal"))).toBeTruthy();
  const add = screen.getByRole("button", { name: t("books.addRows") }) as HTMLButtonElement;
  expect(add.disabled).toBe(true);
  const mark = screen.getByRole("combobox", { name: t("books.decimal") });
  await user.selectOptions(mark, ",");
  await user.click(add);
  expect(submit.mock.calls[0]![0].rows[0]).toMatchObject({ amount_minor: 1234, currency: "KWD" });
});
