/**
 * The local days a calendar view shows, in the business time zone: one day,
 * the week around a date (starting on the locale's first weekday), the
 * month of a date, or two weeks of nights from a date; where the arrows go
 * from there; and the month's cells, week by week.
 */

import { addDays, formatLocalDate, type LocalDateText } from "@/components/insights/dates";
import { monthWeeks } from "@/lib/dateInput";
import type { IsoWeekday } from "@/lib/intl/localeCalendar";

import type { CalendarView } from "./calendarTypes";

/** Nights shown by the hotel grid: two weeks, the usual horizon of a front desk. */
const NIGHTS_SHOWN = 14;

/** The ISO weekday (1 = Monday … 7 = Sunday) of a local date. */
export function isoWeekdayOf(date: LocalDateText): IsoWeekday {
  const day = new Date(`${date}T00:00:00Z`).getUTCDay();
  return (day === 0 ? 7 : day) as IsoWeekday;
}

/** The first day of the week that holds `date`. */
export function weekStartOf(date: LocalDateText, firstDay: IsoWeekday): LocalDateText {
  const offset = (isoWeekdayOf(date) - firstDay + 7) % 7;
  return addDays(date, -offset);
}

/** How many days the month of `date` has (28 to 31). */
export function daysInMonth(date: LocalDateText): number {
  const year = Number(date.slice(0, 4));
  const month = Number(date.slice(5, 7));
  return new Date(Date.UTC(year, month, 0)).getUTCDate();
}

/** The first day of the month of `date`. */
function monthStartOf(date: LocalDateText): LocalDateText {
  return `${date.slice(0, 7)}-01`;
}

/** The same day a month earlier or later, kept inside a shorter month (Jan 31 -> Feb 28). */
export function addMonths(date: LocalDateText, months: number): LocalDateText {
  const year = Number(date.slice(0, 4));
  const month = Number(date.slice(5, 7));
  const first = new Date(Date.UTC(year, month - 1 + months, 1)).toISOString().slice(0, 10);
  const day = Math.min(Number(date.slice(8, 10)), daysInMonth(first));
  return `${first.slice(0, 8)}${String(day).padStart(2, "0")}`;
}

/** The window of local days a view reads from the API (a month: its own days, at most 31). */
export function calendarWindow(
  view: CalendarView,
  anchor: LocalDateText,
  firstDay: IsoWeekday,
): { from: LocalDateText; days: number } {
  switch (view) {
    case "week":
    case "occupancy":
      return { from: weekStartOf(anchor, firstDay), days: 7 };
    case "month":
      return { from: monthStartOf(anchor), days: daysInMonth(anchor) };
    case "nights":
      return { from: anchor, days: NIGHTS_SHOWN };
    default:
      return { from: anchor, days: 1 };
  }
}

/** The date the arrows lead to: a day back or on, a month for the month, else a week. */
export function shiftAnchor(view: CalendarView, anchor: LocalDateText, step: -1 | 1): LocalDateText {
  if (view === "month") {
    return addMonths(anchor, step);
  }
  return addDays(anchor, view === "day" ? step : 7 * step);
}

/** Every local date of a window, in order. */
export function windowDates(from: LocalDateText, days: number): LocalDateText[] {
  return Array.from({ length: days }, (_, index) => addDays(from, index));
}

/**
 * The month's cells, a week to a row from the locale's first weekday: each
 * date of the month, and null for the days of the months around it (the
 * date picker's weeks).
 */
export function monthCells(anchor: LocalDateText, firstDay: IsoWeekday): (LocalDateText | null)[][] {
  return monthWeeks(Number(anchor.slice(0, 4)), Number(anchor.slice(5, 7)), firstDay);
}

/**
 * "Oct 5 – Oct 11, 2026": two dates of the locale joined by a dash. Not
 * Intl's formatRange, whose spacing differs between the server's ICU and
 * the browser's (the heading is rendered on both).
 */
export function formatDateSpan(from: LocalDateText, to: LocalDateText, locale: string): string {
  const start = formatLocalDate(from, locale, { day: "numeric", month: "short" });
  return `${start} – ${formatLocalDate(to, locale, { day: "numeric", month: "short", year: "numeric" })}`;
}
