import { describe, expect, it } from "vitest";

import { localNowIn } from "@/app/b/[businessId]/bookings/_lib/bookingList";
import { bookingFixture as baseBooking } from "@/app/b/[businessId]/bookings/_lib/bookingFixtures";
import type { BookingView } from "@/components/insights/types";

import { keyboardTarget } from "./calendarMoves";
import { layoutLanes, timeAxis } from "./dayLayout";
import { blockLayer, blockStyle, bufferSpan, columnEntries, nowMinuteOn, openUnion, stackColumn } from "./timeGrid";

const at = (id: string, resource: string, date: string, time: string, end: string, extra: Partial<BookingView> = {}): BookingView =>
  baseBooking({ id, resource_id: resource, date, time, end_date: date, end_time: end, ...extra });

describe("a column of the time grids", () => {
  it("keeps the bookings of its day and place, cut to the day", () => {
    const bookings = [
      at("a", "nino", "2026-10-14", "10:00", "11:00"),
      at("b", "lena", "2026-10-14", "10:30", "11:30"),
      at("c", "nino", "2026-10-15", "09:00", "10:00"),
      baseBooking({ id: "late", resource_id: "nino", date: "2026-10-13", time: "23:00", end_date: "2026-10-14", end_time: "01:00" }),
    ];
    const nino = columnEntries(bookings, "2026-10-14", (booking) => booking.resource_id === "nino");
    expect(nino.map((entry) => [entry.item.id, entry.span])).toEqual([
      ["a", { start: 600, end: 660 }],
      ["late", { start: 0, end: 60 }],
    ]);
    // The week's column holds every place's bookings of the day.
    expect(columnEntries(bookings, "2026-10-14", () => true).map((entry) => entry.item.id)).toEqual(["a", "b", "late"]);
  });

  it("puts overlapping bookings of different places side by side on the week", () => {
    const day = columnEntries(
      [at("a", "nino", "2026-10-14", "10:00", "11:00"), at("b", "lena", "2026-10-14", "10:30", "11:30"), at("c", "nino", "2026-10-14", "12:00", "13:00")],
      "2026-10-14",
      () => true,
    );
    const laned = layoutLanes(day).map((entry) => [entry.item.id, entry.lane, entry.lanes]);
    expect(laned).toEqual([
      ["a", 0, 2],
      ["b", 1, 2],
      ["c", 0, 1],
    ]);
  });

  it("places a block by its minutes and lane, never shorter than its first line", () => {
    // 56 px an hour: 11:00 on a grid from 09:00 is 112 px down.
    expect(blockStyle({ span: { start: 660, end: 720 }, lane: 1, lanes: 2 }, 540)).toEqual({
      top: 113,
      height: 54,
      insetInlineStart: "calc(50% + 3px)",
      width: "calc(50% - 6px)",
    });
    expect(blockStyle({ span: { start: 540, end: 550 }, lane: 0, lanes: 1 }, 540).height).toBe(20);
  });
});

describe("overlapping bookings on the week's narrow columns", () => {
  const percent = (value: unknown) => Math.round(Number(/calc\(([\d.]+)%/.exec(String(value))?.[1]) * 10) / 10;
  const geometry = (entries: ReturnType<typeof columnEntries>) =>
    stackColumn(entries, true).map((block) => [block.item.id, percent(blockStyle(block, 540).insetInlineStart), percent(blockStyle(block, 540).width), blockLayer(block)]);
  const day = (...bookings: BookingView[]) => columnEntries(bookings, "2026-10-14", () => true);

  it("puts bookings that start together side by side, each in full sight", () => {
    // Two masters at 10:00, a third a quarter of an hour later: one row, no block over another.
    expect(geometry(day(at("a", "nino", "2026-10-14", "10:00", "11:00"), at("b", "lena", "2026-10-14", "10:00", "11:00"), at("c", "mia", "2026-10-14", "10:15", "11:00")))).toEqual([
      ["a", 0, 33.3, 2],
      ["b", 33.3, 33.3, 2],
      ["c", 66.7, 33.3, 2],
    ]);
  });

  it("lays a later start over the bookings still running, indented so their starts stay in sight", () => {
    expect(geometry(day(at("a", "nino", "2026-10-14", "10:00", "12:00"), at("b", "lena", "2026-10-14", "11:00", "12:00"), at("c", "mia", "2026-10-14", "11:30", "12:30")))).toEqual([
      ["a", 0, 100, 2],
      ["b", 15, 85, 3],
      ["c", 30, 70, 4],
    ]);
    // A booking after the others have ended starts over at the column's edge.
    expect(geometry(day(at("a", "nino", "2026-10-14", "10:00", "11:00"), at("b", "lena", "2026-10-14", "11:00", "12:00")))).toEqual([
      ["a", 0, 100, 2],
      ["b", 0, 100, 2],
    ]);
  });

  it("keeps every block under the time gutter and the now line, however busy the evening", () => {
    // Twelve tables at 19:00 share one row; the layers stay below z-20 (the column is isolated as well).
    const tables = Array.from({ length: 12 }, (_, index) => at(`t${index}`, `table-${index}`, "2026-10-14", "19:00", "21:00"));
    const blocks = stackColumn(day(...tables), true);
    expect(new Set(blocks.map((block) => [block.lanes, block.depth].join()))).toEqual(new Set(["12,0"]));
    const deep = stackColumn(day(...["10:00", "10:30", "11:00", "11:30", "12:00", "12:30"].map((time, index) => at(`d${index}`, "nino", "2026-10-14", time, "14:00"))), true);
    expect(Math.max(...deep.map(blockLayer))).toBeLessThan(20);
    expect(Math.min(...deep.map((block) => percent(blockStyle(block, 540).width)))).toBeGreaterThanOrEqual(55);
  });

  it("draws a cancelled booking under a live one at the same time, never over it or narrowing it", () => {
    const live = at("live", "nino", "2026-10-14", "10:00", "11:00");
    const gone = at("gone", "nino", "2026-10-14", "10:00", "11:00", { status: "cancelled" });
    for (const cascade of [true, false]) {
      const blocks = stackColumn(day(gone, live), cascade);
      expect(blocks.map((block) => [block.item.id, block.lane, block.lanes, block.isUnder])).toEqual([
        ["live", 0, 1, false],
        ["gone", 0, 1, true],
      ]);
      const [shown, under] = blocks;
      expect(blockLayer(under ?? {})).toBeLessThan(blockLayer(shown ?? {}));
      expect(shown && blockStyle(shown, 540).width).toBe("calc(100% - 6px)");
    }
  });
});

describe("a column's hours", () => {
  it("draws a service's buffer after it, on the day it ends only", () => {
    const haircut = at("a", "nino", "2026-10-14", "10:00", "10:45", { buffer_minutes: 15 });
    expect(bufferSpan(haircut, { start: 600, end: 645 }, "2026-10-14")).toEqual({ start: 645, end: 660 });
    expect(bufferSpan({ ...haircut, status: "cancelled" }, { start: 600, end: 645 }, "2026-10-14")).toBeNull();
    expect(bufferSpan({ ...haircut, buffer_minutes: null }, { start: 600, end: 645 }, "2026-10-14")).toBeNull();
    expect(bufferSpan({ ...haircut, end_date: "2026-10-15" }, { start: 600, end: 1440 }, "2026-10-14")).toBeNull();
    // Cut at midnight.
    expect(bufferSpan({ ...haircut, buffer_minutes: 30 }, { start: 600, end: 1430 }, "2026-10-14")).toEqual({ start: 1430, end: 1440 });
  });

  it("merges the places' hours of a day, keeping a break shared by all", () => {
    const open = openUnion([
      { opens_at: 540, closes_at: 780 },
      { opens_at: 600, closes_at: 720 },
      { opens_at: 840, closes_at: 1080 },
      { opens_at: 780, closes_at: 800 },
    ]);
    expect(open).toEqual([
      { start: 540, end: 800 },
      { start: 840, end: 1080 },
    ]);
    expect(timeAxis(open.map((span) => ({ opens_at: span.start, closes_at: span.end })), [])).toEqual({ start: 540, end: 1080 });
  });
});

describe("now on the grid, in the business time zone", () => {
  it("shows the line on today only", () => {
    expect(nowMinuteOn("2026-10-14T11:31", "2026-10-14")).toBe(691);
    expect(nowMinuteOn("2026-10-14T11:31", "2026-10-15")).toBeNull();
  });

  it("follows the wall clock on the day the clocks go forward", () => {
    // 29 March 2026 in Berlin: 02:00 becomes 03:00. Half past one UTC is 03:30 there.
    const now = localNowIn("Europe/Berlin", new Date("2026-03-29T01:30:00Z"));
    expect(now).toBe("2026-03-29T03:30");
    expect(nowMinuteOn(now, "2026-03-29")).toBe(210);
    // A booking over the missing hour keeps its wall-clock times on the grid.
    const [entry] = columnEntries([at("a", "nino", "2026-03-29", "01:30", "03:30")], "2026-03-29", () => true);
    expect(entry?.span).toEqual({ start: 90, end: 210 });
  });

  it("follows the wall clock on the day the clocks go back", () => {
    // 25 October 2026 in Berlin: 03:00 becomes 02:00 again; 01:30 UTC is the second 02:30.
    expect(localNowIn("Europe/Berlin", new Date("2026-10-25T01:30:00Z"))).toBe("2026-10-25T02:30");
    expect(localNowIn("Europe/Berlin", new Date("2026-10-25T00:30:00Z"))).toBe("2026-10-25T02:30");
  });
});

describe("the keyboard on the week", () => {
  const bounds = { firstMinute: 540, lastMinute: 1065, firstDate: "2026-10-12", lastDate: "2026-10-18" };
  const target = { resourceId: "nino", resourceName: "Nino", date: "2026-10-14", time: "10:00" };

  it("moves a booking to the day beside, keeping its place, within the week", () => {
    expect(keyboardTarget(target, "ArrowRight", [], bounds, "ArrowRight", "days")).toEqual({ ...target, date: "2026-10-15" });
    expect(keyboardTarget(target, "ArrowLeft", [], bounds, "ArrowLeft", "days")).toEqual({ ...target, date: "2026-10-15" });
    expect(keyboardTarget({ ...target, date: "2026-10-18" }, "ArrowRight", [], bounds, "ArrowRight", "days")).toBeNull();
    expect(keyboardTarget(target, "ArrowDown", [], bounds, "ArrowRight", "days")).toEqual({ ...target, time: "10:15" });
  });
});
