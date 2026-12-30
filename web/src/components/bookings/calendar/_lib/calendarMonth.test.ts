import { describe, expect, it } from "vitest";

import { bookingFixture } from "@/app/b/[businessId]/bookings/_lib/bookingFixtures";

import { bookingTone, NO_SERVICE_TONE, SERVICE_TONES, serviceLegend, serviceTone, STATUS_TONES } from "./bookingColours";
import { addMonths, calendarWindow, daysInMonth, monthCells, shiftAnchor } from "./calendarDates";

describe("the month", () => {
  it("reads the month's own days and steps a month at a time", () => {
    expect(calendarWindow("month", "2026-02-17", 1)).toEqual({ from: "2026-02-01", days: 28 });
    expect(calendarWindow("month", "2028-02-03", 1)).toEqual({ from: "2028-02-01", days: 29 });
    expect(calendarWindow("occupancy", "2026-10-07", 1)).toEqual({ from: "2026-10-05", days: 7 });
    expect(daysInMonth("2026-12-31")).toBe(31);
    expect(addMonths("2026-01-31", 1)).toBe("2026-02-28");
    expect(addMonths("2026-12-15", 1)).toBe("2027-01-15");
    expect(shiftAnchor("month", "2026-03-31", -1)).toBe("2026-02-28");
  });

  it("lays its days out a week to a row from the locale's first weekday", () => {
    // October 2026 starts on a Thursday.
    const monday = monthCells("2026-10-14", 1);
    expect(monday).toHaveLength(5);
    expect(monday[0]).toEqual([null, null, null, "2026-10-01", "2026-10-02", "2026-10-03", "2026-10-04"]);
    expect(monday[4]).toEqual(["2026-10-26", "2026-10-27", "2026-10-28", "2026-10-29", "2026-10-30", "2026-10-31", null]);
    const sunday = monthCells("2026-10-14", 7);
    expect(sunday[0]?.slice(0, 5)).toEqual([null, null, null, null, "2026-10-01"]);
    // February 2027 starts on a Monday and fills four rows exactly.
    expect(monthCells("2027-02-10", 1).flat().filter(Boolean)).toHaveLength(28);
    expect(monthCells("2027-02-10", 1)).toHaveLength(4);
  });
});

describe("a booking's colour", () => {
  const offers = ["manicure", "haircut", "colour"];

  it("says its status, or its service in the order of the business's offers", () => {
    const booking = bookingFixture({ status: "pending", service_item_id: "haircut" });
    expect(bookingTone(booking, "status", offers)).toBe(STATUS_TONES.pending);
    expect(bookingTone(booking, "service", offers)).toBe(SERVICE_TONES[1]);
    expect(bookingTone({ ...booking, status: "no_show" }, "status", offers)).toBe("--danger");
    expect(serviceTone(null, offers)).toBe(NO_SERVICE_TONE);
    // A service the offers no longer list keeps one tone of its own.
    expect(serviceTone("retired", offers)).toBe(serviceTone("retired", []));
    expect(SERVICE_TONES).toContain(serviceTone("retired", offers));
  });

  it("lists the services shown by title, bookings of no service last", () => {
    const legend = serviceLegend(
      [
        bookingFixture({ service_item_id: "haircut", service_title: "Haircut" }),
        bookingFixture({ service_item_id: null }),
        bookingFixture({ service_item_id: "colour", service_title: "Colour" }),
        bookingFixture({ service_item_id: "haircut", service_title: "Haircut" }),
      ],
      offers,
    );
    expect(legend.map((entry) => [entry.title, entry.tone])).toEqual([
      ["Colour", SERVICE_TONES[2]],
      ["Haircut", SERVICE_TONES[1]],
      [null, NO_SERVICE_TONE],
    ]);
  });
});
