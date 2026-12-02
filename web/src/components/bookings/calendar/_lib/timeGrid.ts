/**
 * The time grids' columns (a place of the day, a day of the week): the
 * bookings a column shows with their spans on its local day, the buffer
 * after each (its place stays blocked), the hours it is open (breaks are
 * the gaps between ranges) and where "now" is.
 */

import type { CSSProperties } from "react";

import type { BookingView } from "@/components/insights/types";

import { MINUTE_HEIGHT } from "../day/dayLocate";
import type { GridOpenRange } from "./calendarTypes";
import { daySpan, MINUTES_PER_DAY, minuteOfTime, type Span } from "./dayLayout";

/** The shortest a block is drawn (px), so a 15-minute booking still shows its time. */
const MIN_BLOCK_HEIGHT = 22;

/** How much wider than its share an overlapping block of a narrow column is drawn (it overlaps the next). */
const CASCADE_WIDTH = 1.7;

/**
 * A block's place on its column: its time from top to bottom (2 px apart),
 * its lane across (3 px inside). Side by side, each lane takes its share;
 * cascaded (the week's narrow day columns), each block is wider than its
 * share and the later lanes lie over the earlier ones, offset so every
 * block's start stays in sight (as paper calendars stack cards).
 */
export function blockStyle(laned: { span: Span; lane: number; lanes: number }, axisStart: number, cascade = false): CSSProperties {
  const top = (laned.span.start - axisStart) * MINUTE_HEIGHT;
  const height = Math.max((laned.span.end - laned.span.start) * MINUTE_HEIGHT, MIN_BLOCK_HEIGHT);
  if (cascade && laned.lanes > 1) {
    const width = Math.min(100, (100 / laned.lanes) * CASCADE_WIDTH);
    const offset = (laned.lane * (100 - width)) / (laned.lanes - 1);
    return {
      top: top + 1,
      height: height - 2,
      insetInlineStart: `calc(${offset}% + 3px)`,
      width: `calc(${width}% - 6px)`,
      zIndex: 10 + laned.lane,
    };
  }
  return {
    top: top + 1,
    height: height - 2,
    insetInlineStart: `calc(${(laned.lane / laned.lanes) * 100}% + 3px)`,
    width: `calc(${100 / laned.lanes}% - 6px)`,
  };
}

export interface ColumnEntry {
  item: BookingView;
  span: Span;
}

/** The bookings of a column on `date` that `belongs` keeps, with their spans on that day. */
export function columnEntries(
  bookings: readonly BookingView[],
  date: string,
  belongs: (booking: BookingView) => boolean,
): ColumnEntry[] {
  return bookings.flatMap((booking) => {
    const span = belongs(booking) ? daySpan(booking, date) : null;
    return span ? [{ item: booking, span }] : [];
  });
}

/**
 * The buffer after a booking on `date`: the minutes its place stays
 * blocked once it ends (a service's tidying), drawn below it; null when it
 * has none, ends another day or is cancelled.
 */
export function bufferSpan(booking: Pick<BookingView, "buffer_minutes" | "end_date" | "status">, span: Span, date: string): Span | null {
  const minutes = booking.buffer_minutes ?? 0;
  if (minutes <= 0 || booking.end_date !== date || booking.status === "cancelled" || span.end >= MINUTES_PER_DAY) {
    return null;
  }
  return { start: span.end, end: Math.min(span.end + minutes, MINUTES_PER_DAY) };
}

/** Opening ranges merged into the spans when anything is open (the week's day: any place open). */
export function openUnion(ranges: readonly GridOpenRange[]): Span[] {
  const sorted = [...ranges].sort((a, b) => a.opens_at - b.opens_at);
  const merged: Span[] = [];
  for (const range of sorted) {
    const last = merged[merged.length - 1];
    if (last && range.opens_at <= last.end) {
      last.end = Math.max(last.end, range.closes_at);
    } else {
      merged.push({ start: range.opens_at, end: range.closes_at });
    }
  }
  return merged;
}

/**
 * The minute of the "now" line on `date`, from the business's local time
 * ("YYYY-MM-DDTHH:MM"); null on any other day. On a day the clocks change,
 * the line follows the wall clock, as the bookings do.
 */
export function nowMinuteOn(localNow: string, date: string): number | null {
  return localNow.slice(0, 10) === date ? minuteOfTime(localNow.slice(11, 16)) : null;
}
