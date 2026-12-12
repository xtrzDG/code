import { readFile } from "node:fs/promises";
import { expect, type Page } from "@playwright/test";
import { en } from "./messages";

const words = en.books;
const csv = Buffer.from("date;description;amount;currency;reference\n2025-12-08;Transit ticket;-7,75;USD;ref-test-5\n2025-12-09;Supplier rebate;+2,00;USD;ref-test-6");
const docCurrency = en.documents.currency;

export async function cashBookJourney(page: Page) {
  await page.getByRole("navigation", { name: words.workspace }).getByRole("link", { name: words.title }).click();
  await expect(page.getByRole("heading", { name: words.title })).toBeVisible();
  await page.getByLabel(words.period).fill("2025-12");
  await page.getByRole("button", { name: words.add }).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByLabel(words.date).fill("2025-12-07");
  await dialog.getByLabel(words.amount, { exact: true }).fill("15");
  await dialog.getByLabel(docCurrency).fill("USD");
  await dialog.getByLabel(words.description).fill("Cash sale");
  await dialog.getByRole("button", { name: words.save }).click();
  const entries = page.getByRole("region", { name: words.entries, exact: true });
  await expect(entries.getByText("Cash sale")).toBeVisible();
  for (let importNumber = 0; importNumber < 2; importNumber++) {
    await page.getByRole("button", { name: words.importCsv }).click();
    await dialog.getByLabel(words.file).setInputFiles({ name: "synthetic.csv", mimeType: "text/csv", buffer: csv });
    await expect(dialog.getByLabel(words.decimal)).toHaveValue(",");
    await expect(dialog.getByLabel(words.decimal)).toBeHidden();
    const preview = dialog.getByRole("region", { name: words.preview });
    await expect(preview).toContainText("-$7.75");
    await preview.getByLabel(words.rowKind.replace("{row}", "2")).selectOption("transfer_out");
    await preview.getByLabel(words.rowKind.replace("{row}", "3")).selectOption("reimbursement");
    await dialog.getByRole("button", { name: words.addRows }).click();
    await expect(page.getByRole("status").filter({ hasText: words.duplicates.replace("{count}", String(importNumber * 2)) })).toBeVisible();
  }
  await expect(entries.getByText("Transit ticket")).toHaveCount(1);
  await expect(entries.getByText("Supplier rebate")).toHaveCount(1);
  await expect(entries).toContainText(words.transfer_out);
  await expect(entries).toContainText(words.reimbursement);
  const end = page.getByRole("region", { name: words.monthEnd });
  await end.getByRole("button", { name: words.balances }).click();
  await dialog.getByLabel(docCurrency).fill("USD");
  await dialog.getByLabel(words.opening).fill("100");
  await dialog.getByLabel(words.ending).fill("109.25");
  await dialog.getByRole("button", { name: words.save }).click();
  await end.getByRole("button", { name: words.close }).click();
  await dialog.getByRole("button", { name: words.close, exact: true }).click();
  await expect(page.getByRole("button", { name: words.add })).toHaveCount(0);
  const fileEvent = page.waitForEvent("download");
  await page.getByRole("button", { name: words.download }).click();
  const file = await fileEvent;
  expect(file.suggestedFilename()).toBe("cash-book-2025-12.zip");
  expect((await readFile((await file.path())!)).includes(Buffer.from("reconciliation.csv"))).toBe(true);
  await end.getByRole("button", { name: words.reopen }).click();
  await dialog.getByRole("button", { name: words.reopen, exact: true }).click();
  await expect(page.getByRole("button", { name: words.add })).toBeVisible();
}
