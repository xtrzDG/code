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
import { daySpan, layoutLanes, MINUTES_PER_DAY, minuteOfTime, type Laned, type Span } from "./dayLayout";

/** The shortest a block is drawn (px), so a 15-minute booking still shows its time. */
const MIN_BLOCK_HEIGHT = 22;

/** Bookings of a narrow column that start this close together sit side by side; later ones lie over them. */
const SIDE_BY_SIDE_MINUTES = 30;
/** How far each layer of a cascade is indented (% of the column), and the deepest indent drawn. */
const CASCADE_INDENT = 15;
const MAX_DEPTH = 3;

/** A block of a time grid's column: its lane, its layer in the week's cascade, and whether it lies under the live ones. */
export interface Stacked<Item> extends Laned<Item> {
  /** How many layers of earlier bookings it lies over (the week's cascade); 0 side by side. */
  depth: number;
  /** A cancelled booking: drawn under the live ones, so it never covers one. */
  isUnder: boolean;
}

/** The stacking of a column's layers: cancelled bookings, then the buffers, then live bookings by their layer. */
export function blockLayer(block: { depth?: number; isUnder?: boolean }): number {
  return block.isUnder ? 0 : 2 + Math.min(block.depth ?? 0, MAX_DEPTH);
}

/**
 * A block's place on its column: its time from top to bottom (2 px apart),
 * its lane across (3 px inside), each lane taking its share of the width
 * its layer leaves (a later layer of the week's cascade is indented, so the
 * starts of the blocks under it stay in sight, as Google Calendar does).
 */
export function blockStyle(laned: { span: Span; lane: number; lanes: number; depth?: number }, axisStart: number): CSSProperties {
  const top = (laned.span.start - axisStart) * MINUTE_HEIGHT;
  const height = Math.max((laned.span.end - laned.span.start) * MINUTE_HEIGHT, MIN_BLOCK_HEIGHT);
  const indent = Math.min(laned.depth ?? 0, MAX_DEPTH) * CASCADE_INDENT;
  const share = (100 - indent) / laned.lanes;
  return {
    top: top + 1,
    height: height - 2,
    insetInlineStart: `calc(${indent + laned.lane * share}% + 3px)`,
    width: `calc(${share}% - 6px)`,
  };
}

/**
 * The week's cascade: bookings that start within half an hour of one
 * another sit side by side in one row; a row that starts later lies one
 * layer over the rows still running when it starts.
 */
export function cascadeLanes<Item>(entries: readonly { item: Item; span: Span }[]): (Laned<Item> & { depth: number })[] {
  const sorted = [...entries].sort((a, b) => a.span.start - b.span.start || b.span.end - a.span.end);
  const rows: { start: number; members: { item: Item; span: Span }[]; depth: number }[] = [];
  for (const entry of sorted) {
    const row = rows[rows.length - 1];
    if (row && entry.span.start - row.start < SIDE_BY_SIDE_MINUTES) {
      row.members.push(entry);
    } else {
      rows.push({ start: entry.span.start, members: [entry], depth: 0 });
    }
  }
  return rows.flatMap((row, index) => {
    const under = rows.slice(0, index).filter((earlier) => earlier.members.some((member) => member.span.end > row.start));
    row.depth = under.length === 0 ? 0 : Math.max(...under.map((earlier) => earlier.depth)) + 1;
    return layoutLanes(row.members).map((laned) => ({ ...laned, depth: row.depth }));
  });
}

/**
 * A column's blocks: the live bookings in lanes (side by side on the day,
 * cascaded on the week's narrow columns), the cancelled ones laid out
 * apart and drawn under them, so showing cancelled bookings never narrows
 * or covers a live one. In time order, for the keyboard.
 */
export function stackColumn<Item extends { status: string }>(entries: readonly { item: Item; span: Span }[], cascade: boolean): Stacked<Item>[] {
  const lay = (list: readonly { item: Item; span: Span }[], isUnder: boolean): Stacked<Item>[] =>
    (cascade ? cascadeLanes(list) : layoutLanes(list).map((laned) => ({ ...laned, depth: 0 }))).map((laned) => ({ ...laned, isUnder }));
  const isCancelled = (entry: { item: Item }) => entry.item.status === "cancelled";
  return [...lay(entries.filter((entry) => !isCancelled(entry)), false), ...lay(entries.filter(isCancelled), true)].sort(
    (a, b) => a.span.start - b.span.start || Number(a.isUnder) - Number(b.isUnder),
  );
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
