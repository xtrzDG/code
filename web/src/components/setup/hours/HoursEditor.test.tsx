import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { renderInLocale } from "@/test/render";
import { todayInTimeZone } from "@/lib/specialDays";
import { hoursToRows, HoursEditor } from "./HoursEditor";

describe("weekly hours in the business time zone", () => {
  it("identifies the first affected Monday, including today across midnight", () => {
    const day = todayInTimeZone(new Date("2026-12-14T01:00:00Z"), "America/New_York");
    expect(day).toBe("2026-12-13");
    renderInLocale(<HoursEditor days={hoursToRows([])} errors={{}} onChange={() => {}} today={day} />);
    const monday = screen.getByRole("checkbox", { name: "Monday" });
    const hint = document.getElementById(monday.getAttribute("aria-describedby")!);
    expect(hint?.textContent).toContain("Dec 14");
    expect(screen.getByText(/Applies from.*Dec 13/)).toBeTruthy();
  });
});
