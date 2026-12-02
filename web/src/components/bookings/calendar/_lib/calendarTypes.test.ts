import { describe, expect, it } from "vitest";

import { bookingFixture } from "@/app/b/[businessId]/bookings/_lib/bookingFixtures";

import { dayViewOf, withCancelled } from "./calendarTypes";

describe("the cancelled bookings shown with the live ones", () => {
  const live = bookingFixture({ id: "a" });
  const other = bookingFixture({ id: "b" });

  it("shows a booking cancelled a moment ago once, before and after the lists reload", () => {
    const cancelledNow = { ...live, status: "cancelled" as const };
    // The grid has it cancelled already, the cancelled list not yet.
    expect(withCancelled([cancelledNow, other], []).map((booking) => [booking.id, booking.status])).toEqual([
      ["b", "confirmed"],
      ["a", "cancelled"],
    ]);
    // Both have it.
    expect(withCancelled([cancelledNow, other], [cancelledNow]).map((booking) => booking.id)).toEqual(["b", "a"]);
  });

  it("shows a booking restored a moment ago once, as live", () => {
    // Undo: the cancelled list's copy is live again while the grid has it back too.
    const restored = { ...live, status: "confirmed" as const };
    expect(withCancelled([restored, other], [restored]).map((booking) => [booking.id, booking.status])).toEqual([
      ["a", "confirmed"],
      ["b", "confirmed"],
    ]);
    // The cancelled list still has it cancelled, the grid live: live wins.
    expect(withCancelled([restored], [{ ...live, status: "cancelled" }]).map((booking) => booking.status)).toEqual(["confirmed"]);
  });
});

describe("the view a day opens in", () => {
  it("opens a guest house's day by night, anything else by place and hour", () => {
    expect(dayViewOf([{ booking_unit: "night" }, { booking_unit: "night" }])).toBe("nights");
    expect(dayViewOf([{ booking_unit: "night" }, { booking_unit: "time_slot" }])).toBe("day");
    expect(dayViewOf([])).toBe("day");
  });
});
