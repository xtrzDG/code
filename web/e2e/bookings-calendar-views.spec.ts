/**
 * Bookings → Week, Month and the calendar's panels against the real API:
 *
 *  - the week by the hour shows a booking in its day's column with where it
 *    came from; its panel (a side panel) calls the customer and moves or
 *    cancels it; dragged to the next day an hour later it moves there;
 *  - a free slot of the day opens the quick booking form with its time and
 *    place, and the new booking appears on the grid;
 *  - the colours switch to the services with their legend, cancelled
 *    bookings show faded when asked for, and the month counts a day's
 *    bookings and opens it by place;
 *  - on a phone a booking opens as a bottom sheet, and a swipe turns the day;
 *  - the week and the month pass the accessibility audit.
 */

import AxeBuilder from "@axe-core/playwright";
import type { Page } from "@playwright/test";

import { isoWeekdayOf } from "../src/components/bookings/calendar/_lib/calendarDates";
import { addDays } from "../src/components/insights/dates";
import { WCAG_TAGS } from "./support/axe";
import { addPlace, berlinDate, bookByHand, bookingNow, cancelBooking } from "./support/calendar";
import { expect, test } from "./support/fixtures";
import { en } from "./support/messages";

test.describe.configure({ timeout: 120_000 });

const calendar = en.bookingCalendar;
const ONE_HOUR = 56;

async function seriousViolations(page: Page): Promise<string[]> {
  const results = await new AxeBuilder({ page }).withTags([...WCAG_TAGS]).analyze();
  return results.violations
    .filter((violation) => violation.impact === "serious" || violation.impact === "critical")
    .map((violation) => `${violation.id}: ${violation.nodes.map((node) => node.target.join(" ")).join(" | ")}`);
}

test("the week shows a booking by the hour, opens its panel and moves it to the next day", async ({ page, request, owner }) => {
  // A weekday from Monday to Friday: its next day is in the same week whether weeks start on Sunday or Monday.
  const day = [1, 2, 3].map(berlinDate).find((date) => isoWeekdayOf(date) <= 5) ?? berlinDate(1);
  const nextDay = addDays(day, 1);
  const nino = await addPlace(request, owner, { name: "Nino" });
  const booking = await bookByHand(request, owner, { name: "Anna Schmidt", date: day, time: "10:00", resourceId: nino, phone: "+4915112345678" });

  await page.goto(`/b/${owner.businessId}/bookings?view=week&date=${day}`);
  await expect(page.getByRole("radio", { name: calendar.views.week, exact: true })).toBeChecked();
  const column = page.locator(`[data-calendar-date="${day}"]`);
  const block = column.getByRole("button", { name: /^10:00 AM–11:00 AM, Anna Schmidt, .*, Added in the cabinet$/ });
  await expect(block).toBeVisible();
  await expect(block.locator('[data-channel="staff"]')).toBeAttached();
  expect(await seriousViolations(page), "the week").toEqual([]);

  // The panel: call, move, cancel.
  await block.click();
  const panel = page.getByRole("dialog", { name: "Anna Schmidt" });
  await expect(panel).toBeVisible();
  const actions = panel.getByRole("group", { name: calendar.panel.actions });
  await expect(actions.getByRole("link", { name: /^Call / })).toHaveAttribute("href", "tel:+4915112345678");
  await expect(actions.getByRole("button", { name: en.bookings.actions.reschedule })).toBeVisible();
  await expect(actions.getByRole("button", { name: en.bookings.actions.cancel })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(panel).toBeHidden();

  const nextColumn = page.locator(`[data-calendar-date="${nextDay}"]`);
  const from = await block.boundingBox();
  const target = await nextColumn.boundingBox();
  if (!from || !target) throw new Error("The week is not laid out.");
  await page.mouse.move(from.x + from.width / 2, from.y + 10);
  await page.mouse.down();
  await page.mouse.move(from.x + from.width / 2, from.y + 30, { steps: 4 });
  await page.mouse.move(target.x + target.width / 2, from.y + 10 + ONE_HOUR, { steps: 8 });
  await expect(nextColumn.locator("[data-calendar-ghost]")).toBeVisible();
  await page.mouse.up();

  await expect(page.getByRole("status").filter({ hasText: "Moved to Nino" })).toBeVisible();
  await expect(nextColumn.getByRole("button", { name: /^11:00 AM.*, Anna Schmidt, / })).toBeVisible();
  await expect.poll(async () => {
    const now = await bookingNow(request, owner, booking.id, day);
    return [now?.date, now?.time];
  }).toEqual([nextDay, "11:00"]);
});

test("a free slot opens the quick booking form, and the new booking appears", async ({ page, request, owner }) => {
  const day = berlinDate(2);
  const nino = await addPlace(request, owner, { name: "Nino" });

  await page.goto(`/b/${owner.businessId}/bookings?view=day&date=${day}`);
  const column = page.locator(`[data-calendar-column="${nino}"]`);
  await expect(column).toBeVisible();
  const box = await column.boundingBox();
  if (!box) throw new Error("The day is not laid out.");
  // The grid starts at 9:00: a click 3 hours and a few minutes down is 12:00.
  await page.mouse.click(box.x + box.width / 2, box.y + 3 * ONE_HOUR + 6);

  const form = page.getByRole("dialog", { name: calendar.quick.title });
  await expect(form).toBeVisible();
  await form.getByLabel(en.bookings.form.contactName).fill("Mia Wagner");
  await form.getByRole("button", { name: en.bookings.form.submit }).click();

  await expect(page.getByRole("dialog", { name: en.bookings.created })).toBeVisible();
  await page.getByRole("dialog", { name: en.bookings.created }).getByRole("button", { name: en.common.done }).click();
  await expect(column.getByRole("button", { name: /^12:00 PM.*, Mia Wagner, / })).toBeVisible();
});

test("colours by service, cancelled bookings and the month", async ({ page, request, owner }) => {
  const day = berlinDate(3);
  const nino = await addPlace(request, owner, { name: "Nino" });
  await bookByHand(request, owner, { name: "Lukas Weber", date: day, time: "10:00", resourceId: nino });
  const gone = await bookByHand(request, owner, { name: "Elif Kaya", date: day, time: "14:00", resourceId: nino });
  await cancelBooking(request, owner, gone.id);

  await page.goto(`/b/${owner.businessId}/bookings?view=day&date=${day}`);
  await expect(page.getByRole("button", { name: /, Lukas Weber, / })).toBeVisible();
  await expect(page.getByRole("button", { name: /, Elif Kaya, / })).toHaveCount(0);

  await page.getByRole("radio", { name: calendar.toolbar.byService }).check({ force: true });
  await expect(page).toHaveURL(/colour=service/);
  await expect(page.getByRole("list", { name: calendar.legendServices })).toContainText(calendar.noService);

  await page.getByLabel(calendar.toolbar.showCancelled).check();
  await expect(page).toHaveURL(/cancelled=1/);
  await expect(page.getByRole("button", { name: /, Elif Kaya, .*Cancelled/ })).toBeVisible();

  // A day cannot supply the totals for a month. Keep those cells unavailable
  // until the server has returned the requested period.
  const { promise, resolve } = Promise.withResolvers<void>();
  await page.route("**/bookings/grid?**", async (route) => {
    await promise;
    await route.continue();
  }, { times: 1 });
  const month = page.getByRole("table", { name: /^Bookings of / });
  try {
    const requested = page.waitForRequest("**/bookings/grid?**");
    await page.getByRole("radio", { name: calendar.views.month }).check({ force: true });
    await requested;
    await expect(month).toHaveCount(0);
    await expect(page.getByRole("status").filter({ hasText: calendar.loading })).toBeVisible();
  } finally {
    resolve();
  }
  await expect(month).toBeVisible();
  expect(await seriousViolations(page), "the month").toEqual([]);
  await month.locator(`[data-calendar-month-day="${day}"]`).click();
  await expect(page).toHaveURL(new RegExp(`view=day&date=${day}`));
  await expect(page.getByRole("button", { name: /, Lukas Weber, / })).toBeVisible();
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

  test("a booking opens as a bottom sheet and a swipe turns the day", async ({ page, request, owner }) => {
    const day = berlinDate(1);
    const nino = await addPlace(request, owner, { name: "Nino" });
    await bookByHand(request, owner, { name: "Sofia Klein", date: day, time: "15:00", resourceId: nino });

    await page.goto(`/b/${owner.businessId}/bookings?view=day&date=${day}`);
    const block = page.getByRole("button", { name: /, Sofia Klein, / });
    await expect(block).toBeVisible();
    await block.click();
    const sheet = page.getByRole("dialog", { name: "Sofia Klein" });
    await expect(sheet).toBeVisible();
    // A visible sheet can still be sliding up from below the viewport.
    await expect(sheet).toHaveCSS("transform", "none");
    const box = await sheet.boundingBox();
    // A bottom sheet: the full width, down to the bottom edge.
    expect(box && [Math.round(box.width), Math.round(box.y + box.height)]).toEqual([390, 844]);
    await page.keyboard.press("Escape");
    await expect(sheet).toBeHidden();

    const grid = page.locator(`[data-calendar-day="${day}"]`);
    const area = await grid.boundingBox();
    if (!area) throw new Error("The day is not laid out.");
    const touch = await page.context().newCDPSession(page);
    const finger = (type: "touchStart" | "touchMove" | "touchEnd", x = 0, y = 0) =>
      touch.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y }] });
    const y = area.y + 40;
    await finger("touchStart", area.x + area.width - 30, y);
    await finger("touchMove", area.x + area.width / 2, y);
    await finger("touchMove", area.x + 30, y);
    await finger("touchEnd");
    await expect(page).toHaveURL(new RegExp(`date=${addDays(day, 1)}`));
  });
});
