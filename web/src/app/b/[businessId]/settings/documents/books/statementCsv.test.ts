import { expect, it } from "vitest";
import { readCsv, statementAmount, statementDate } from "./statementCsv";

it("preserves quoted separators, escaped quotes and newlines without shifting columns", () => {
  expect(readCsv('\uFEFFdate;note;amount\r\n2026-12-01;"a; ""b""\nc";-12,50\r\n', ";"))
    .toEqual([["date", "note", "amount"], ["2026-12-01", 'a; "b"\nc', "-12,50"]]);
  expect(readCsv('a;"unterminated', ";")).toBeNull();
  expect(readCsv('"a"x;1', ";")).toBeNull();
});

it("uses the date order selected for this statement and rejects impossible dates", () => {
  expect(statementDate("03/04/2026", "mdy")).toBe("2026-03-04");
  expect(statementDate("03/04/2026", "dmy")).toBe("2026-04-03");
  expect(statementDate("03/04/2026", "iso")).toBeNull();
  expect(statementDate("31/02/2026", "dmy")).toBeNull();
});

it("keeps signs and currency precision and rejects ambiguous or lossy amounts", () => {
  expect(statementAmount("-1.234,56", "EUR", ",")).toBe(-123456);
  expect(statementAmount("+1,234.500", "KWD", ".")).toBe(1234500);
  expect(statementAmount("1 234", "JPY", ".")).toBe(1234);
  for (const raw of ["1,23.45", "22/24", "2.555", "1.2.3", "9007199254740993"]) {
    expect(statementAmount(raw, "USD", ".")).toBeNull();
  }
});
