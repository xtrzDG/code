import { expect, it } from "vitest";
import { expenseBreakdown, possibleMatches, previousMonth, type Entry, type Source } from "./bookModel";
import { classifiedRows, guessColumns, previewRows, statementKinds, statementRowKey, suggestLayout } from "./statementRows";

const defaults = { currency: "USD", month: "2026-01", decimal: "," as const, order: "dmy" as const, split: false };
const headers = ["date", "description", "amount", "currency", "reference"];
const line = ["05/01/2026", "Tienda", "-12,35", "eur", "bank-1"];
const mapping = guessColumns(headers);
it("previews signs, spelling, evidence and repeats without dropping legitimate same-day purchases", () => {
  const result = previewRows([headers, line, line], mapping, defaults);
  expect(result).toEqual({ error: null, repeated: 1, rows: [0, 1].map(() => ({
    kind: "expense", date: "2026-01-05", description: "Tienda", amount_minor: 1235, currency: "EUR", reference: "bank-1",
  })) });
});
it("supports separate debits and credits and a chosen default currency", () => {
  const cols = ["date", "description", "debit", "credit"];
  const result = previewRows([cols, ["2026-01-02", "Purchase", "12,01", ""], ["2026-01-06", "Sale", "0", "9"]], guessColumns(cols), { ...defaults, split: true });
  expect(result.rows.map((r) => [r.kind, r.currency, r.amount_minor])).toEqual([["expense", "USD", 1201], ["income", "USD", 900]]);
  expect(previewRows([cols, ["2026-01-02", "Both", "5", "8"]], guessColumns(cols), { ...defaults, split: true }).error).toBe(2);
});
it("refuses wrong months, unsupported currencies, conflicting mappings, unsafe amounts and partial files", () => {
  expect(previewRows([headers, line, ["2026-02-01", ...line.slice(1)]], mapping, defaults).error).toBe(3);
  expect(previewRows([headers, line], { ...mapping, amount: 0 }, defaults).error).toBe("mapping");
  expect(previewRows([headers, line.slice(0, 3)], mapping, defaults).error).toBe(2);
  for (const value of ["XXX", "XTS", "FAKE", ""]) {
    expect(previewRows([headers, [line[0]!, line[1]!, line[2]!, value, ""]], mapping, defaults).error).toBe(2);
  }
  expect(previewRows([headers, ["2026-01-20", "test", "10000000000,00", "USD", ""]], mapping, defaults).error).toBe(2);
  expect(previewRows([headers, ...Array.from({ length: 501 }, () => line)], mapping, defaults).error).toBe("mapping");
});
const item: Entry = { id: "a", date: "2026-01-05", amount_minor: 150, currency: "EUR", kind: "expense", description: "test", source: "manual", category: "fees", voided: false };
it("groups expenses net of supplier refunds by their own currencies and excludes transfers and voids", () => {
  expect(expenseBreakdown([item, { ...item, kind: "reimbursement", amount_minor: 40 }, { ...item, kind: "refund" },
    { ...item, kind: "transfer_out" }, { ...item, voided: true }, { ...item, category: null, currency: "USD" }]))
    .toEqual([["EUR", [["fees", 110]]], ["USD", [["uncategorized", 150]]]]);
});
it("matches only unlinked active expenses of exactly the same currency and amount", () => {
  const doc: Source = { document_id: "doc", kind: "invoice", date: "2026-01-05", vendor: null, category: null, due_date: null, entry_id: null,
    currency: "EUR", amount_minor: 150, overdue: false };
  expect(possibleMatches(doc, [item, { ...item, document_id: "other" }, { ...item, voided: true }, { ...item, kind: "income" }, { ...item, currency: "USD" }, { ...item, amount_minor: 151 }])).toEqual([item]);
  expect(previousMonth("2026-01")).toBe("2025-12");
  expect(previousMonth("2026-12")).toBe("2026-11");
});


it("retains the signed bank amount for refunds and transfers, including on replay and after remapping", () => {
  const result = previewRows([headers, line, [line[0]!, "Refund", "8,00", "EUR", "ref-2"]], mapping, defaults);
  const [debit, credit] = result.rows;
  expect(statementKinds(debit!)).toEqual(["expense", "refund", "transfer_out"]);
  expect(statementKinds(credit!)).toEqual(["income", "reimbursement", "transfer_in"]);
  const choices = { [statementRowKey(debit!, 0)]: "transfer_out", [statementRowKey(credit!, 1)]: "reimbursement" } as const;
  const first = classifiedRows(result.rows, choices);
  expect(first.map((r) => [r.kind, r.amount_minor])).toEqual([["transfer_out", 1235], ["reimbursement", 800]]);
  expect(classifiedRows(result.rows, choices)).toEqual(first);
  expect(classifiedRows(result.rows, { [statementRowKey(debit!, 0)]: "income" })).toEqual(result.rows);
  expect(classifiedRows([{ ...debit!, kind: "income" }], choices)[0]?.kind).toBe("income");
});

it("only folds the import settings for a successfully parsed file with an explicit currency", () => {
  const layout = (value: string, code: string) => suggestLayout(
    [headers, ["2026-01-02", "Coffee", value, code, "bank-A"]], "2026-01", "USD",
  );
  expect(layout("7,80", "EUR")).toEqual({ split: false, decimal: ",", expanded: false });
  expect(layout("1,234", "KWD")).toEqual({ split: false, decimal: "", expanded: true });
  expect(layout("1,234.55", "CAD")).toEqual({ split: false, decimal: ".", expanded: false });
  expect(layout("12", "JPY")).toEqual({ split: false, decimal: ".", expanded: false });
  expect(layout("invalid", "CAD").expanded).toBe(true);
  const debit = [["date", "description", "debit", "credit"], ["2026-01-01", "Meter", "2.50", ""]];
  expect(suggestLayout(debit, "2026-01", "USD")).toEqual({ decimal: ".", split: true, expanded: true });
});
