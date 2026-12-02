import { describe, expect, it } from "vitest";

import { localNowIn } from "@/app/b/[businessId]/bookings/_lib/bookingList";
import { bookingFixture as baseBooking } from "@/app/b/[businessId]/bookings/_lib/bookingFixtures";
import type { BookingView } from "@/components/insights/types";

import { keyboardTarget } from "./calendarMoves";
import { layoutLanes, timeAxis } from "./dayLayout";
import { blockStyle, bufferSpan, columnEntries, nowMinuteOn, openUnion } from "./timeGrid";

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

  it("stacks overlapping blocks on the week's narrow columns, each start in sight", () => {
    const span = { start: 600, end: 660 };
    const lanes = [0, 1, 2].map((lane) => blockStyle({ span, lane, lanes: 3 }, 540, true));
    const percent = (value: unknown) => Math.round(Number(/calc\(([\d.]+)%/.exec(String(value))?.[1]) * 10) / 10;
    expect(lanes.map((style) => [percent(style.insetInlineStart), percent(style.width), style.zIndex])).toEqual([
      [0, 56.7, 10],
      [21.7, 56.7, 11],
      [43.3, 56.7, 12],
    ]);
    // One booking alone takes the column.
    expect(blockStyle({ span, lane: 0, lanes: 1 }, 540, true).width).toBe("calc(100% - 6px)");
  });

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
